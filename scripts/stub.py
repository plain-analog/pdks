"""Build a client interface from declarations, never from a directory copy."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import tempfile

from . import logic
from .rnl_support import mos_bulk_rules
from .stub_tech import Interface, ROOT, VIRTUAL, require

REMOTE = ("models", "callbacks", "drc", "lvs", "pex")
RNL = "frontend/symbols"
CSV_FIELDS = ("cell", "model", "rnl_symbol", "terminal_order", "laylark_method")
RANGES = ("w_min_um", "w_max_um", "l_min_um", "l_max_um", "nf_min", "nf_max")
TOKEN = r"[A-Za-z0-9_]+"
NUM = r"-?(?:\d+(?:\.\d+)?|\.\d+)"
POINT = rf"\({NUM}, {NUM}\)"
# Numeric drawing records and terminal identifiers only. No arbitrary text.
DRAW = re.compile(
    rf'%{TOKEN} = {POINT} @PIN\(terminal="{TOKEN}", direction="(?:up|down|left|right)"\);'
    rf'|@LINE \{{{POINT}(?: {POINT})+\}};'
    rf'|{POINT} @ELLIPSE\(width={NUM}, height={NUM}\);'
    rf'|{POINT} @CIRCLE\(radius={NUM}\);'
    r'|\? @TEXT\("\$\{name\}", key="name", halign="middle"\) => @PLACE' + POINT + ";",
    re.ASCII,
)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    if not isinstance(value, str):
        value = json.dumps(value, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value.encode("utf8"))


def token(value, pattern=TOKEN):
    require(isinstance(value, str) and re.fullmatch(pattern, value, re.ASCII), "Invalid public identifier")
    return value


def devices(path):
    """Only explicit interface columns. Never infer parameter bounds from rules."""
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = csv.DictReader(fh)
        fields = list(CSV_FIELDS) + [k for k in RANGES if k in rows.fieldnames]
        output = io.StringIO()
        table = csv.DictWriter(output, fields, lineterminator="\n")
        table.writeheader()
        access = {}
        for row in rows:
            clean = {k: token(row[k]) if row.get(k) else "" for k in CSV_FIELDS if k != "terminal_order"}
            require(clean["cell"], "Missing cell name")
            terms = [token(k) for k in row["terminal_order"].split()]
            clean["terminal_order"] = " ".join(terms)
            for k in RANGES:
                if row.get(k):
                    clean[k] = token(row[k], r"\d+(?:\.\d+)?")
            table.writerow(clean)
            if clean["laylark_method"] and terms:
                access[clean["laylark_method"]] = terms
    return output.getvalue(), access


def symbols(folder, node):
    """Keep symbol geometry and rebuild all headers and selection records."""
    cat = read(folder / "catalog.json")
    package = token(cat["package"], r"[A-Za-z0-9_-]+")
    version = token(cat["version"], r"[0-9.]+")
    header = ['@RNL(type="header") {', '  @VERSION("0.4");',
              f'  @PACKAGE(name="{package}", version="{version}");']
    source = (folder / "symbols.rnl").read_text(encoding="utf8")
    shapes = dict(re.findall(r"(?ms)^  \$(\w+) = @DEFINE-SYMBOL \{\n(.*?)^  \};", source))
    types = dict(re.findall(r'@DEVICE\(name="\*", model="(\w+)", terminals=\[[^\]]*\], type="(\w+)"\);', source))
    body, cells, imports = [], [], set()
    for item in cat["cells"]:
        name = token(item["symbol"])
        terms = [token(t) for t in item["terminals"]]
        selectors = [token(s) for s in item["selectors"]]
        pins = [{k: pin[k] for k in ("name", "direction", "x", "y")} for pin in item["pins"]]
        require([pin["name"] for pin in pins] == terms, "Pin and terminal order disagree")
        for pin in pins:
            token(pin["direction"])
            require(all(math.isfinite(pin[k]) for k in ("x", "y")), "Invalid symbol coordinates")
        cells.append(dict(cell=token(item["cell"]), model=token(item["model"]) if item["model"] else "",
                          terminals=terms, symbol=name, pins=pins, selectors=selectors))
        library = item.get("symbol_package", package)
        target = token(item.get("resolved_symbol", name))
        roles = [token(t) for t in item.get("symbol_terminals", terms)]
        require(len(roles) == len(terms) == len(set(roles)), "Invalid symbol pin map")
        if "resolved_symbol" in item:
            cells[-1].update(symbol_package=library, resolved_symbol=target, symbol_terminals=roles)
        if library == package:
            require(name == target and name in shapes and roles == terms, f"Missing local symbol {name}")
            body.append("  $" + name + " = @DEFINE-SYMBOL {")
            for line in shapes[name].splitlines():
                require(DRAW.fullmatch(line.strip()), f"Unsupported symbol record in {name}")
                body.append("    " + line.strip())
            body.append("  };")
            selection = " $" + name
        else:
            require(library in ("rnl-std-basic", "rnl-std-semiconductors", "rnl-std-logic"),
                    "Unsupported symbol import")
            imports.add(library)
            selection = f"(terminals={json.dumps(roles)}) ${target}"
            if library == "rnl-std-semiconductors":
                selection += ' => @TEXT("${model}", key="model", size=0.85)'
        for model in selectors:
            kind = f', type="{token(types[model])}"' if model in types else ""
            header.append(f'  @DEVICE(name="*", model="{model}", terminals={json.dumps(terms)}{kind});')
            body.append(f'  # @SELECT-INSTANCE(model="{model}", recursive=true) => @SET-SYMBOL{selection};')
    header.extend(f'  @USE-PACKAGE(name="{lib}", version="0.4");' for lib in sorted(imports))
    body.extend(mos_bulk_rules(cells))
    catalog = dict(node=node, package=package, version=version, count=len(cells), cells=cells)
    return catalog, "\n".join(header + ["}", "@RNL {"] + body + ["}", ""])


def logic_catalog(node):
    cells = {}
    for part in logic.FUNCTIONS:
        ins, outs = logic.pins(part)
        order = logic.ports(part)
        cells[part] = dict(ports=order, inputs=ins, outputs=outs,
                           **logic.symbol_binding(part, order, "logic-"+node.lower()))
    return dict(schema="plain-analog-stdcells/1", pdk_id=node, package="logic-"+node.lower(), cells=cells)


def manifest(node, version, process, catalog, api, modules, has_logic):
    token(node, r"[A-Za-z0-9][A-Za-z0-9._-]*")
    token(version, r"[A-Za-z0-9][A-Za-z0-9._+-]*")
    token(process["stack"], r"[A-Za-z0-9_+.-]+")
    for k, value in process.items():
        if k != "stack":
            require(k in ("dbu_nm", "grid_nm", "nominal_vdd_v") and type(value) in (int, float)
                    and math.isfinite(value) and value > 0, "Invalid process metadata")
    caps = {k: dict(status="external", tool="remote", entries=[], notes="Server execution only.") for k in REMOTE}
    caps["symbols"] = dict(status="ready", tool="rnl", entries=[RNL+"/symbols.rnl", RNL+"/catalog.json"],
                           notes="Local device symbols and terminal order.")
    caps["layout"] = dict(status="partial", tool="laylark", entries=[ROOT+"/"+k for k in sorted(modules)],
                          laylark_root=ROOT, laylark_entry=api.entry, laylark_class=api.name,
                          stub_api_sha256=api.digest(), notes="Placeholder API only. Build on the server.")
    if has_logic:
        caps["stdcells"] = dict(status="partial", tool="rnl", cell_count=len(logic.FUNCTIONS),
                                entries=["stdcells/catalog.json", "stdcells/symbols.rnl", "stdcells/cells.v"],
                                notes="Portable logic interfaces and functional Verilog only.")
    counts = {k: catalog[k] for k in ("package", "version", "count")}
    counts["pins"] = sum(len(c["pins"]) for c in catalog["cells"])
    return dict(schema="plain-analog-pdk/1", id=node, title=node + " client interface",
                version=version, pack_kind="stub", maturity="placeholder", process=process, layouts={},
                symbols=counts, capabilities=caps)


def generate(source, dest):
    meta = read(source / "pdk.json")
    require(meta["schema"] == "plain-analog-pdk/1" and meta["pack_kind"] in ("complete", "adapter"),
            "Expected a complete or adapter pack")
    node = meta["id"]
    layout = meta["capabilities"]["layout"]
    root = (source / layout["laylark_root"]).resolve()
    require(root.is_dir() and source in root.parents, "Technology root outside source pack")
    original = Interface(root, layout["laylark_entry"], layout.get("laylark_class"))
    process = {k: meta["process"][k] for k in ("stack", "dbu_nm", "grid_nm", "nominal_vdd_v")
               if k in meta["process"]}
    devices_text, pins = devices(source / "devices.csv")
    catalog, drawing = symbols(source / RNL, node)
    modules = original.render(process, pins)
    std = source / "stdcells/catalog.json"
    info = manifest(node, meta["version"], process, catalog, original, modules, std.is_file())
    write(dest / "pdk.json", info)
    write(dest / "devices.csv", devices_text)
    write(dest / RNL / "symbols.rnl", drawing)
    write(dest / RNL / "catalog.json", catalog)
    if std.is_file():
        supported = read(std)["cells"]
        logical = logic_catalog(node)
        for part, spec in logical["cells"].items():
            require(supported[part]["ports"] == spec["ports"], f"Logic interface mismatch for {part}")
        logic.symbols(dest / "stdcells", node, include_example=False)
        write(dest / "stdcells/catalog.json", logical)
    for name, body in modules.items():
        write(dest / ROOT / name, body)
    return original


def audit(dest, original=None):
    """Independently parse the emitted API and check the entire allowed tree."""
    meta = read(dest / "pdk.json")
    layout = meta["capabilities"]["layout"]
    tech = dest / ROOT
    require(layout["laylark_root"] == ROOT, "Unexpected stub mount")
    api = Interface(tech, layout["laylark_entry"], layout["laylark_class"])
    if original is not None:
        require(api.layers == original.layers and api.methods == original.methods and
                api.digest() == original.digest(), "Export changed the technology API")
        require(not api.pairs.intersection(original.pairs), "Virtual layers collide with source layers")
    require(api.pairs and all(n >= VIRTUAL and dt == VIRTUAL for n, dt in api.pairs),
            "Only virtual layers are allowed")
    require(api.digest() == layout["stub_api_sha256"], "Stub API signature mismatch")
    csv_text, pins = devices(dest / "devices.csv")
    cat, drawing = symbols(dest / RNL, meta["id"])
    modules = api.render(meta["process"], pins)
    has_logic = "stdcells" in meta["capabilities"]
    expected = {
        "pdk.json": manifest(meta["id"], meta["version"], meta["process"], cat, api, modules, has_logic),
        "devices.csv": csv_text, RNL + "/catalog.json": cat, RNL + "/symbols.rnl": drawing,
        **{ROOT + "/" + name: body for name, body in modules.items()},
    }
    if has_logic:
        expected["stdcells/catalog.json"] = logic_catalog(meta["id"])
        with tempfile.TemporaryDirectory() as tmp:
            logic.symbols(Path(tmp), meta["id"], include_example=False)
            for name in ("cells.v", "symbols.rnl"):
                expected["stdcells/" + name] = (Path(tmp) / name).read_text(encoding="utf8")
    allowed = {dest / x for x in expected} | {dest / "SHA256SUMS"}
    for name in expected:
        allowed.update(dest / part for part in Path(name).parents if part != Path("."))
    for path in dest.rglob("*"):
        require(path.name.lower() not in {"models", "callbacks", "verification", "server-lock.json", "sources.json"}
                and path in allowed and not path.is_symlink() and dest in path.resolve().parents,
                f"Unexpected stub path: {path.relative_to(dest)}")
    for name, data in expected.items():
        path = dest / name
        text = path.read_text(encoding="utf8")
        require(not re.search(r"(?i)(?:[A-Z]:[/\\]|/home/|/users/|\\\\|"
                              r"\.(?:gds|oas|scs|lib|drc|lvs|rcx)\b|(?:server-lock|sources)\.json)", text),
                f"Unexpected path or asset reference in {name}")
        require((json.loads(text) if isinstance(data, dict) else text) == data,
                f"Non-interface data in {name}")
    sums = "".join(hashlib.sha256((dest / name).read_bytes()).hexdigest() + "  " + name + "\n"
                   for name in sorted(expected))
    require((dest / "SHA256SUMS").read_bytes() == sums.encode("utf8"), "Inconsistent stub inventory")
    return dict(ok=True, methods=len(api.methods), layers=len(api.layers), api_sha256=api.digest())


def export(source, out, archive, contract):
    require(not out.is_symlink(), "Choose a regular destination directory")
    source, out = source.resolve(), out.resolve()
    require(source not in out.parents and source != out, "Output must be outside the source pack")
    require(not out.exists() or (out.is_dir() and not any(out.iterdir())), "Output directory must be empty")
    if archive:
        archive = archive.resolve()
        require(not archive.exists() and archive != out and source not in archive.parents and out not in archive.parents,
                "Choose a new archive outside the source and output trees")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "pack"
        original = generate(source, stage)
        sums = contract.compute_sha256sums_lines(stage, "stub")
        write(stage / "SHA256SUMS", "\n".join(sums)+"\n")
        proof = audit(stage, original)
        result = contract.check_pdk(stage, False, True)
        require(result["ok"], "; ".join(result["errors"]))
        meta = read(stage / "pdk.json")
        payload = dict(ok=True, id=meta["id"], version=meta["version"], pack_kind="stub",
                       directory=str(out), files=len(sums)+1, interface=proof)
        if archive:
            archive.parent.mkdir(parents=True, exist_ok=True)
            members = {p.relative_to(stage).as_posix(): p.read_bytes() for p in stage.rglob("*") if p.is_file()}
            contract.write_archive(archive, meta["id"], members, exclusive=True)
            payload.update(archive=str(archive), sha256=contract.sha256_file(archive), size_bytes=archive.stat().st_size)
        if out.exists():
            out.rmdir()
        stage.rename(out)
        return payload
