"""Rebuild the self-contained teaching packs from pinned, local MIT inputs."""
import argparse
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "scripts/openpdk"
sys.path.insert(0, str(ROOT))
import pdk
import generate_logic
from openpdk_inputs import CORNERS, LOCK, models
from interconnect import extra_views, synthetic
from rnl_support import mos_bulk_rules

NODES = pdk.read_json(SRC / "nodes.json")
LAYERS = pdk.read_json(SRC / "layers.json")
DEVICES = {pol + "ch" + vt: pol + "mos" for vt in ("", "_lvt", "_hvt") for pol in "np"}
DEVICES.update(rpoly="res", mom="cap")
# RNL 0.4 pin positions in device terminal order, for the catalog only.
SYMBOLS = {
    "nmos": ("NMOS_4TERM", "rnl-std-semiconductors", {"d": (0, 2), "g": (-3, 0), "s": (0, -2), "b": (0, 0)}),
    "pmos": ("PMOS_4TERM", "rnl-std-semiconductors", {"d": (0, -2), "g": (-3, 0), "s": (0, 2), "b": (0, 0)}),
    "res": ("RESISTOR", "rnl-std-basic", {"p": (0, 2), "n": (0, -2)}),
    "cap": ("CAPACITOR", "rnl-std-basic", {"p": (0, 2), "n": (0, -2)}),
}
SAMPLES = {"main": "devices", "ota": "ota", "rc": "rc"}
REV = LOCK["openpdk"]


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, str):
        data = json.dumps(data, indent=2)
    path.write_bytes((data.rstrip() + "\n").encode())


def source(name):
    return (SRC / name).read_text(encoding="utf8")


