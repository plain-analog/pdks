"""Independent switch-level truth vectors measured on the generated transistor netlists."""

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# D is established ahead of each rising edge. Step 6 resets Q at a steady high clock.
D = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0]
CLK = [0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1]
RST = [0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1]
FLOP = [None, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0]
RESET = [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0]
LATCH = [None, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0]


def simulate(folder, vdd, includes, osdi, corner):
    table = json.loads((folder / "catalog.json").read_bytes())["cells"]
    tests = {}
    signals = dict(D=D, CLK=CLK, GATE=CLK, RESET_B=RST)
    for bit, name in enumerate(("A", "B", "C")):
        signals[name] = [(i >> bit) & 1 for i in range(len(D))]
    signals["S"] = signals["C"]
    lines = [
        "* Transistor-level logic smoke test",
        *includes,
        '.include "cells.sp"',
        f"VDD vdd 0 {vdd}",
        ".options method=gear",
    ]
    for key, values in signals.items():
        points = [f"0 {values[0] * vdd}"]
        for i in range(1, len(values)):
            if values[i] != values[i - 1]:
                points.append(
                    f"{i * 5}n {values[i - 1] * vdd} {i * 5 + 0.1}n {values[i] * vdd}"
                )
        lines.append(f"V{key} {key} 0 pwl(" + " ".join(points) + ")")
    for name, entry in table.items():
        inputs = entry["inputs"]
        out = "o" + name
        nodes = inputs + ([out] if entry["outputs"] else []) + ["vdd", "0"]
        lines.append("X" + name + " " + " ".join(nodes) + " " + name)
        if not entry["outputs"]:
            continue
        lines.append(f"C{name} {out} 0 2f")
        expected = {"DFF": FLOP, "DFFR": RESET, "DLATCH": LATCH}.get(name)
        if expected is None:
            expected = []
            for i in range(2 ** len(inputs)):
                a, b, c = [(i >> bit) & 1 for bit in range(3)]
                value = {
                    "INV": 1 - a,
                    "BUF": a,
                    "NAND2": 1 - a * b,
                    "NAND3": 1 - a * b * c,
                    "NOR2": 1 - (a | b),
                    "NOR3": 1 - (a | b | c),
                    "AND2": a * b,
                    "OR2": a | b,
                    "XOR2": a ^ b,
                    "XNOR2": 1 - (a ^ b),
                    "MUX2": b if c else a,
                    "TIEHI": 1,
                    "TIELO": 0,
                }[name.split("_")[0]]
                expected.append(value)
        for i, value in enumerate(expected):
            if value is None:
                continue
            key = f"q{len(tests)}"
            lines.append(f".measure tran {key} find v({out}) at={i * 5 + 4}n")
            tests[key] = name, i, value
    lines += [
        ".tran 40p 80n",
        ".control",
        "pre_osdi psp103.osdi",
        "pre_osdi psp103_nqs.osdi",
        "run",
        "quit",
        ".endc",
        ".end",
    ]
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        models = HERE.parent / "frontend/models/libs.tech/ngspice/models"
        for lib in models.glob("*.lib"):
            shutil.copyfile(lib, d / lib.name)
        for name in ("psp103.osdi", "psp103_nqs.osdi"):
            shutil.copyfile(osdi / name, d / name)
        (d / "spinit").write_text("* controlled initialization\n", encoding="ascii")
        shutil.copyfile(folder / "cells.sp", d / "cells.sp")
        (d / "bench.cir").write_bytes(("\n".join(lines) + "\n").encode())
        r = subprocess.run(
            [os.getenv("NGSPICE_CLI", "ngspice"), "-b", "bench.cir"],
            cwd=d,
            capture_output=True,
            timeout=120,
        )
        log = (r.stdout + r.stderr).decode("utf8", "replace")
        vals = {
            k: float(v) / vdd
            for k, v in re.findall(r"(?im)^(q[0-9]+)\s*=\s*([-+.e0-9]+)", log)
        }
    wrong = [
        (name, i, v, vals.get(k))
        for k, (name, i, v) in tests.items()
        if k not in vals or not abs(vals[k] - v) <= 0.2
    ]
    if r.returncode or wrong:
        raise RuntimeError(str(wrong[:10]) + "\n" + log[-700:])
    return dict(
        functional=sum(bool(row["outputs"]) for row in table.values()),
        supply_only=["TAP", "FILL"],
        measured=len(vals),
        corner=corner,
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--osdi-dir", type=Path, default=os.getenv("NGSPICE_OSDI_DIR"))
    args = ap.parse_args()
    if not args.osdi_dir:
        ap.error("specify --osdi-dir or NGSPICE_OSDI_DIR")
    for corner in ("tt", "ss", "ff"):
        print(
            json.dumps(
                simulate(
                    HERE,
                    1.2,
                    [".lib cornerMOSlv.lib mos_" + corner],
                    args.osdi_dir,
                    corner,
                )
            )
        )
