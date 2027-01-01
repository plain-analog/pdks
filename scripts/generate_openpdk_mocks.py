"""Rebuild the self-contained teaching packs from pinned, local MIT inputs."""
import argparse
import csv
import json
import re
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
from interconnect import extra_views, synthetic

NODES = pdk.read_json(SRC / "nodes.json")
LAYERS = pdk.read_json(SRC / "layers.json")
DEVICES = {pol + "ch" + vt: pol + "mos" for vt in ("", "_lvt", "_hvt") for pol in "np"}
DEVICES.update(rpoly="res", mom="cap")
SAMPLES = {"main": "devices", "ota": "ota", "rc": "rc"}
REV = "ae7bd2d86f2cc6803fd210ce6a4a7c18d21b459b"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, str):
        data = json.dumps(data, indent=2)
    path.write_bytes((data.rstrip() + "\n").encode())


def source(name):
    return (SRC / name).read_text(encoding="utf8")


def models(node):
    # Independent teaching curves. Tox and junction depth scale smoothly,
    # and TT threshold tracks supply. Disable geometry-dependent Vth rolloff.
    vdd = node["vdd"]
    scale = (node["d"]["po_w"] / 0.18) ** 0.5
    lines = ["* Synthetic BSIM3v3.3 and geometry R/C. Simulation exercises only."]
    for corner, speed, shift in (("tt", 1, 0), ("ss", 0.82, 0.03), ("ff", 1.18, -0.03)):
        lines.append(f".lib {corner}")
        for name, family in DEVICES.items():
            if family not in ("nmos", "pmos"):
                continue
            n = family == "nmos"
            vt = -0.045 if name.endswith("_lvt") else 0.045 if name.endswith("_hvt") else 0
            threshold = (0.235 + shift + vt) * vdd * (1 if n else -1)
            lines.extend([
                f".model {name} {family} (level=8 version=3.3.0 tnom=27",
                f"+ tox={4.5*scale:.6g}n xj={0.1*scale:.6g}u nch=2e17",
                f"+ vth0={threshold:.6g} u0={(400 if n else 170)*speed:.6g} vsat={1.1e5*speed:.6g}",
                "+ k1=0.45 k2=-0.02 k3=0 dvt0=0 dvt0w=0 nlx=0",
                "+ ua=1e-9 ub=1e-18 uc=-5e-11 nfactor=1.3 rdsw=85",
                "+ pclm=1.2 eta0=0.02 pdiblc1=0.08 pdiblc2=0.005",
                "+ capmod=2 cgso=2e-10 cgdo=2e-10 cgbo=1e-10 cj=1e-3 cjsw=0 cjswg=0)",
            ])
        rc = {"tt": 1, "ss": 1.1, "ff": 0.9}[corner]
        lines.extend([f".model rpoly r (rsh={100*rc:g} defw=1u tnom=27 tc1=0.001)",
                      f".model mom c (cj={2e-4*rc:g} cjsw=0 defw=1u tnom=27)",
                      f".endl {corner}", ""])
    return "\n".join(lines)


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
        drawing = source(family + ".txt").strip()
        body.extend([f"  ${symbol} = {drawing}",
                     f'  # @SELECT-INSTANCE(model="{cell}", recursive=true) => @SET-SYMBOL ${symbol};'])
        pins = []
        for term in terms:
            x, y = re.search(rf"%{term} = \((-?\d+), (-?\d+)\)", drawing).groups()
            pins.append(dict(name=term, x=int(x), y=int(y), direction="input" if term=="G" else "inout"))
        cells.append(dict(cell=cell, terminals=terms, symbol=symbol, model=cell, pins=pins,
                          family=typ, selectors=[cell], order="spice", source="synthetic"))
        rows.append([cell, cell, symbol, " ".join(terms), "spice", cell, cell, "exact"])
        inst = ("M" if mos else family[0].upper()) + str(i+1)
        example.append(f"{inst} " + " ".join(t.lower()+str(i) for t in terms) + f" {cell} w=1u l=1u")
        if not mos:
            positions.append(f'*   #{inst} @SET-SYMBOL(terminals={json.dumps(terms)}) ${symbol};')
        positions.append(f"*   #{inst} @PLACE({i%4*14}, {-(i//4)*14});")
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
        lines = source(case+".spi").replace("@SYMBOL@",name.upper()).splitlines()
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


def generate(name, node):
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

PlainAnalog supplies independent synthetic BSIM3 curves, the R/C mapping,
standard cells, RC estimates, symbols, callbacks and limited physical checks under LICENSE.
The ngspice parameters are teaching choices, not the upstream transistor cards.
No measurements or manufacturing qualification are implied.
""")
    models_dir = d/"frontend/models"
    write(models_dir/"models.lib", models(node))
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
metal text ports, connects overlapping cuts and well taps, and compares a
bijection of extracted and reference nets. MOS source and drain may exchange.
Supported inputs are small flat subcircuits with one device per line,
literal w/l, vertical single-finger MOS (four terminals), horizontal rpoly
and regular rectangular MOM combs. See the rc example for the equivalent
width and length of a comb. No general SPICE elaboration, parasitics,
finger reduction or device matching by tolerance is provided.""")
    write(d/"verification/pex/README.md", source("pex.md"))
    write(d/"verification/pex/stack.json", synthetic(process))
    generate_logic.generate(name)
    def cap(tool, entries, notes, status="ready", **fields):
        return dict(status=status, tool=tool, entries=entries, notes=notes, **fields)
    caps = dict(
        models=cap("ngspice", ["frontend/models/"+k for k in ("models.lib","smoke.cir","verify.py")],
                   "Synthetic BSIM3v3.3 and geometric R/C. Nominal circuit tests only.", corners=["tt","ss","ff"]),
        callbacks=cap("Python 3.9+", ["frontend/callbacks/callback.py","process.json"],
                      "Standard library sizing and grid checks for all eight entries."),
        symbols=cap("RNL 0.4", ["frontend/symbols/"+k for k in ("symbols.rnl","catalog.json","example.sp")],
                    "One named symbol per model, ordered by the device table."),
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
    drc = [dict(name=k, gds=f"backend/samples/{k}.gds", top_cell=v) for k,v in SAMPLES.items()]
    lvs = [dict(case, reference_netlist=f"backend/laylark/app/{case['name']}.spi",
                reference_subckt=case["name"]) for case in drc[1:]]
    write(d/"pdk.json",dict(schema=pdk.SCHEMA_VERSION,id=name,version="0.4.0",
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
    args = parser.parse_args()
    for key in args.names or NODES:
        if key not in NODES:
            parser.error(f"unknown identifier {key}")
        generate(key, NODES[key])
