"""Run the pack as installed. A failed comparison is never counted as a pass."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import klayout.db as db

PACK = Path(__file__).resolve().parents[1]
LOGIC = PACK / "stdcells"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def verify(work, op, gds, top, extra=(), negative=False):
    cli = shutil.which("pa-verify")
    require(cli, "Install pa-verify on PATH")
    cmd = [cli, op, "--pdk", PACK, "--gds", gds, "--top", top, "--json", *extra]
    proc = subprocess.run(list(map(str, cmd)), cwd=work, capture_output=True)
    if not proc.stdout:
        raise RuntimeError(proc.stderr.decode(errors="replace")[-1000:])
    result = json.loads(proc.stdout)
    if negative:
        require(
            proc.returncode
            and not result["ok"]
            and result.get("mismatches", 0) > 0
            and result.get("strmrun_returncode") == 0,
            "Open was not diagnosed by LVS",
        )
        return result
    require(
        proc.returncode == 0 and result["ok"],
        f"{op} {top} {result.get('error', result.get('violations'))}",
    )
    if op == "drc":
        require(result["rules_checked"] == 560 and result["total_violations"] == 0, top)
    if op == "lvs":
        require(result["matched"] and not result["mismatches"], top)
    return result


def check_extraction(path, top, nf):
    text = path.read_text()
    ports = re.search(r"(?im)^\.subckt\s+(\S+)(.*)$", text)
    require(
        ports and ports[1] == top and ports[2].split() == ["A", "VDD", "VSS", "Y"],
        "Extracted port order",
    )
    devices = [line.split() for line in text.splitlines() if line.startswith("M")]
    require(len(devices) == 2, "Expected two merged transistors")
    for polarity, supply in [("n", "VSS"), ("p", "VDD")]:
        (row,) = [r for r in devices if r[5] == f"sg13_lv_{polarity}mos"]
        d, g, s, b = row[1:5]
        require(
            {s, d} == {supply, "Y"} and g == "A" and b == supply,
            f"Incorrect {polarity} connections",
        )
        params = dict(x.split("=") for x in row[6:] if "=" in x)
        require(
            params["L"] == "0.13u" and params["W"] == f"{0.6 * nf:g}u", "Extracted size"
        )


def inverter(work, nf):
    name = f"inv{nf}"
    top = f"sg13_inv_x{nf}"
    dest = work / name
    subprocess.run(
        [
            "laylark",
            "build",
            "--config",
            PACK / f"backend/laylark/{name}.json",
            "--check",
            "--check-level",
            "full",
            "--fail-on",
            "violation,unchecked",
            "--production",
            "--out-dir",
            dest,
        ],
        stdout=subprocess.DEVNULL,
        check=True,
    )
    gds = dest / "layout.gds"
    require(
        gds.read_bytes() == (PACK / f"backend/samples/{name}.gds").read_bytes(),
        "Stale inverter GDS",
    )
    cdl = PACK / f"verification/samples/{name}.cdl"
    verify(work, "drc", gds, top)
    extracted = dest / "out.cir"
    args = ["--schematic", cdl, "--subckt", top]
    verify(work, "lvs", gds, top, [*args, "--extracted", extracted])
    check_extraction(extracted, top, nf)
    rc = verify(
        work,
        "pex",
        gds,
        top,
        ["--mode", "rc", "--coupling", "--out", dest / "rc.sp", "--schematic", cdl],
    )
    require(
        rc["capacitors_count"]
        and rc["resistors_count"]
        and not rc["omitted_unmatched_nets"],
        "Missing annotated RC",
    )
    for key in ["per_net_res_ohm", "per_net_cap_fF"]:
        require(set(rc[key]) == {"A", "Y", "VDD"} and min(rc[key].values()) > 0, key)
    # Remove only a slice of the gate bus above A. Keep both MOS devices.
    ly = db.Layout()
    ly.read(str(gds))
    cell = ly.top_cell()
    m1 = ly.layer(8, 0)
    (gate,) = [
        s.text.trans.disp.x
        for s in cell.shapes(ly.layer(8, 25)).each()
        if s.is_text() and s.text.string == "A"
    ]
    cut = db.Region(db.Box(gate - 140, 1990, gate + 140, 2210))
    opened = db.Region(cell.shapes(m1)) - cut
    cell.shapes(m1).clear()
    cell.shapes(m1).insert(opened)
    bad = dest / "open.gds"
    ly.write(str(bad))
    verify(work, "lvs", bad, top, args, negative=True)


def check_tap():
    ly = db.Layout()
    ly.read(str(LOGIC / "gds/TAP.gds"))
    cell = ly.top_cell()

    def region(layer):
        return db.Region(cell.shapes(ly.layer(layer, 0))).merged()

    contact = region(6) & region(1) & region(8)
    labels = {
        s.text.string: s.text.trans.disp
        for s in cell.shapes(ly.layer(8, 25)).each()
        if s.is_text()
    }
    ties = {
        "VDD": (contact & region(31)) - region(14),
        "VSS": (contact & region(14)) - region(31),
    }
    for supply, tie in ties.items():
        pt = labels[supply]
        rail = region(8).interacting(
            db.Region(db.Box(pt.x - 1, pt.y - 1, pt.x + 1, pt.y + 1))
        )
        require((tie & rail).area() > 0, "Missing contacted body tie on " + supply)


def logic(work):
    check_tap()
    catalog = json.loads((LOGIC / "catalog.json").read_bytes())["cells"]
    require(len(catalog) == 21, "Unexpected library size")
    for key, cell in catalog.items():
        view = cell.get("layout_variant", cell)
        top = view["master"]
        gds = LOGIC / view["gds"]
        cdl = LOGIC / view["cdl"]
        verify(work, "drc", gds, top)
        if key not in ("TAP", "FILL"):
            verify(work, "lvs", gds, top, ["--schematic", cdl, "--subckt", top])
        args = ["--mode", "rc", "--coupling", "--out", work / (key + ".sp")]
        if key == "INV_X1":
            args += ["--schematic", cdl]
        rc = verify(work, "pex", gds, top, args)
        require("VDD" in rc["per_net_cap_fF"], "No power label on " + key)
        if key == "INV_X1":
            require(
                rc["capacitors_count"]
                and rc["resistors_count"]
                and not rc["omitted_unmatched_nets"],
                "Missing inverter RC",
            )
    print("Logic: 21 DRC, 19 LVS, 2 supply-only LVS skips, 21 PEX, both TAP ties")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--logic", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for count in (1, 2, 4):
            inverter(work, count)
            print(
                f"INV {count} finger(s) passed DRC, named LVS, deliberate open and annotated RC",
                flush=True,
            )
        if args.logic:
            logic(work)
