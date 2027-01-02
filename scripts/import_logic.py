"""Build two self-contained cell subsets from pinned upstream source archives."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile

import klayout.db as db

from logic import FUNCTIONS, pins, ports, symbols, write

ROOT = Path(__file__).resolve().parents[1]
LIBRARIES = {
    "sky130A": ("skywater-pdk-libs-sky130_fd_sc_hd", "sky130_fd_sc_hd",
                "ac7fb61f06e6470b94e8afdf7c25268f62fbd7b1"),
    "gf180mcuD": ("globalfoundries-pdk-libs-gf180mcu_fd_sc_mcu7t5v0", "gf180mcu_fd_sc_mcu7t5v0",
                  "43beb45e4d323a76239de436db2df6732e9a689b"),
}
BASE = "inv_1 inv_2 inv_4 buf_1 buf_2 nand2_1 nand3_1 nor2_1 nor3_1 and2_1 or2_1 xor2_1 xnor2_1 mux2_1"
SUFFIX = {
    "sky130A": "dfxtp_1 dfrtp_1 dlxtp_1 conb_1 conb_1 tapvpwrvgnd_1 fill_1",
    "gf180mcuD": "dffq_1 dffrnq_1 latq_1 tieh tiel filltie fill_1",
}
LAYERS = {"li1": (67,20), "met1": (68,20), "Metal1": (34,0)}
ALIAS = dict(VGND="VSS", VPWR="VDD", VNB="VSS", VPB="VDD", VNW="VDD", VPW="VSS",
             X="Y", Z="Y", ZN="Y", I="A", I0="A", I1="B", RN="RESET_B", E="GATE")


def pinmap(name, pin):
    if pin in ("HI", "LO"):
        return "Y" if name=="TIE"+pin else "UNUSED"
    if name=="MUX2":
        return {"A0":"A","A1":"B"}.get(pin,ALIAS.get(pin,pin))
    return {"A1":"A","A2":"B","A3":"C"}.get(pin,ALIAS.get(pin,pin))


def access(path, name):
    text = path.read_text(encoding="utf8")
    size = list(map(float,re.search(r"SIZE\s+([.\d]+)\s+BY\s+([.\d]+)",text).groups()))
    access = []
    for key, body in re.findall(r"(?ms)^\s*PIN\s+(\w+)\s+(.*?)^\s*END\s+\1\s*$",text):
        target = pinmap(name,key)
        if target=="UNUSED":
            continue
        for op, data in re.findall(r"\b(LAYER|RECT|POLYGON)\s+([^;]+);",body):
            if op=="LAYER":
                layer = LAYERS[data.strip()]
                continue
            coords = [round(float(x)*1000) for x in data.split()]
            if op=="RECT":
                boxes = [db.Box(*coords)]
            else:
                poly = db.Polygon([db.Point(x,y) for x,y in zip(coords[::2],coords[1::2])])
                segments = db.Region(poly).decompose_trapezoids_to_region()
                boxes = [p.bbox() for p in segments.each()]
                if not (db.Region(poly)^db.Region(boxes)).is_empty():
                    raise ValueError("non-Manhattan LEF pin")
            for b in boxes:
                access.append([target,*layer,b.left/1000,b.bottom/1000,b.right/1000,b.top/1000])
    if {a[0] for a in access}!=set(ports(name)):
        raise ValueError((path,access))
    return size, access


def spice(path, sky):
    # Use the CDL dimensions. The source SKY130 .spice widths have a different scale.
    src = path.read_text(encoding="utf8")
    header = re.search(r"(?im)^\.subckt\s+(.*)",src)[1].split()
    rows = [".subckt "+" ".join(header)]
    suffix = "" if sky else "u"  # SKY130 open_pdks scales unitless dimensions by 1 um.
    index = 0
    for line in src.splitlines():
        t = line.split()
        if not t or t[0][0] in "*+.":
            continue
        if t[0].lower().startswith("r") and t[-1]=="short":
            rows.append(" ".join([*t[:3],"1m"]))
            continue
        if t[0][0]!="M":
            raise ValueError(line)
        model = ("sky130_fd_pr__" if sky else "") + t[5]
        args = dict(pair.lower().split("=") for pair in t[6:])
        units = 1 if sky else 1e6
        w,l = [float(x[:-1]) if x.endswith("u") else float(x)*units for x in (args["w"], args["l"])]
        for _ in range(int(args.get("m",1))):
            index += 1
            rows.append(f"X{index} {' '.join(t[1:5])} {model} w={w:g}{suffix} l={l:g}{suffix}")
    rows.append(".ends " + header[0])
    return header[1:], rows


def import_archive(node, file):
    repo, prefix, revision = LIBRARIES[node]
    dst = ROOT/node/"stdcells"
    dst.mkdir(exist_ok=True)
    source = "https://github.com/google/"+repo
    names = (BASE+" "+SUFFIX[node]).split()
    if len(names)!=len(FUNCTIONS):
        raise ValueError("incomplete source map")
    masters = {k: prefix+"__"+suffix for k,suffix in zip(FUNCTIONS,names)}
    wanted = {v+ext for v in masters.values() for ext in (".lef",".cdl",".gds")}
    wanted.add("LICENSE")
    trace = {}
    with tarfile.open(file) as archive:
        for info in archive:
            short = Path(info.name).name
            if short not in wanted or not info.isfile():
                continue
            if not info.name.startswith(repo+"-"+revision+"/"):
                raise ValueError("wrong archive revision")
            data = archive.extractfile(info).read()
            where = {"LICENSE":"LICENSE"}.get(short,short.split(".")[-1]+"/"+short)
            target = dst/where
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
            wanted.remove(short)
            trace[where] = dict(path=info.name.split("/",1)[1],sha256=hashlib.sha256(data).hexdigest())
    if wanted:
        raise ValueError(sorted(wanted))
    write(dst/"sources.json",json.dumps(dict(repo=source,revision=revision,files=trace),indent=2))
    cells, macros, definitions, wrappers = {},{}, {}, []
    layers = set()
    for part, master in masters.items():
        order, circuit = spice(dst/"cdl"/(master+".cdl"),node=="sky130A")
        definitions[master] = circuit
        actual = [pinmap(part,p) for p in order]
        if set(actual)-{"UNUSED"} != set(ports(part)):
            raise ValueError((part,order,actual))
        wrappers += [".subckt "+part+" "+" ".join(ports(part)), "Xu "+" ".join(actual)+" "+master, ".ends "+part]
        size, pads = access(dst/"lef"/(master+".lef"),part)
        source_file = "gds/"+master+".gds"
        ly = db.Layout()
        ly.read(str(dst/source_file))
        layers.update((ld.layer, ld.datatype) for ld in ly.layer_infos())
        if not ly.cell(master) or ly.dbu!=0.001:
            raise ValueError(master)
        for _,a,b,x0,y0,x1,y1 in pads:
            actual_metal = db.Region(ly.cell(master).begin_shapes_rec(ly.layer(a,b)))
            rect = db.Box(*(round(x*1000) for x in (x0,y0,x1,y1)))
            if not (db.Region(rect)-actual_metal).is_empty():
                raise ValueError(f"LEF pin outside metal: {part} {rect}")
        cells[part] = dict(master=master,ports=ports(part),inputs=pins(part)[0],outputs=pins(part)[1],
                           native_ports=order,actual=actual,width_um=size[0],height_um=size[1],
                           gds=source_file,lef="lef/"+master+".lef",cdl="cdl/"+master+".cdl",access=pads)
        macros[part] = [master,*size,pads]
    package = symbols(dst, node, portable=cells)
    write(dst/"catalog.json",json.dumps(dict(schema="plain-analog-stdcells/1",pdk_id=node,
              package=package,cells=cells),indent=2))
    native_units = "micrometres with open_pdks scale=1u" if node == "sky130A" else "explicit um suffix"
    write(dst/"cells.sp", f"* Subcircuits derived from native CDL. Dimensions use {native_units}.\n"+
          "\n".join(x for section in definitions.values() for x in section)+"\n"+"\n".join(wrappers))
    pairs = "".join(f"    ({a}, {b}): layer({a}, {b}),\n" for a,b in sorted(layers))
    write(dst/"data.lyk", "from __future__ import laylark_0_2\n\nLAYERS = {\n"+pairs+"}\nCELLS = "+json.dumps(macros,indent=4))
    write(dst/"cells.lyk",(ROOT/"scripts/imported.lyk").read_text(encoding="utf8"))
    write(dst/"main.lyk", 'from __future__ import laylark_0_2\n\nload("cells.lyk", "stdcell", "LogicTech")\n\n\n'
          '@entry(tech=LogicTech, dbu=LogicTech.dbu, grid=LogicTech.grid)\ndef main():\n'
          + "\n".join(f'    place(stdcell("{part}"))' for part in cells))
    write(dst/"eval-config.json",json.dumps(dict(schema="laylark.eval_config",schema_version="0.2",entry_root="logic",
          entry_file="main.lyk",entry_name="main",roots={"logic":dict(path=".")}),indent=2))
    print(node,len(definitions),"native masters,",len(cells),"interfaces")


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("node",choices=LIBRARIES)
    ap.add_argument("archive",type=Path)
    args = ap.parse_args()
    import_archive(args.node,args.archive)
