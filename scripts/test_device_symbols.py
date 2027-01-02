"""Validate device model aliases and terminal mappings with the RNL runtime."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from rnl_support import rnl_args

ROOT = Path(__file__).resolve().parents[1]


def read(file):
    return json.loads(file.read_bytes())


def verify_bulk(folder, catalog, work, spectre=False):
    """Check rendered pin count and the independent four-terminal electrical view."""
    n_type = {"NMOS_4TERM", "NDMOS_4TERM", "DEPLETION_NMOS_4TERM"}
    p_type = {"PMOS_4TERM", "PDMOS_4TERM"}
    mark = "//" if spectre else "*"
    lines = ["simulator lang=spectre" if spectre else "* MOS body selection",
             f'{mark} @RNL(type="header") {{ @VERSION("0.4"); '
             f'@USE-PACKAGE(name="{catalog["package"]}", version="{catalog["version"]}", path="symbols.rnl"); }}']
    drawing = [mark + " @RNL {", mark + " &neg @ADD-TO $GROUND_NET_SET; &pos @ADD-TO $SUPPLY_NET_SET;"]
    expected = {}
    seen = set()
    for cell in catalog["cells"]:
        full = cell["resolved_symbol"]
        if full not in n_type | p_type:
            continue
        short = full.removesuffix("_4TERM")
        nmos = full in n_type
        rail, wrong, tagged = ("VSS", "VDD", "neg") if nmos else ("VDD", "VSS", "pos")
        for model in cell.get("selectors", [cell["model"]]):
            # Include an independent source, a source on the rail, and a non-rail S=B.
            cases = [("tail", rail, short), ("tail", tagged, short),
                     (rail, "bias", full), ("bias", "bias", full), ("tail", wrong, full)]
            if full not in seen:
                cases.extend([("tail", rail.lower(), short), ("tail", "0", short if nmos else full),
                              (rail, rail, full)])
                seen.add(full)
            for source, bulk, symbol in cases:
                i = len(expected)
                inst = ("M" if folder.parents[1].name.startswith("mock") else "X") + str(i)
                nodes = f"d{i} g{i} {source} {bulk}"
                lines.append(f"{inst} ({nodes}) {model}" if spectre else f"{inst} {nodes} {model}")
                if source == bulk == rail:
                    drawing.append(f'{mark} #{inst} @SET-SYMBOL(terminals=["d","g","s","b"]) ${full};')
                drawing.append(f"{mark} #{inst} @PLACE({i % 12 * 42}, {-28 * (i // 12)});")
                expected["#" + inst] = (model, symbol, nodes.split())
    assert expected, folder
    name = "bulk.scs" if spectre else "bulk.sp"
    (work / name).write_bytes(("\n".join(lines + drawing + [mark + " }", "" if spectre else ".end", ""])).encode())
    cmd = [os.environ.get("RNL_CLI", "rnl")]
    opts = [name, "--offline", *rnl_args()]
    host = json.loads(subprocess.check_output(cmd + ["snapshot", *opts, "--parts", "host"], cwd=work))
    instances = host["levels"][0]["host"]["instances"]
    assert len(instances) == len(expected)
    for inst in instances:
        model, _, nets = expected[inst["id"]]
        assert [t["name"].lower() for t in inst["terminals"]] == ["d", "g", "s", "b"]
        assert [t["net"].lower() for t in inst["terminals"]] == ["&" + n.lower() for n in nets], model
    for flags in ([], ["--include-std"]):
        doc = json.loads(subprocess.check_output(cmd + ["dump", *opts, *flags], cwd=work))
        assert not doc["failed"] and all(d["severity"] == "hint" for d in doc["diagnostics"]), folder
        lv = doc["levels"][0]
        actual = {v["id"]: lv["symbols"][v["symbol"]] for v in lv["items"] if v["kind"] == "instance"}
        for key, (model, symbol, nets) in expected.items():
            shape = actual[key]
            assert shape["name"] == "$" + symbol, (folder, model, nets, symbol, shape["name"])
            count = 4 if symbol.endswith("_4TERM") else 3
            assert len(shape["pins"]) == count, (model, nets)
            assert [t for pin in shape["pins"] for t in pin["terminals"]] == list("1234"[:count]), model
    return len(expected)


def verify_pack(pack, standard):
    folder = pack / "frontend/symbols"
    catalog = read(folder / "catalog.json")
    items = [(selector, cell) for cell in catalog["cells"]
             for selector in cell.get("selectors", [cell["model"]])]
    lines = [
        "* Interface test only. Each terminal has a separate net.",
        '* @RNL(type="header") { @VERSION("0.4"); '
        f'@USE-PACKAGE(name="{catalog["package"]}", version="{catalog["version"]}", path="symbols.rnl"); }}',
    ]
    for i, (model, cell) in enumerate(items):
        nodes = " ".join(f"n{i}_{j}" for j in range(len(cell["pins"])))
        lines.append(f"X{i} {nodes} {model}")
    lines += ["* @RNL {", *[f"* #X{i} @PLACE({(i % 10)*50}, {-30*(i // 10)});"
                             for i in range(len(items))], "* }", ".end"]

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copyfile(folder / "symbols.rnl", work / "symbols.rnl")
        (work / "test.sp").write_bytes(("\n".join(lines) + "\n").encode())
        args = rnl_args()

        def run(command, *flags):
            return json.loads(subprocess.check_output(
                [os.environ.get("RNL_CLI", "rnl"), command, "test.sp", *args, *flags], cwd=work))

        host = run("snapshot", "--parts", "host")["levels"][0]["host"]
        order = {v["id"]: [t["name"] for t in v["terminals"]] for v in host["instances"]}
        for flags in ([], ["--include-std"]):
            doc = run("dump", *flags)
            assert not doc["failed"] and all(d["severity"] == "hint" for d in doc["diagnostics"]), pack
            lv = doc["levels"][0]
            shapes = {v["id"]: lv["symbols"][v["symbol"]] for v in lv["items"] if v["kind"] == "instance"}
            assert len(shapes) == len(items)
            for i, (model, cell) in enumerate(items):
                key = f"#X{i}"
                pins = cell["pins"]
                # RNL identifiers for numeric SPICE terminals are T1, T2, ...
                terms = [f"T{n}" if n.isdecimal() else n for n in cell.get("terminals", pins)]
                shape = shapes[key]
                assert order[key] == terms and shape["name"] == "$"+cell["resolved_symbol"], (pack, model)
                # Explicit terminals= bindings may be emitted as 1-based positions.
                bound = {terms[int(t)-1] if t.isdecimal() and t not in terms else t: p["pos"]
                         for p in shape["pins"] for t in p["terminals"]}
                assert set(bound) == set(terms), (pack, model, bound)
                roles = cell["symbol_terminals"]
                assert len(terms) == len(roles) == len(set(roles))
                if cell["symbol_package"] == catalog["package"]:
                    assert roles == terms and cell["symbol"] == cell["resolved_symbol"], model
                else:
                    mapping = standard[cell["symbol_package"], shape["name"]]
                    assert set(mapping) == set(roles)
                    assert [bound[t] for t in terms] == [mapping[r] for r in roles], (pack, model)
                for t, pin in zip(terms, pins):
                    if isinstance(pin, dict):
                        assert pin["name"] == t and bound[t] == [pin["x"], pin["y"]], (pack, model, t)
        bulk = sum(verify_bulk(folder, catalog, work, spectre) for spectre in (False, True))
    print(pack.name, len(items), "selectors,", sum(len(c["pins"]) for _, c in items), "pins,", bulk, "bulk cases")


if __name__ == "__main__":
    data = json.loads(subprocess.check_output([os.environ.get("RNL_CLI", "rnl"), "catalog", *rnl_args()]))
    coords = {(s["package"], s["symbol"]): {p["terminal"]: p["at"] for p in s["pins"]}
              for s in data["symbols"]}
    for f in sorted(ROOT.glob("*/pdk.json")):
        if not f.parent.name.startswith("_"):
            verify_pack(f.parent, coords)
