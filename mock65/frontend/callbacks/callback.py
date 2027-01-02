"""Grid-aware teaching PDK callbacks. Lengths in micrometres."""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "process.json").read_bytes())
D = DATA["d"]
GRID = Decimal(str(DATA["grid"]))
CELLS = {}
for cell in json.loads((ROOT / "frontend/symbols/catalog.json").read_bytes())["cells"]:
    key = cell["cell"]
    defaults = {"w": 1, "l": D["default_l"], "nf": 1}
    if key == "mom":
        defaults = {"l": 4, "m": 4, "botLayer": 2, "topLayer": 2}
    elif key == "rpoly":
        defaults = {"w": 1, "l": 4}
    CELLS[key] = dict(model=key, terminals=cell["terminals"], defaults=defaults)


def snap(value):
    return (value / GRID).to_integral_value(rounding=ROUND_HALF_UP) * GRID


def finger_advice(width, length, nf, finger, warnings):
    """Preserve requested snapped width. Never change the chosen finger count."""
    units = int(Decimal(str(width)) / GRID)
    wf = int(Decimal(str(finger)) / GRID)
    gate = int(Decimal(str(length)) / GRID)
    minimum = int(Decimal(str(D["min_wf"])) / GRID)
    wide = wf > 20 * gate
    suggested = nf
    if wide or units != nf * wf:
        suggested = next((n for n in range(1, 257)
                          if units % n == 0 and minimum <= units // n <= 20 * gate), None)
        reason = "W_f/L exceeds 20" if wide else "width changes at this nf"
        if suggested is None:
            warnings.append(f"{reason}. No exact grid split meets W_f/L <= 20 and minimum width at nf <= 256.")
        else:
            warnings.append(f"{reason}. Consider nf={suggested} at w={width} um to preserve total width.")
    return dict(w_finger_over_l=wf / gate, recommended_nf=suggested)


def solve_cell(cell, pairs=()):
    spec = CELLS[cell]
    raw = dict(spec["defaults"])
    for field, value in (pairs.items() if isinstance(pairs, dict) else pairs):
        if field not in raw:
            raise ValueError(f"unknown field {field}")
        raw[field] = value
    values, derived, warnings = {}, {}, []
    for k, v in raw.items():
        x = Decimal(str(v))
        if not x.is_finite() or x <= 0 or x > 10000:
            raise ValueError(f"{k} is outside (0, 10000]")
        if k in ("w", "l"):
            values[k] = float(snap(x))
            if snap(x) != x:
                warnings.append(f"{k} snapped to grid")
        else:
            if int(x) != x or x > (4 if k.endswith("Layer") else 256):
                raise ValueError(f"invalid count or layer {k}")
            values[k] = int(x)
    length = values["l"]
    if cell == "rpoly":
        if length < D["res_w"] or values["w"] < D["min_res_w"]:
            raise ValueError("resistor below minimum")
        spice = dict(values)
        derived["r_nom_ohm"] = 100 * length / values["w"]
        derived["r_ohm_by_corner"] = {k: r * length / values["w"] for k, r in
                                       (("tt", 100), ("ss", 110), ("ff", 90), ("sf", 100), ("fs", 100))}
    elif cell == "mom":
        layers = values["topLayer"] - values["botLayer"] + 1
        if layers < 1 or values["m"] < 2 or length <= D["mom_fw"]:
            raise ValueError("invalid comb or metal range")
        spice = dict(w=layers * (values["m"] - 1), l=round(length - D["mom_fw"], 6))
        derived["c_nom_ff"] = 0.2 * spice["w"] * spice["l"]
        derived["spectre_params"] = dict(l_um=length, nfinger=values["m"], nlayer=layers)
    else:
        nf = values["nf"]
        finger = float(snap(Decimal(str(values["w"])) / nf))
        if finger < D["min_wf"] or length < D["po_w"]:
            raise ValueError("MOS finger width or gate length below minimum")
        total = round(finger * nf, 6)
        if total != values["w"]:
            warnings.append("total width adjusted to equal grid-aligned fingers")
        derived.update(finger_advice(values["w"], length, nf, finger, warnings))
        values["w"] = total
        spice = dict(w=finger, l=length, m=nf)
        derived.update(w_finger_um=finger, w_total_um=total)
    result = dict(cell=cell, model=cell, terminals=spec["terminals"], values=values,
                  spice_um=spice, derived=derived, warnings=warnings)
    if "nf" in values:
        result["spice_nf_um"] = dict(values)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("list", "info", "solve"))
    parser.add_argument("--cell")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path)
    source.add_argument("--set", action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    reply = dict(schema_version="1.0", engine="python-stdlib", provider=DATA["id"], operation=args.operation)
    try:
        if args.operation == "list":
            result = {"cells": sorted(CELLS)}
        elif args.operation == "info":
            result = CELLS[args.cell]
        else:
            changes = (json.loads(args.input.read_bytes()) if args.input
                       else [s.split("=", 1) for s in args.set])
            result = solve_cell(args.cell, changes)
        reply.update(status="ok", result=result)
    except (KeyError, ValueError, TypeError, InvalidOperation, OSError) as exc:
        reply.update(status="error", error=str(exc))
    text = json.dumps(reply, indent=2)
    if args.output:
        args.output.write_bytes((text + "\n").encode())
    else:
        print(text)
    return int(reply["status"] != "ok")


if __name__ == "__main__":
    raise SystemExit(main())
