#!/usr/bin/env python3
"""Run the 34 interface models under three corner selections with external OSDI modules."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


CORNER_LIBS = {
    "bjt": ("cornerHBT.lib", {"tt": "hbt_typ", "ss": "hbt_bcs", "ff": "hbt_wcs"}),
    "capacitor": ("cornerCAP.lib", {"tt": "cap_typ", "ss": "cap_bcs", "ff": "cap_wcs"}),
    "diode": ("cornerDIO.lib", {"tt": "dio_tt", "ss": "dio_ss", "ff": "dio_ff"}),
    "io": (None, {"tt": None, "ss": None, "ff": None}),
    "mos_hv": ("cornerMOShv.lib", {"tt": "mos_tt", "ss": "mos_ss", "ff": "mos_ff"}),
    "mos_lv": ("cornerMOSlv.lib", {"tt": "mos_tt", "ss": "mos_ss", "ff": "mos_ff"}),
    "resistor": ("cornerRES.lib", {"tt": "res_typ", "ss": "res_bcs", "ff": "res_wcs"}),
    "utility": ("cornerCAP.lib", {"tt": "cap_typ", "ss": "cap_bcs", "ff": "cap_wcs"}),
}

# The two clamp cells are supplied in the LV model library in the upstream
# PDK, even though their public interface family is MOS-HV.
CORNER_OVERRIDES = {
    "nmoscl_2": "mos_lv",
    "nmoscl_4": "mos_lv",
    "sg13_hv_svaricap": "mos_hv",
    "isolbox": "diode",
    "cparasitic": "capacitor",
}

REQUIRED_OSDI = ("psp103.osdi", "psp103_nqs.osdi", "r3_cmc.osdi", "mosvar.osdi")


def model_directory(pack: Path, upstream_root: Path | None) -> Path:
    if upstream_root is not None:
        candidate = upstream_root / "libs.tech" / "ngspice" / "models"
        if candidate.is_dir():
            return candidate
    candidate = pack / "frontend" / "models" / "libs.tech" / "ngspice" / "models"
    if candidate.is_dir():
        return candidate
    return pack / "frontend" / "models"


def read_devices(pack: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with (pack / "devices.csv").open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row.get("family") != "stdcell":
                rows.append(row)
    return rows


def node_value(name: str) -> str:
    key = name.lower()
    if key in {"d", "c", "1", "p", "pad", "vdd", "plus", "g1"}:
        return "1.2"
    if key in {"g", "b", "2", "nwell", "g2", "w"}:
        return "0.6"
    return "0"


def parse_terminals(value: str) -> list[str]:
    return [item for item in re.split(r"[\s,]+", value.strip()) if item]


def diagnostics(output: str) -> list[str]:
    bad_tokens = (
        "fatal",
        "error:",
        "unknown model",
        "undefined",
        "can't find",
        "cannot find",
        "failed",
        "unable to",
    )
    return [
        line.strip()
        for line in output.splitlines()
        if any(token in line.lower() for token in bad_tokens)
    ]


def clean_result(result: object) -> object:
    """Remove absolute and run-specific fields before writing a matrix."""
    if isinstance(result, dict):
        clean: dict[str, object] = {}
        for key, value in result.items():
            if key in {"deck", "report_file", "extracted_file"}:
                continue
            clean[key] = clean_result(value)
        return clean
    if isinstance(result, list):
        return [clean_result(item) for item in result]
    return result


def run_case(
    exe: Path, run: Path, row: dict[str, str], corner: str
) -> dict[str, object]:
    cell = row["cell"]
    family = CORNER_OVERRIDES.get(cell, row.get("family", ""))
    corner_file, sections = CORNER_LIBS.get(family, (None, {}))
    model = row["model"]
    terminals = parse_terminals(row.get("terminal_order", ""))
    nodes = " ".join(f"n{i}" for i in range(len(terminals)))
    sources = "\n".join(
        f"V{i} n{i} 0 {node_value(pin)}" for i, pin in enumerate(terminals)
    )
    loads = "\n".join(f"Rload{i} n{i} 0 1G" for i in range(len(terminals)))
    if corner_file:
        corner_line = f".lib {corner_file} {sections[corner]}"
    elif family == "io":
        corner_line = ".include sg13g2_bondpad.lib"
    else:
        corner_line = ""
    # Rparasitic's upstream subcircuit has a required top-level parameter.
    params = ".param res_rpara=1" if cell == "Rparasitic" else ""
    instance_params = ""
    if family == "mos_lv":
        instance_params = " w=0.64u l=0.13u"
    elif family == "mos_hv":
        instance_params = " w=1u l=0.45u"
    elif cell == "sg13_hv_svaricap":
        instance_params = " w=4u l=0.6u"
    elif cell in {"rhigh", "rppd", "rsil"}:
        instance_params = " w=0.5u l=1u"
    elif cell == "cparasitic":
        instance_params = " c=1f"
    netlist = run / f"{cell}_{corner}.cir"
    osdi_lines = "\n".join(
        f"pre_osdi {item.name}" for item in sorted(run.glob("*.osdi"))
    )
    netlist.write_text(
        f"""* PlainAnalog IHP SG13G2 analog interface smoke
