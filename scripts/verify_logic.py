"""Rebuild logic, check all pins, and run per-cell physical verification."""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import klayout.db as db

from logic import FUNCTIONS, LOGIC_PACKAGE, ports
from rnl_support import rnl_args

ROOT = Path(__file__).resolve().parents[1]


def call(cmd, cwd):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=600)
    if result.returncode:
        raise RuntimeError(f"{cmd[0]} failed in {cwd.name}: {(result.stderr+result.stdout).decode('utf8','replace')[:1000]}")
    return result.stdout


def masks(layout, top):
    data = {}
    for i in layout.layer_indices():
        reg = db.Region(top.begin_shapes_rec(i))
        if not reg.is_empty():
            data[str(layout.get_info(i))] = reg
    return data


def check_pv(task):
    runner, path, name, gds, use_cli = task
    for op in ("drc", "lvs"):
        cmd = [*runner, op]
        if use_cli:
            cmd.extend(["--pdk", str(path)])
        cmd.extend(["--gds", str(gds), "--top", name, "--json"])
        if op == "lvs":
            cmd.extend(["--schematic", str(path/"stdcells/cells.sp"), "--subckt", name])
        answer = json.loads(call(cmd, path))
        if not answer["ok"] or answer.get("violations"):
            raise ValueError((name, answer))
    return name


def verify_symbols(folder, catalog):
    """Check each example instance, including cells that share the same drawing."""
    def rnl(*args):
        return call([os.environ.get("RNL_CLI", "rnl"), *args, *rnl_args()], folder)

    for src in ("symbols.rnl", "example.sp"):
        if b"0 errors, 0 violations, 0 warnings" not in rnl("check", src):
            raise ValueError(src)
    level = json.loads(rnl("dump", "example.sp"))["levels"][0]
    drawn = {item["id"]: level["symbols"][item["symbol"]]
             for item in level["items"] if item["kind"] == "instance"}
    host = json.loads(rnl("snapshot", "example.sp", "--parts", "host"))["levels"][0]["host"]
    standard = json.loads(rnl("catalog", "--package", LOGIC_PACKAGE))["symbols"]
    coordinates = {s["symbol"]: {p["terminal"]: p["at"] for p in s["pins"]} for s in standard}
    cells = catalog["cells"]
    if len(drawn) != len(cells) or {i["master"] for i in host["instances"]} != set(cells):
        raise ValueError("example does not cover the catalog")
    for instance in host["instances"]:
        name = instance["master"]
        cell = cells[name]
        symbol = drawn[instance["id"]]
        if symbol["name"] != "$" + cell["resolved_symbol"]:
            raise ValueError(f"{name}: unexpected symbol {symbol['name']}")
        order = [term["name"] for term in instance["terminals"]]
        if order != cell["ports"]:
            raise ValueError(f"{name}: unexpected terminal order {order}")
        # Remapped pins are numbered by SPICE node, local block pins keep their names.
        pins = {term: p["pos"] for p in symbol["pins"] for term in p["terminals"]}
        roles = cell["symbol_terminals"]
        if cell["symbol_package"] == LOGIC_PACKAGE:
            expected = coordinates[symbol["name"]]
            if set(roles) != set(expected) or pins != {str(i): expected[k] for i, k in enumerate(roles, 1)}:
                raise ValueError(f"{name}: standard pin mapping mismatch")
        elif cell["symbol_package"] != catalog["package"] or roles != order or set(pins) != set(order):
            raise ValueError(f"{name}: local pin mapping mismatch")


def verify(pack, options):
    path = ROOT/pack
    folder = path/"stdcells"
    catalog = json.loads((folder/"catalog.json").read_bytes())
    table = catalog["cells"]
    if set(table)!=set(FUNCTIONS):
        raise ValueError("incomplete standard cell set")
    verify_symbols(folder, catalog)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)/"out"
        flags = ["--check-level","full","--fail-on","violation,unchecked"]
        prod = [] if pack.startswith("mock") else ["--production"]
        call(["laylark","build","--config","eval-config.json","--out-dir",out,"--check",*flags,*prod],folder)
        call(["laylark","assert",out/"layout.gds",out/"check-evidence.json","--out",out/"replay.json",*flags],folder)
        rep = json.loads((out/"check-report.json").read_bytes())
        if not rep["completed"] or rep != json.loads((out/"replay.json").read_bytes()):
            raise ValueError("incomplete or inconsistent replay")
        ly = db.Layout()
        ly.read(str(out/"layout.gds"))
        ev = json.loads((out/"check-evidence.json").read_bytes())
        generations = {x["final_strname"]["utf8"]:x for x in ev["generations"]}
        for name, entry in table.items():
            if entry["ports"]!=ports(name) or {a["pin_name"] for a in generations[name]["pins"]}!=set(ports(name)):
                raise ValueError(name+" terminal mismatch")
            entry = entry.get("layout_variant", entry)
            raw = db.Layout()
            raw.read(str(folder/entry["gds"]))
            if raw.dbu!=ly.dbu:
                raise ValueError("DBU mismatch")
            reference = masks(raw, raw.cell(entry["master"]))
            got = masks(ly, ly.cell(name))
            if set(got)!=set(reference) or any(not (r ^ reference[k]).is_empty() for k,r in got.items()):
                raise ValueError(name+" GDS differs from reference")
    summary = dict(cells=len(table), full=sum(t["summary"]["state_counts"]["satisfied"] for t in rep["tops"]))
    if pack.startswith("mock"):
        summary.update(json.loads(call([sys.executable,"-B","test_logic.py"],folder)))
        if options.pa_verify:
            cli = Path(options.pa_verify).resolve()
            runner = ([sys.executable,"-B",cli] if cli.suffix==".py" else [cli])
        else:
            runner = [sys.executable,"-B",path/"verification/run_klayout.py"]
        tasks = [(runner, path, key, folder/entry["gds"], bool(options.pa_verify))
                 for key, entry in table.items()]
        with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
            passed = list(pool.map(check_pv,tasks))
        summary.update(drc=len(passed),lvs=len(passed))
    print(pack,json.dumps(summary),flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packs",nargs="*")
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--pa-verify",help="Path to the pa-verify executable or Python entry point")
    args = parser.parse_args()
    for pack in args.packs or sorted(x.parent.name for x in ROOT.glob("*/stdcells") if x.is_dir()):
        verify(pack,args)
