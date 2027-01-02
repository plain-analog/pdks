"""Headless 1P4M teaching checks for flat, axis-aligned OpenPDK examples."""
import argparse
import json
import math
from pathlib import Path
import re
import tempfile

import klayout.db as db

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "process.json").read_bytes())
LAYERS = SPEC["layers"]
METALS = ("M1", "M2", "M3", "M4")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def port_labels(layout, cell):
    # Read labels on the selected top. A native BWP12T master uses texttype
    # 2. A portable wrapper can supply a public alias at the same point.
    labels = {}
    ports = {k: LAYERS[k][0] for k in (*METALS, "PO", "NW")}
    ports["PSUB"] = 250
    primary = set()
    for key, number in ports.items():
        for purpose in (0, 1, 2):
            idx = layout.find_layer(number, purpose)
            if idx is None:
                continue
            for shape in cell.shapes(idx).each():
                if not shape.is_text():
                    continue
                t = shape.text
                spot = ("POLY" if key == "PO" else key, t.x, t.y)
                if purpose == 0:
                    primary.add(spot)
                elif spot in primary:
                    continue
                labels.setdefault(t.string.lower(), []).append(spot)
    return labels


def geometry(path, top):
    layout = db.Layout()
    layout.read(str(path))
    cell = layout.cell(top) if top else layout.top_cell()
    require(cell is not None and abs(layout.dbu - 0.001) < 1e-10, "missing top or non-nm database")
    labels = port_labels(layout, cell)
    cell.flatten(True)
    if not labels:
        labels = port_labels(layout, cell)
    flat = {}
    for key, ld in LAYERS.items():
        shapes = cell.shapes(layout.layer(*ld))
        region = db.Region(shapes)
        region.min_coherence = True
        flat[key] = region.merged()
    require(any(not v.is_empty() for v in flat.values()), "no supported geometry")
    flat["PSUB"] = db.Region(cell.bbox().enlarged(1000)) - flat["NW"]
    return cell.name, flat, labels


def nm(um):
    return round(um * 1000)


def drc(path, top):
    name, r, _ = geometry(path, top)
    bad = {}
    od, po, ct = r["OD"], r["PO"], r["CT"]
    gate = od & po
    for key, rule in SPEC["rules"].items():
        op, first, *args = rule
        a = r[first]
        if op == "disjoint":
            hits = (a & r[args[0]]).count()
        else:
            d = nm(args[-1])
            if op == "width":
                hits = a.width_check(d).count()
            elif op == "spacing":
                hits = a.space_check(d).count()
            elif op == "exact_width":
                hits = sum(not p.is_box() or p.bbox().width() != d or p.bbox().height() != d
                           for p in a.each())
            elif op == "spacing2":
                other = r[args[0]]
                if key == "PO.S.CT":
                    other = ct.overlapping(od)
                if key == "NW.S.OD":
                    other = od - r["NW"]
                hits = a.separation_check(other, d).count()
                if key == "RES.S.CT":
                    hits += (a & other).count()
            elif op == "enclosure":
                other = r[args[0]]
                if first in ("OD", "PO", "NP", "PP", "NW"):
                    other = other.overlapping(a)
                hits = (other.sized(d) - a).count()
            elif op == "extension":
                # Vertical gate fingers through horizontal OD stripes.
                required = gate.sized(0, d, 2) if first == "PO" else gate.sized(d, 0, 2)
                hits = (required - a).count()
            else:
                raise ValueError("unknown rule " + key)
        if hits:
            bad[key] = hits
    extra = {"CT.landing": (ct - (od | po)).count(), "CT.gate": (ct & gate).count(),
             "OD.implant": (od - (r["NP"] | r["PP"])).count(),
             "VT.conflict": (r["LVT"] & r["HVT"]).count()}
    bad.update({k: v for k, v in extra.items() if v})
    return dict(ok=not bad, top=name, rules_checked=len(SPEC["rules"])+len(extra), violations=bad)