.title {cell} {corner}
{corner_line}
{params}
{sources}
{loads}
XU {nodes} {model}{instance_params}
.op
.control
{osdi_lines}
run
quit
.endc
.end
""",
        encoding="ascii",
    )
    proc = subprocess.run(
        [str(exe), "-b", str(netlist)], cwd=run, text=True, capture_output=True
    )
    output = proc.stdout + proc.stderr
    bad = diagnostics(output)
    return {
        "cell": cell,
        "model": model,
        "family": family,
        "corner": corner,
        "terminals": terminals,
        "exit_code": proc.returncode,
        "ok": proc.returncode == 0 and not bad,
        "diagnostics": bad,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument(
        "--ngspice", type=Path, default=Path(os.environ.get("NGSPICE_EXE", "ngspice"))
    )
    ap.add_argument(
        "--osdi-dir",
        type=Path,
        default=Path(os.environ["NGSPICE_OSDI_DIR"])
        if os.environ.get("NGSPICE_OSDI_DIR")
        else None,
    )
    ap.add_argument(
        "--upstream-root",
        type=Path,
        default=Path(os.environ["IHP_SG13G2_ROOT"])
        if os.environ.get("IHP_SG13G2_ROOT")
        else None,
    )
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    pack = args.pack.resolve()
    upstream = args.upstream_root.resolve() if args.upstream_root else None
    exe = (
        args.ngspice.resolve()
        if args.ngspice.is_file()
        else Path(shutil.which(str(args.ngspice)) or "")
    )
    osdi = args.osdi_dir.resolve() if args.osdi_dir else None
    if not exe.is_file():
        raise SystemExit(f"ngspice executable not found: {args.ngspice}")
    if osdi is None or not osdi.is_dir():
        raise SystemExit(
            "NGSPICE_OSDI_DIR must point to a complete PlainAnalog ngspice OSDI directory"
        )
    missing_osdi = [name for name in REQUIRED_OSDI if not (osdi / name).is_file()]
    if missing_osdi:
        raise SystemExit(
            "NGSPICE_OSDI_DIR is missing required IHP runtime plug-ins: "
            + ", ".join(missing_osdi)
        )
    model_src = model_directory(pack, upstream)
    required = [
        "cornerMOSlv.lib",
        "cornerMOShv.lib",
        "cornerHBT.lib",
        "cornerRES.lib",
        "cornerCAP.lib",
        "cornerDIO.lib",
    ]
    missing = [name for name in required if not (model_src / name).is_file()]
    if missing:
        raise SystemExit(f"missing model libraries: {', '.join(missing)}")
    rows = read_devices(pack)
    cases: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="ihp_sg13g2_analog_") as td:
        run = Path(td)
        for source in model_src.glob("*"):
            if source.is_file() and source.suffix.lower() in {".lib", ".sp", ".cir"}:
                shutil.copy2(source, run / source.name)
        for source in (osdi / name for name in REQUIRED_OSDI):
            shutil.copy2(source, run / source.name)
        (run / "spinit").write_text(
            "* PlainAnalog IHP SG13G2 analog matrix\n", encoding="ascii"
        )
        for row in rows:
            for corner in ("tt", "ss", "ff"):
                cases.append(run_case(exe, run, row, corner))
    passed = sum(1 for item in cases if item["ok"])
    result = {
        "schema": "ihp-sg13g2-analog-devices-ngspice/1",
        "pdk": "ihp_sg13g2",
        "devices": len(rows),
        "corners": ["tt", "ss", "ff"],
        "cases": cases,
        "summary": {
            "total": len(cases),
            "passed": passed,
            "failed": len(cases) - passed,
        },
        "ok": passed == len(cases) == 102,
    }
    result = clean_result(result)
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(text.encode("utf-8"))
    print(text, end="")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
