"""Interface validation in micrometres. See README for contacted layout limits."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
with (ROOT / "devices.csv").open(newline="", encoding="utf-8") as fh:
    CELLS = {row["cell"]: row for row in csv.DictReader(fh)}

# Technology limits from the pinned sg13g2_tech.json. Use contacted
# defaults so a plain solve can be passed to the corresponding generator.
MOS = {
    "sg13_lv_nmos": (0.15, 0.13),
    "sg13_lv_pmos": (0.15, 0.13),
    "sg13_hv_nmos": (0.30, 0.45),
    "sg13_hv_pmos": (0.30, 0.40),
}
DEFAULTS = {
    "mos_lv": {"w": 0.6, "l": 0.13, "nf": 1},
    "mos_hv": {"w": 1.0, "l": 0.5, "nf": 1},
    "resistor": {"r": 1000.0, "l": 1.0, "w": 1.0},
    "capacitor": {"c": 1e-12, "area": 1.0},
    "diode": {"area": 1.0, "perimeter": 4.0},
    "bjt": {"area": 1.0, "m": 1},
    "io": {"area": 1.0, "m": 1},
}


def info(cell):
    if cell not in CELLS:
        raise ValueError("unknown device: " + cell)
    row = CELLS[cell]
    family = row["family"]
    values = dict(DEFAULTS.get(family, {}))
    if family.startswith("mos_") and cell not in MOS:
        values = {}  # Fixed two-terminal clamp interfaces.
    result = dict(
        cell=cell,
        family=family,
        model=row["model"],
        terminals=row["terminal_order"].split(),
        defaults=values,
    )
    if cell in MOS:
        hv = family == "mos_hv"
        result["limits"] = dict(
            min_finger_um=MOS[cell][0],
            min_l_um=MOS[cell][1],
            max_total_um=10,
            max_l_um=10,
            max_nf=100,
        )
        result["layout"] = dict(
            min_finger_um=0.30,
            grid_um=0.005,
            min_total_um=0.86 if hv else 0.30,
            min_l_um=0.50 if hv else 0.13,
        )
    return result


def solve(cell, changes=()):
    result = info(cell)
    values = result.pop("defaults")
    warnings = []
    for key, raw in changes:
        if key not in values:
            raise ValueError("unsupported parameter for " + cell + ": " + key)
        x = Decimal(str(raw))
        if not x.is_finite() or x <= 0 or not 0 < float(x) < float("inf"):
            raise ValueError(key + " must be finite and positive")
        if key in ("nf", "m"):
            if x != x.to_integral_value():
                raise ValueError(key + " must be an integer")
            values[key] = int(x)
        else:
            values[key] = float(x)
    if cell in MOS:
        limits, layout = result["limits"], result["layout"]
        w, l, nf = values["w"], values["l"], values["nf"]
        if (
            nf > limits["max_nf"]
            or w > limits["max_total_um"]
            or not limits["min_l_um"] <= l <= limits["max_l_um"]
        ):
            raise ValueError(
                "MOS length, total width or finger count outside device limits"
            )
        finger = Decimal(str(w)) / nf
        if finger < Decimal(str(limits["min_finger_um"])):
            raise ValueError("MOS finger below device minimum")
        grid = Decimal(str(layout["grid_um"]))
        supported = (
            w >= layout["min_total_um"]
            and l >= layout["min_l_um"]
            and finger >= Decimal("0.30")
            and not finger % grid
            and not Decimal(str(l)) % grid
        )
        if not supported:
            warnings.append("Model-only dimensions outside contacted layout support")
        result["derived"] = dict(
            w_finger_um=float(finger), w_total_um=w, layout_supported=supported, ng=nf
        )
    if result["family"] == "resistor" and min(values["w"], values["l"]) < 0.5:
        raise ValueError("resistor geometry below interface minimum")
    if values.get("area", 1) < 0.01:
        raise ValueError("area below interface minimum")
    return dict(**result, changes=list(changes), values=values, warnings=warnings)


def verify():
    for cell in CELLS:
        solve(cell)
    invalid = [
        ("sg13_lv_nmos", "nf", "1.5"),
        ("sg13_lv_pmos", "l", "0.10"),
        ("sg13_hv_nmos", "l", "0.40"),
        ("npn13G2", "m", "-1"),
        ("cap_cmim", "c", "-1"),
        ("sg13_lv_nmos", "w", "nan"),
    ]
    for cell, key, raw in invalid:
        try:
            solve(cell, [(key, raw)])
        except ValueError:
            continue
        raise RuntimeError(f"unexpected acceptance of {cell} {key}={raw}")
    for cell in MOS:
        if not solve(cell)["derived"]["layout_supported"]:
            raise RuntimeError("unsupported layout default: " + cell)
    if solve("sg13_lv_nmos", [("w", "0.4"), ("nf", "2")])["derived"][
        "layout_supported"
    ]:
        raise RuntimeError("contacted finger too narrow")
    return dict(defaults=len(CELLS), rejected_cases=len(invalid))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="operation", required=True)
    sub.add_parser("info").add_argument("--cell", required=True)
    solve_parser = sub.add_parser("solve")
    solve_parser.add_argument("--cell", required=True)
    for name in ("w", "l", "nf"):
        solve_parser.add_argument("--" + name)
    solve_parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    sub.add_parser("verify")
    args = parser.parse_args()
    reply = dict(schema_version="1.0", provider=ROOT.name, operation=args.operation)
    try:
        if args.operation == "verify":
            result = verify()
        elif args.operation == "info":
            result = info(args.cell)
        else:
            changes = [
                (k, getattr(args, k))
                for k in ("w", "l", "nf")
                if getattr(args, k) is not None
            ]
            for item in args.set:
                if "=" not in item:
                    raise ValueError("expected KEY=VALUE")
                changes.append(item.split("=", 1))
            result = solve(args.cell, changes)
        reply.update(status="ok", result=result)
    except (ValueError, InvalidOperation, RuntimeError) as error:
        reply.update(status="error", error=str(error))
    print(json.dumps(reply, indent=2))
    return int(reply["status"] != "ok")


if __name__ == "__main__":
    raise SystemExit(main())