class Network:
    """Vertices are disjoint conductor islands. Edges come from actual cut overlaps."""
    def __init__(self, r):
        self.nodes = {}
        self.parent = []
        for layer in (*METALS, "PSUB", "NW", "SD", "POLY"):
            self.nodes[layer] = []
            for poly in r[layer].each():
                n = len(self.parent)
                self.nodes[layer].append((n, db.Region(poly)))
                self.parent.append(n)
        for cut, lower, upper in (("CT", ("SD", "POLY"), "M1"), ("V1", ("M1",), "M2"),
                                  ("V2", ("M2",), "M3"), ("V3", ("M3",), "M4")):
            for poly in r[cut].each():
                q = db.Region(poly)
                ids = [i for layer in lower for i in self.hits(layer, q)]
                above = self.hits(upper, q)
                require(ids and above, "unlanded " + cut)
                self.join(ids + above)
        for implant, body in (("PP", "PSUB"), ("NP", "NW")):
            for i, active in self.nodes["SD"]:
                for j in self.hits(body, active & r[implant]):
                    self.join([i, j])

    def hits(self, layer, area):
        return [i for i, poly in self.nodes[layer] if not (poly & area).is_empty()]

    def root(self, n):
        while self.parent[n] != n:
            n = self.parent[n]
        return n

    def join(self, nodes):
        for i in nodes[1:]:
            self.parent[self.root(i)] = self.root(nodes[0])

    def net(self, layer, area):
        result = {self.root(i) for i in self.hits(layer, area)}
        require(len(result) == 1, f"ambiguous or missing {layer} access at {area.bbox()}")
        return result.pop()


def probe(x, y):
    return db.Region(db.Box(x, y, x+1, y+1))


def comb(r, graph, marker):
    """Measure an alternating rectangular comb independently on each occupied metal."""
    fw = nm(SPEC["d"]["mom_fw"])
    span, height = marker.width(), marker.height()
    length = height - 3 * fw
    count = (span + fw) // (2 * fw)
    require(count >= 2 and length > fw and span == (2*count-1)*fw, "invalid comb envelope")
    x, y = marker.left, marker.bottom
    terminals = [set(), set()]
    layers = 0
    for metal in METALS:
        plates = r[metal] & db.Region(marker)
        if plates.is_empty():
            continue
        expected = db.Region()
        for side, off in enumerate((0, height-fw)):
            bus = db.Region(db.Box(x, y+off, x+span, y+off+fw))
            terminals[side].add(graph.net(metal, bus))
            expected += bus
        for j in range(count):
            a, b = x + 2*j*fw, y + (1+j%2)*fw
            expected.insert(db.Box(a, b, a+fw, b+length))
        require((plates ^ expected).is_empty(), "broken or unsupported MOM fingers")
        layers += 1
    require(all(len(t) == 1 for t in terminals), "MOM plates missing or open between layers")
    return "mom", (1000*(count-1)*layers, length-fw), tuple(t.pop() for t in terminals)


def extract(path, top):
    name, r, labels = geometry(path, top)
    r["SD"] = r["OD"] - r["PO"]
    r["POLY"] = r["PO"] - r["RES"]
    graph = Network(r)
    ports = {}
    for label, points in labels.items():
        nets = {graph.net(layer, probe(x, y)) for layer, x, y in points}
        require(len(nets) == 1, f"split port {label}")
        ports[label] = nets.pop()
    devices = []
    for gate in (r["OD"] & r["POLY"]).each():
        b, area = gate.bbox(), db.Region(gate)
        require(gate.is_box(), "nonrectangular gate")
        pol = "p" if (area - r["NW"]).is_empty() else "n"
        require((area - r[pol.upper()+"P"]).is_empty(), "missing channel implant")
        vt = [k.lower() for k in ("LVT","HVT") if not (area & r[k]).is_empty()]
        require(len(vt) <= 1, "conflicting threshold markers")
        model = "_".join([pol+"ch"] + vt)
        nodes = (graph.net("SD", probe(b.left-1,b.center().y)), graph.net("POLY", area),
                 graph.net("SD", probe(b.right,b.center().y)),
                 graph.net("NW" if pol=="p" else "PSUB", area))
        devices.append((model, (b.height(), b.width()), nodes))
    for body in (r["PO"] & r["RES"]).each():
        require(body.is_box(), "nonrectangular resistor")
        b = body.bbox()
        devices.append(("rpoly", (b.height(), b.width()),
                        (graph.net("POLY",probe(b.left-1,b.center().y)),
                         graph.net("POLY",probe(b.right,b.center().y)))))
    for marker in r["MOM"].each():
        require(marker.is_box(), "nonrectangular MOM marker")
        devices.append(comb(r, graph, marker.bbox()))
    return name, ports, devices


def dimension(value):
    match = re.fullmatch(r"([0-9.]+(?:e[+-]?\d+)?)([unm]?)", value)
    require(match, "expected a literal geometry")
    number = float(match[1]) * {"":1e9, "m":1e6, "u":1e3, "n":1}[match[2]]
    require(number > 0 and math.isclose(number, round(number), abs_tol=1e-6), "off-DBU geometry")
    return round(number)