def symbols(dest, name):
    package = "pdk-" + name
    header = ['@RNL(type="header") {', '  @VERSION("0.4");', f'  @PACKAGE(name="{package}", version="0.1");']
    body, cells, rows = [], [], []
    example = ["* All eight device models", f'* @RNL(type="header") {{ @VERSION("0.4"); @USE-PACKAGE(name="{package}", version="0.1", path="symbols.rnl"); }}']
    positions = []
    for i, (cell, family) in enumerate(DEVICES.items()):
        mos = family.endswith("mos")
        typ = {"res": "resistor", "cap": "capacitor"}.get(family, family)
        terms = ["D", "G", "S", "B"] if mos else ["A", "B"]
        symbol = name.upper() + "_" + cell
        header.append(f'  @DEVICE(name="*", model="{cell}", terminals={json.dumps(terms)}, type="{typ}");')
        resolved, provider, coords = SYMBOLS[family]
        roles = list(coords)
        label = ' => @TEXT("${model}", key="model", size=0.85)' if mos else ""
        body.append(f'  # @SELECT-INSTANCE(model="{cell}", recursive=true) => '
                    f'@SET-SYMBOL(terminals={json.dumps(roles)}) ${resolved}{label};')
        pins = [dict(name=term, x=x, y=y, direction="input" if term == "G" else "inout")
                for term, (x, y) in zip(terms, coords.values())]
        cells.append(dict(cell=cell, terminals=terms, symbol=symbol, model=cell, pins=pins,
                          family=typ, selectors=[cell], order="spice", source="synthetic",
                          resolved_symbol=resolved, symbol_terminals=roles, symbol_package=provider))
        rows.append([cell, cell, symbol, " ".join(terms), "spice", cell, cell, "exact"])
        inst = ("M" if mos else family[0].upper()) + str(i+1)
        example.append(f"{inst} " + " ".join(t.lower()+str(i) for t in terms) + f" {cell} w=1u l=1u")
        if not mos:
            positions.append(f'*   #{inst} @SET-SYMBOL ${resolved};')
        positions.append(f"*   #{inst} @PLACE({i%4*14}, {-(i//4)*14});")
    for provider in sorted({c["symbol_package"] for c in cells}):
        header.append(f'  @USE-PACKAGE(name="{provider}", version="0.4");')
    body.extend(mos_bulk_rules(cells))
    d = dest / "frontend/symbols"
    write(d/"symbols.rnl", "\n".join(header+["}", "@RNL {"]+body+["}"]))
    write(d/"example.sp", "\n".join(example+["* @RNL {"]+positions+["* }", ".end"]))
    write(d/"catalog.json", dict(node=name, package=package, version="0.1", count=len(cells), cells=cells))
    with (dest/"devices.csv").open("w", encoding="utf8", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow("cell model rnl_symbol terminal_order order_source callback_key laylark_method join".split())
        w.writerows(rows)
    return dict(package=package, version="0.1", count=len(cells), pins=sum(len(c["pins"]) for c in cells))


def styles(name):
    # All six public display tables have identical drawing packets.
    result = pdk.read_json(SRC/"display.json")
    result["title"] = name + " / 1P4M"
    return result


def layouts(dest, name, node):
    work = dest/"backend/laylark"
    tech = work/"tech"
    write(tech/"devices.lyk", source("devices.lyk"))
    write(tech/"viewer.styles.json", styles(name))
    write(dest/"backend/styles/viewer.styles.json", styles(name))
    values = "\n".join(f'        "{k}": {v},' for k,v in node["d"].items())
    write(tech/"tech.lyk", f'''# SPDX-License-Identifier: MIT
from __future__ import laylark_0_2

load("devices.lyk", "Devices")


class Tech(Devices):
    tool_config = {{"viewer": "viewer.styles.json"}}
    dbu = 1 * nm
    grid = {node["grid"]}
    cuts = {tuple(map(tuple,node["cuts"]))}
    d = {{
{values}
    }}
''')
    for case in ("ota","rc"):
        header = f'* @RNL(type="header") {{ @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-basic", version="0.4"); @USE-PACKAGE(name="pdk-{name}", version="0.1", path="../../../frontend/symbols/symbols.rnl"); }}'
        lines = source(case+".spi").splitlines()
        lines.insert(1,header)
        write(work/"app"/(case+".spi"), "\n".join(lines))
    exe = pdk.resolve_tool("laylark","LAYLARK_CLI")
    if not exe:
        raise RuntimeError("Set LAYLARK_CLI to Laylark 0.2")
    result = {}
    for case in SAMPLES:
        write(work/"app"/(case+".lyk"), source(case+".lyk"))
        cfg = dict(schema="laylark.eval_config",schema_version="0.2",entry_root="app",
                   entry_file=case+".lyk",entry_name="main", roots={
                       "app": dict(path="app",mounts={"pdk":"tech"}),
                       "tech": dict(path="tech", maturity="placeholder")})
        write(work/(case+".json"), cfg)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"build"
            pdk.run_cmd([exe,"build","--config",case+".json","--out-dir",str(out),"--check",
                         "--check-level","full","--fail-on","violation,unchecked"], work)
            report = pdk.read_json(out/"check-report.json")
            result[case] = sum(t["summary"]["state_counts"]["satisfied"] for t in report["tops"])
            samples = dest/"backend/samples"
            samples.mkdir(exist_ok=True)
            shutil.copyfile(out/"layout.gds", samples/(case+".gds"))
    return result


def generate(name, node, openpdk=None, openstd=None):
    d = ROOT/name
    process = dict(id=name, layers=LAYERS, **node)
    write(d/"process.json", process)
    for path in ("LICENSE", "LICENSE.openpdk"):
        shutil.copyfile((ROOT if path=="LICENSE" else SRC)/path, d/path)
    write(d/"ORIGIN.md", f"""# {name} provenance

The public [OpenPDK snapshot](https://github.com/ted-team/openpdk/tree/{REV}/pdks/{name})
and its MIT SDK supply the layer pairs, display packets, rule table, nominal supply, dimensions and device geometry. See LICENSE.openpdk.
The shared implementation ports the layout equations into Laylark and adds
explicit body access, tap generation, routing and connectivity.

The upstream Spectre files in frontend/models/spectre are preserved with LF line endings.
The ngspice library embeds the five BSIM4.8.1 corners and translates the passive
equations to geometric R/C primitives. The metal stack follows the OpenPDK SDK.

[OpenSTD](https://github.com/ted-team/OpenSTD/tree/{LOCK["OpenSTD"]}/stdcells/{name})
supplies the BWP12T masters, LEF, Verilog, expanded CDL and Liberty files under
the same MIT notice (LICENSE.openpdk). The native CDL is named cells.sp.
PlainAnalog supplies the portable aliases, symbols, layout wrappers, callbacks,
poly RC estimates and limited checks under LICENSE.
No measurements or manufacturing qualification are implied.
""")
    models_dir = d/"frontend/models"
    write(models_dir/"models.lib", models(d, node, openpdk))
    write(models_dir/"smoke.cir", source("smoke.cir").replace("@VDD@",str(node["vdd"])))
    write(models_dir/"verify.py", source("verify.py"))
    write(d/"frontend/callbacks/callback.py", source("callback.py"))
    syms = symbols(d, name)
    results = layouts(d, name, node)
    write(d/"verification/run_klayout.py", source("run_klayout.py"))
    write(d/"verification/drc/README.md", """# DRC scope

The headless runner reads process.json. It checks all 44 rule entries on
the rectilinear examples and four extra mask/landing checks. Gate extensions
assume vertical gates and horizontal active. Conditional implant, well and
contact enclosures operate on overlapping islands. This is a teaching
subset, without density, antenna, pattern checks or signoff coverage.""")
    write(d/"verification/lvs/README.md", """# LVS scope

The headless runner flattens GDS in memory, builds conductor islands, attaches
metal, gate poly, well and substrate text ports, connects physical cuts and
well taps, and compares a
bijection of extracted and reference nets. MOS source and drain may exchange.
Use GDS texttype 0, 1 or 2 on metals, 2 (PO), 5 (NW) or 250 (PSUB).
Place text inside the intended conductor. A substrate label identifies the
local implicit P region. It does not create a physical tap. Explicit top
labels take precedence over instance-local labels. On flat portable cells
the public texttype 0 alias takes precedence at the same location.
Supported inputs are small flat subcircuits with one device per line,
literal w/l, vertical single-finger MOS (four terminals), horizontal rpoly
and regular rectangular MOM combs. See the rc example for the equivalent
width and length of a comb. No general SPICE elaboration, parasitics,
finger reduction or device matching by tolerance is provided.""")
    write(d/"verification/pex/README.md", source("pex.md"))
    write(d/"verification/pex/stack.json", synthetic(process))
    libs = generate_logic.generate(name, openstd)
    def cap(tool, entries, notes, status="ready", **fields):
        return dict(status=status, tool=tool, entries=entries, notes=notes, **fields)
    caps = dict(
        models=cap("ngspice", ["frontend/models/"+k for k in ("models.lib","smoke.cir","verify.py")],
                   "OpenPDK BSIM4.8.1 and geometric R/C. Five ngspice sections. Spectre MC supplied separately.",
                   corners=list(CORNERS), mos_model="BSIM4.8.1",
                   spectre=dict(entry="frontend/models/spectre/toplevel.scs", sections=[*CORNERS, "mc"])),
        callbacks=cap("Python 3.9+", ["frontend/callbacks/callback.py","process.json"],
                      "Standard library sizing and grid checks for all eight entries."),
        symbols=cap("RNL 0.4", ["frontend/symbols/"+k for k in ("symbols.rnl","catalog.json","example.sp")],
                    "Standard RNL symbols mapped in device terminal order."),
        layout=cap("Laylark 0.2", ["backend/laylark/"+k+".json" for k in SAMPLES]+[
            "backend/laylark/tech/tech.lyk","backend/laylark/tech/devices.lyk","backend/styles/viewer.styles.json"],
            "Four-metal placeholder. MOS width is total width. Development builds only.",
            laylark_root="backend/laylark/tech", laylark_entry="tech.lyk"),
        drc=cap("pa-verify",["verification/run_klayout.py","verification/drc/README.md","process.json"],
                "Rectilinear teaching rules with vertical gate extensions. No signoff.",
                runner="python", script="verification/run_klayout.py"),
        lvs=cap("pa-verify",["verification/run_klayout.py","verification/lvs/README.md"],
                "Flat single-finger MOS, rectangular poly resistors and regular combs with literal W/L.",
                runner="python", script="verification/run_klayout.py"),
        **extra_views())
    caps["models"]["entries"].append(caps["models"]["spectre"]["entry"])
    native = "stdcells/native/"
    caps["stdcells"]["native"] = dict(
        family="BWP12T", cell_count=82, catalog=native+"catalog.json",
        laylark_entry=native+"cells.lyk", method="native",
        liberty={corner: native+item["path"] for corner, item in libs.items()})
    caps["stdcells"]["entries"].extend(native+f for f in (
        "catalog.json", "cells.sp", "cells.v", "cells.gds", "cells.lef", "symbols.rnl",
        "example.sp", "cells.lyk", "eval-config.json"))
    caps["stdcells"]["entries"].extend(caps["stdcells"]["native"]["liberty"].values())
    caps["stdcells"]["notes"] = "21 portable aliases over 82 OpenSTD cells. Native rows require TAPCELL."
    drc = [dict(name=k, gds=f"backend/samples/{k}.gds", top_cell=v) for k,v in SAMPLES.items()]
    lvs = [dict(case, reference_netlist=f"backend/laylark/app/{case['name']}.spi",
                reference_subckt=case["name"]) for case in drc[1:]]
    write(d/"pdk.json",dict(schema=pdk.SCHEMA_VERSION,id=name,version="0.6.0",
        title=f"{name} synthetic teaching CMOS",description="Placeholder only. Not for tapeout.",
        license="MIT",license_files=["LICENSE","LICENSE.openpdk"],pack_kind="complete",maturity="placeholder",
        process=dict(stack="1P4M",dbu_nm=1,grid_nm=round(1000*node["grid"]),nominal_vdd_v=node["vdd"],
                     feature_size_nm=int(name[4:])),
        symbols=syms, layouts=results, capabilities=caps,
        verification=dict(klayout_runner="verification/run_klayout.py",drc_cases=drc,lvs_cases=lvs)))
    write(d/"README.md", source("pack.md.in").replace("@ID@",name).replace("@VDD@",str(node["vdd"])))
    pdk.export_toa(d)
    pdk.write_toa_index(pdk.discover_pdks())
    print(name, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="node identifiers, default all six")
    parser.add_argument("--openpdk", type=Path, help="Read the pinned OpenPDK checkout instead of shipped cards")
    parser.add_argument("--openstd", type=Path, help="Read the pinned OpenSTD checkout instead of native views")
    args = parser.parse_args()
    for key in args.names or NODES:
        if key not in NODES:
            parser.error(f"unknown identifier {key}")
        generate(key, NODES[key], args.openpdk, args.openstd)
