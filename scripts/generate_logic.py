"""Adapt OpenSTD's BWP12T views to the native and portable logic interfaces."""
import argparse
import json
from pathlib import Path
import re
import shutil

import klayout.db as db

from logic import FUNCTIONS, pins, ports, symbols, write
from openpdk_inputs import LOCK, install_std

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/openpdk"
MASTERS = {
    "INV_X1": "INVD1", "INV_X2": "INVD2", "INV_X4": "INVD4",
    "BUF_X1": "BUFFD1", "BUF_X2": "BUFFD2",
    "NAND2": "ND2D1", "NAND3": "ND3D1", "NOR2": "NR2D1", "NOR3": "NR3D1",
    "AND2": "AN2D1", "OR2": "OR2D1", "XOR2": "XOR2D1", "XNOR2": "XNOR2D1",
    "MUX2": "MUX2D1", "DFF": "DFQD1", "DFFR": "DFCNQD1", "DLATCH": "LHQD1",
    "TIEHI": "TIEH", "TIELO": "TIEL", "TAP": "TAPCELL", "FILL": "FILL1",
}
ALIASES = dict(I="A", Z="Y", ZN="Y", A1="A", A2="B", A3="C", I0="A", I1="B",
               CP="CLK", CDN="RESET_B", E="GATE")


def read(path):
    return path.read_text(encoding="utf8")


def entry(folder, names, native=False):
    method = "native" if native else "stdcell"
    rel = "../../" if native else "../"
    write(folder/"main.lyk", 'from __future__ import laylark_0_2\n\nload("cells.lyk", "' + method + '")\n'
          'load("@pdk/tech.lyk", "Tech")\n\n\n@entry(tech=Tech, dbu=Tech.dbu, grid=Tech.grid)\ndef main():\n'
          + "\n".join(f'    place({method}("{part}"))' for part in names))
    roots = {"logic": dict(path=".", mounts={"pdk": "pdk"}),
             "pdk": dict(path=rel+"backend/laylark/tech", maturity="placeholder")}
    config = dict(schema="laylark.eval_config", schema_version="0.2", entry_root="logic",
                  entry_file="main.lyk", entry_name="main", roots=roots)
    write(folder/"eval-config.json", json.dumps(config, indent=2))


def parse_lef(leaf, master, layout, metal, grid):
    w, h = map(float, re.search(r"SIZE ([\d.]+) BY ([\d.]+)", leaf).groups())
    if master.bbox(layout.layer(127, 0)) != db.Box(0, 0, round(w*1000), round(h*1000)):
        raise ValueError(f"{master.name}: LEF boundary mismatch")
    directions, pads, labels = {}, [], []
    for key, data in re.findall(r"(?ms)^  PIN (\w+)\n(.*?)^  END \1$", leaf):
        directions[key] = re.search(r"DIRECTION (\w+)", data)[1]
        for op, args in re.findall(r"\b(LAYER|RECT|POLYGON)\s+([^;]+);", data):
            if op == "LAYER":
                ld = metal[args.strip()]
                region = db.Region(master.shapes(layout.layer(*ld)))
            elif op == "RECT":
                xy = [round(float(x)*1000) for x in args.split()]
                if any(k % grid for k in xy) or not (db.Region(db.Box(*xy)) - region).is_empty():
                    raise ValueError(f"{master.name}.{key}: invalid LEF pin")
                pads.append([key, *ld, *(k/1000 for k in xy)])
            else:
                raise ValueError(f"Unsupported LEF pin shape: {op}")
    for i in layout.layer_indices():
        ld = layout.get_info(i)
        for shape in master.shapes(i).each():
            if shape.is_text():
                t = shape.text
                if ld.datatype != 2 or ld.layer != metal["M1"][0]:
                    raise ValueError(f"Unexpected label layer {ld}")
                labels.append([t.string, ld.layer, t.x/1000, t.y/1000])
    if {p[0] for p in labels} != set(directions) or {p[0] for p in pads} != set(directions):
        raise ValueError(f"{master.name}: pin mismatch")
    return [w, h, pads, labels], directions


def portable_gds(folder, raw, part, master, aliases, data):
    """Independent flat companion for tools that require one GDS per cell."""
    ly = db.Layout()
    ly.dbu = raw.dbu
    cell = ly.create_cell(part)
    cell.copy_tree(raw.cell(master))
    width, h, _, labels = data[master]
    if part not in ("TAP", "FILL"):
        tap = ly.create_cell("TAPCELL")
        tap.copy_tree(raw.cell("TAPCELL"))
        cell.insert(db.CellInstArray(tap.cell_index(), db.Trans(round(width*1000), 0)))
        cell.flatten(True)
        width = round(width + data["TAPCELL"][0], 3)
    for key, ld, x, y in labels:
        cell.shapes(ly.layer(ld, 0)).insert(db.Text(aliases[key], round(1000*x), round(1000*y)))
    opts = db.SaveLayoutOptions()
    opts.gds2_write_timestamps = False
    ly.write(str(folder/"gds"/(part+".gds")), opts)
    return width, h


