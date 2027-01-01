"""Rebuild logic, check all pins, and run per-cell physical verification."""
import argparse
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import klayout.db as db

from logic import FUNCTIONS, ports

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


def verify(pack, options):
    path = ROOT/pack
    folder = path/"stdcells"
    table = json.loads((folder/"catalog.json").read_bytes())["cells"]
    if set(table)!=set(FUNCTIONS):
        raise ValueError("incomplete standard cell set")
    for src in ("symbols.rnl","example.sp"):
        if b"0 errors, 0 violations, 0 warnings" not in call(["rnl","check",src],folder):
            raise ValueError(src)
    level = json.loads(call(["rnl","dump","example.sp"],folder))["levels"][0]
    if {s["name"] for s in level["symbols"]} != {"$"+name for name in table}:
        raise ValueError("missing symbol")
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