def schematic(path, subckt):
    ports, devices = [], []
    for line in path.read_text(encoding="utf8").lower().splitlines():
        t = line.split()
        if not t or t[0].startswith("*"):
            continue
        if not ports:
            if t[:2] == [".subckt", subckt.lower()]:
                ports = t[2:]
            continue
        if t[0] == ".ends":
            require(devices or set(ports) == {"vdd", "vss"}, "empty electrical subcircuit")
            return ports, devices
        count = {"m":4, "r":2, "c":2}.get(t[0][0])
        require(count and len(t) >= count+4, "expected flat MOS/R/C and W,L")
        par = dict(v.split("=",1) for v in t[count+2:])
        require(len(par) == len(t) - count - 2, "duplicate device parameter")
        allowed = {"w", "l", "m", "nf"} if count == 4 else {"w", "l"}
        require({"w","l"} <= set(par) <= allowed, "expected w/l and optional MOS m/nf")
        model = t[count+1]
        require((t[0][0],model) in {("r","rpoly"),("c","mom")} or
                (count == 4 and re.fullmatch("[np]ch(_[lh]vt)?", model)), "unsupported model")
        width, length = dimension(par["w"]), dimension(par["l"])
        m, nf = par.get("m", "1"), par.get("nf", "1")
        require(all(re.fullmatch(r"[1-9][0-9]*", x) for x in (m, nf)),
                "m and nf must be positive integer literals")
        m, nf = int(m), int(nf)
        require(width % nf == 0, "finger width is off DBU")
        devices.append((model, (width // nf, length), tuple(t[1:count+1]), m * nf))
    raise ValueError("missing or unfinished subcircuit")


def counted(devices):
    """Group equal units using the same terminal symmetries as matches()."""
    groups = {}
    for model, size, pins, count in devices:
        if len(pins) == 4 and pins[0] > pins[2]:
            pins = (pins[2], pins[1], pins[0], pins[3])
        elif len(pins) == 2 and pins[0] > pins[1]:
            pins = pins[::-1]
        key = (model, size, pins)
        groups[key] = groups.get(key, 0) + count
    return [(model, (*size, count), pins) for (model, size, pins), count in groups.items()]


def matches(reference, actual, mapping):
    # Bijection preserves shorts and opens. Internal names are arbitrary.
    if len(reference) != len(actual) or len(set(mapping.values())) != len(mapping):
        return False
    if not reference:
        return True
    model, size, terms = reference[0]
    for i, (kind, dims, pins) in enumerate(actual):
        if (kind, dims) != (model, size):
            continue
        flip = (pins[2],pins[1],pins[0],pins[3]) if len(pins)==4 else pins[::-1]
        for order in (pins, flip):
            trial = mapping.copy()
            if all(trial.setdefault(key, net) == net for key, net in zip(terms, order)):
                if matches(reference[1:], actual[:i]+actual[i+1:], trial):
                    return True
    return False


def lvs(gds, top, path, subckt):
    name, ports, layout = extract(gds, top)
    pins, reference = schematic(path, subckt)
    physical = counted((*device, 1) for device in layout)
    ok = sorted(ports)==sorted(pins) and matches(counted(reference), physical, ports)
    return dict(ok=ok, top=name, ports=sorted(ports), models=sorted(d[0] for d in layout),
                schematic_devices=len(reference), schematic_units=sum(d[3] for d in reference),
                extracted_devices=len(layout))


def check_four_terminal(samples, tmp):
    """Exercise the six actual gallery MOS masters without adding body straps."""
    src = db.Layout()
    src.read(str(samples/"main.gds"))
    instances = sorted((i for i in src.cell("devices").each_inst()
                        if i.cell.name.startswith("MOS_")), key=lambda i: i.trans.disp.x)
    devices = ("nch", "nch_lvt", "nch_hvt", "pch", "pch_lvt", "pch_hvt")
    require(len(instances) == len(devices), "incomplete MOS gallery")
    tests = {}
    for j, (inst, model) in enumerate(zip(instances, devices)):
        layout = db.Layout()
        layout.dbu = src.dbu
        top = layout.create_cell("UNIT")
        top.copy_tree(inst.cell)
        sd = sorted((s.bbox() for s in top.shapes(layout.layer(*LAYERS["M1"])).each()),
                    key=lambda b: b.left)
        poly = top.bbox(layout.layer(*LAYERS["PO"]))
        for key, num, at in (("S", 10, sd[0].center()), ("D", 10, sd[1].center()),
                             ("G", 2, poly.center()), ("B", 5 if j >= 3 else 250, poly.center())):
            top.shapes(layout.layer(num, j % 3)).insert(db.Text(key, db.Trans(at)))
        file, netlist = tmp/"unit.gds", tmp/"unit.spi"
        layout.write(str(file))
        card = (f".subckt unit d g s b\nM1 d g s b {model} w=1u "
                f"l={SPEC['d']['default_l']}u\n.ends unit\n")
        netlist.write_text(card, encoding="ascii")
        tests[model+"_dgsb"] = lvs(file, "UNIT", netlist, "unit")["ok"]
        netlist.write_text(card.replace("M1 d g s b", "M1 d b s g"), encoding="ascii")
        tests[model+"_gate_body_swap"] = not lvs(file, "UNIT", netlist, "unit")["ok"]
    return tests


def check_multiplicity(samples, tmp):
    """A four-finger device is different from a single channel of the same total width."""
    cases = {}
    net = tmp/"multiplicity.spi"
    for name, params, expected in (
        ("parallel", "w=5u m=4", True),
        ("mixed", "w=10u nf=2 m=2", True),
        ("wide", "w=20u", False),
        ("wrong_nf", "w=20u nf=2", False),
        ("double_count", "w=20u nf=4 m=4", False),
    ):
        net.write_text(f".subckt mf d g s vss\nM1 d g s vss nch l=0.5u {params}\n.ends mf\n",
                       encoding="ascii")
        cases["mf_"+name] = lvs(samples/"mf.gds", "mf", net, "mf")["ok"] == expected
    for kind, params in (("zero", "nf=0"), ("fraction", "m=1.5"),
                         ("duplicate", "nf=2 nf=4"), ("off_dbu", "nf=3")):
        net.write_text(f".subckt mf d g s vss\nM1 d g s vss nch w=20u l=0.5u {params}\n.ends mf\n",
                       encoding="ascii")
        try:
            schematic(net, "mf")
        except ValueError:
            cases["reject_"+kind] = True
        else:
            cases["reject_"+kind] = False
    for model in ("rpoly", "mom"):
        pair = (model, (1000, 4000), ("a", "b"), 1)
        reverse = (model, (1000, 4000), ("b", "a"), 1)
        cases[model+"_reversed_pair"] = counted([pair, reverse]) == counted([pair, pair])
        cases[model+"_missing_copy"] = counted([pair, reverse]) != counted([pair])
    return cases


def self_test():
    gds = ROOT/"backend/samples"
    app = ROOT/"backend/laylark/app"
    cases = {k+"_drc":drc(gds/(k+".gds"), None)["ok"] for k in ("main","ota","rc","mf")}
    for k in ("ota","rc","mf"):
        cases[k+"_lvs"] = lvs(gds/(k+".gds"), k, app/(k+".spi"), k)["ok"]
    with tempfile.TemporaryDirectory() as tmp:
        cases.update(check_four_terminal(gds, Path(tmp)))
        cases.update(check_multiplicity(gds, Path(tmp)))
        bad = Path(tmp)/"bad.spi"
        for kind, case, old, new in (("mos_geometry","ota","w=3u","w=5u"),
                                     ("mos_gate","ota","inn   tail","vbias tail"),
                                     ("res_geometry","rc","w=1u","w=2u"),
                                     ("mom_geometry","rc","w=3u","w=5u")):
            text = (app/(case+".spi")).read_text(encoding="utf8")
            bad.write_bytes(text.replace(old, new, 1).encode())
            cases[kind] = not lvs(gds/(case+".gds"), case, bad, case)["ok"]
        ly = db.Layout()
        ly.read(str(gds/"ota.gds"))
        cell = ly.top_cell()
        cell.shapes(ly.layer(10,0)).insert(db.Box(41000,1000,41001,2000))
        broken = Path(tmp)/"broken.gds"
        ly.write(str(broken))
        cases["narrow_wire"] = "M1.W" in drc(broken, "ota")["violations"]
        cell.shapes(ly.layer(12,0)).insert(db.Box(0,10000,400,11000))
        ly.write(str(broken))
        cases["layout_short"] = not lvs(broken, "ota", app/"ota.spi", "ota")["ok"]
    return dict(ok=all(cases.values()), checks=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="cmd")
    for command in ("drc","lvs"):
        p = sub.add_parser(command)
        p.add_argument("--gds", type=Path, required=True)
        p.add_argument("--top")
        p.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        if command == "lvs":
            p.add_argument("--schematic", type=Path, required=True)
            p.add_argument("--subckt", required=True)
    a = parser.parse_args()
    try:
        if a.self_test:
            result = self_test()
        elif a.cmd == "drc":
            result = drc(a.gds, a.top)
        elif a.cmd == "lvs":
            result = lvs(a.gds, a.top, a.schematic, a.subckt)
        else:
            parser.error("choose drc, lvs or --self-test")
    except (OSError, ValueError, RuntimeError) as exc:
        result = dict(ok=False, error=str(exc))
    print(json.dumps(result, indent=None if a.json else 2))
    return int(not result["ok"])


if __name__ == "__main__":
    raise SystemExit(main())