def timing(folder, names):
    libs = {}
    for path in sorted((folder/"lib").glob("*.lib")):
        data = read(path)
        if set(re.findall(r"(?m)^  cell \((\w+)\)", data)) != names:
            raise ValueError(f"Liberty inventory mismatch: {path.name}")
        libs[path.stem.split("_")[2]] = dict(
            path="lib/"+path.name, voltage_v=float(re.search(r"nom_voltage\s*:\s*([.\d]+)", data)[1]),
            temperature_c=float(re.search(r"nom_temperature\s*:\s*(-?[.\d]+)", data)[1]))
    if set(libs) != {"tt", "ss", "ff"}:
        raise ValueError("Expected three OpenSTD timing corners")
    return libs


def generate(node, checkout=None):
    pack = ROOT/node
    spec = json.loads(read(pack/"process.json"))
    dst = pack/"stdcells"
    folder = install_std(pack, checkout)
    raw = db.Layout()
    raw.read(str(folder/"cells.gds"))
    cdl = {key: (terms.split(), body.splitlines()) for key, terms, body in
           re.findall(r"(?ms)^\.SUBCKT (\w+) ([^\n]+)\n(.*?)^\.ENDS \1$", read(folder/"cells.sp"))}
    lef = dict(re.findall(r"(?ms)^MACRO (\w+)\n(.*?)^END \1$", read(folder/"cells.lef")))
    verilog = dict(re.findall(r"(?m)^module (\w+) \(([^)]*)\);", read(folder/"cells.v")))
    if not (len(cdl) == 82 and set(cdl) == set(lef) == set(verilog) == {c.name for c in raw.top_cells()}
            and raw.dbu == 0.001 and set(MASTERS) == set(FUNCTIONS)):
        raise ValueError(f"{node}: inconsistent OpenSTD views")

    data, library = {}, {}
    for name, (terms, body) in cdl.items():
        data[name], dirs = parse_lef(lef[name], raw.cell(name), raw, spec["layers"], round(spec["grid"]*1000))
        if (set(terms) != set(dirs) or terms[-2:] != ["VDD", "VSS"] or
                re.findall(r"\w+", verilog[name]) != terms[:-2]):
            raise ValueError(f"{name}: CDL, Verilog and LEF pins disagree")
        library[name] = dict(ports=terms, inputs=[p for p in terms if dirs[p]=="INPUT"],
                             outputs=[p for p in terms if dirs[p]=="OUTPUT"],
                             width_um=data[name][0], height_um=data[name][1], devices=len(body),
                             accesses=len(data[name][2]),
                             gds="cells.gds", master=name, lef="cells.lef", cdl="cells.sp")
    package = symbols(folder, node+"-bwp12t", native=library)
    libs = timing(folder, set(cdl))
    write(folder/"catalog.json", json.dumps(dict(schema="plain-analog-stdcells/1", pdk_id=node,
          package=package, source=LOCK["OpenSTD"], liberty=libs, cells=library), indent=2))
    layers = sorted((i.layer, i.datatype) for i in raw.layer_infos())
    write(folder/"data.lyk", "from __future__ import laylark_0_2\n\nLAYERS = {\n"
          + "".join(f"    {ld}: layer{ld},\n" for ld in layers) + "}\nCELLS = {\n"
          + "".join(f'    "{name}": {json.dumps(item)},\n' for name, item in data.items()) + "}")
    shutil.copyfile(SOURCE/"native.lyk", folder/"cells.lyk")
    entry(folder, library, native=True)

    portable, bindings = {}, {}
    spice = ["* OpenSTD BWP12T, portable pin aliases. See LICENSE.openpdk."]
    (dst/"gds").mkdir(exist_ok=True)
    for part, master in MASTERS.items():
        order, body = cdl[master]
        names = {p: ALIASES.get(p, p) for p in order}
        if list(names.values()) != ports(part):
            raise ValueError(f"{master}: portable pin mismatch")
        bindings[part] = [master, names]
        spice.append(".subckt " + part + " " + " ".join(ports(part)))
        for line in body:
            tokens = line.split()
            if any(t in ports(part) and t not in names for t in tokens[1:5]):
                raise ValueError("Alias collision in "+master)
            tokens[1:5] = [names.get(t, t) for t in tokens[1:5]]
            spice.append(" ".join(tokens))
        spice.append(".ends "+part)
        w, h = portable_gds(dst, raw, part, master, names, data)
        portable[part] = dict(ports=ports(part), inputs=pins(part)[0], outputs=pins(part)[1],
                              width_um=w, height_um=h, devices=len(body),
                              gds=f"gds/{part}.gds", master=part, native_master=master,
                              pin_aliases=names)
    package = symbols(dst, node, portable=portable)
    write(dst/"cells.sp", "\n".join(spice))
    write(dst/"catalog.json", json.dumps(dict(schema="plain-analog-stdcells/1", pdk_id=node,
          package=package, native_catalog="native/catalog.json", cells=portable), indent=2))
    write(dst/"circuits.lyk", "from __future__ import laylark_0_2\n\nBINDINGS = "+json.dumps(bindings, indent=4))
    shutil.copyfile(SOURCE/"standard.lyk", dst/"cells.lyk")
    shutil.copyfile(SOURCE/"test_logic.py", dst/"test_logic.py")
    shutil.copyfile(SOURCE/"logic.md", dst/"README.md")
    entry(dst, FUNCTIONS)
    print(node, len(portable), "portable names,", len(library), "native cells", flush=True)
    return libs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openstd", type=Path, help="Optional clean OpenSTD checkout at the locked revision")
    parser.add_argument("nodes", nargs="*")
    args = parser.parse_args()
    for node in args.nodes or LOCK["sha256"]:
        generate(node, args.openstd)
