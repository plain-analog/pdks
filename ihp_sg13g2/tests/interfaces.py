"""Check actual X-instance symbol selection and installed simulation resources."""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PACK = Path(__file__).resolve().parents[1]
META = json.loads((PACK / "pdk.json").read_bytes())


def symbols():
    spec = META["symbols"]
    library = PACK / "frontend/symbols"
    catalog = json.loads((library / "catalog.json").read_bytes())
    assert (spec["package"], spec["version"]) == (
        catalog["package"],
        catalog["version"],
    )
    with (PACK / "devices.csv").open(encoding="utf-8", newline="") as fh:
        rows = {row["cell"]: row for row in csv.DictReader(fh)}
    assert len(rows) == len(catalog["cells"]) == spec["count"]
    assert sum(len(item["pins"]) for item in catalog["cells"]) == spec["pins"]
    lines = [
        "* All device selectors",
        '* @RNL(type="header") { @VERSION("0.4"); '
        f'@USE-PACKAGE(name="{spec["package"]}", version="{spec["version"]}", path="symbols.rnl"); }}',
    ]
    for i, item in enumerate(catalog["cells"]):
        row = rows[item["name"]]
        assert row["rnl_symbol"] == item["symbol"]
        assert row["terminal_order"].split() == item["pins"]
        nodes = " ".join(f"n{i}_{j}" for j in range(len(item["pins"])))
        lines.append(f"X{i} {nodes} {row['model']}")
    lines += [
        "* @RNL {",
        *[
            f"* #X{i} @PLACE({40 * (i % 10)}, {-40 * (i // 10)});"
            for i in range(len(rows))
        ],
        "* }",
        ".end",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        shutil.copyfile(library / "symbols.rnl", d / "symbols.rnl")
        (d / "probe.sp").write_bytes(("\n".join(lines) + "\n").encode())
        cli = os.getenv("RNL_CLI") or "rnl"
        bundled = PACK.parent / "rnl-compat" / "0.4"
        std = os.getenv("RNL_STD_PATH") or (bundled if bundled.is_dir() else None)
        path = ["--path", str(Path(std).resolve())] if std else []

        def rnl(*args):
            return subprocess.check_output([cli, *args, *path], cwd=d)

        result = json.loads(rnl("dump", "probe.sp"))
        assert not result["failed"]
        level = result["levels"][0]
        instances = {
            obj["id"]: level["symbols"][obj["symbol"]]
            for obj in level["items"] if obj["kind"] == "instance"
        }
        standard = {
            (s["package"], s["symbol"]): {p["terminal"]: p["at"] for p in s["pins"]}
            for s in json.loads(rnl("catalog"))["symbols"]
        }
        assert len(instances) == len(rows)
        for i, item in enumerate(catalog["cells"]):
            symbol = instances[f"#X{i}"]
            assert symbol["name"] == "$" + item["resolved_symbol"], item["name"]
            roles = item["symbol_terminals"]
            assert len(roles) == len(item["pins"]) == len(symbol["pins"]), item["name"]
            pins = {t: p["pos"] for p in symbol["pins"] for t in p["terminals"]}
            if item["symbol_package"] == spec["package"]:
                assert roles == item["pins"] and set(pins) == set(roles), item["name"]
            else:
                # SET-SYMBOL remaps each standard pin to a 1-based node index in dump.
                coords = standard[item["symbol_package"], symbol["name"]]
                assert pins == {str(j): coords[r] for j, r in enumerate(roles, 1)}, item["name"]
        checked = rnl("check", "probe.sp")
        assert b"0 errors, 0 violations, 0 warnings" in checked, checked[-800:]
    print(f"{len(rows)} automatic RNL selectors and {spec['pins']} terminals passed")


def simulation():
    assert META["pack_kind"] == "complete"
    cfg = META["capabilities"]["simulation"]
    models = PACK / "frontend/models"
    (overlay,) = json.loads((PACK / "upstream.json").read_bytes())["overlays"]
    assert all((models / name).is_file() for name in overlay["include_files"])
    catalog = json.loads((PACK / "frontend/symbols/catalog.json").read_bytes())
    for item in catalog["cells"]:
        model = (
            models / "libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"
            if item["family"] == "stdcell"
            else models / "libs.tech/ngspice/models" / item["source"]
        )
        header = re.search(
            r"(?im)^\.subckt[ \t]+" + re.escape(item["name"]) + r"\b(.*)",
            model.read_bytes().decode("latin1"),
        )
        assert header and header[1].split() == item["pins"], item["name"]
    print("118 SPICE subcircuit terminal orders checked")
    exe = shutil.which("ngspice")
    options = (
        [Path(os.environ["NGSPICE_OSDI_DIR"])] if os.getenv("NGSPICE_OSDI_DIR") else []
    )
    if exe:
        options += [Path(exe).resolve().parents[1] / "lib/ngspice"]
    osdi = next(
        (
            p
            for p in options
            if all((p / name).is_file() for name in cfg["requires_osdi"])
        ),
        None,
    )
    if not exe or not osdi:
        print(
            "::notice::UNSUPPORTED on this host. Simulation requires ngspice and "
            + ", ".join(cfg["requires_osdi"])
            + ". Model files checked. No simulations counted."
        )
        return
    env = dict(os.environ, NGSPICE_OSDI_DIR=str(osdi))

    def run(script, *args):
        return subprocess.check_output(
            [sys.executable, "-B", script, *args], cwd=PACK, env=env
        )

    analog = json.loads(run("tests/analog_devices_smoke.py"))
    assert analog["ok"] and analog["summary"]["passed"] == 102
    for corner in ("tt", "ss", "ff"):
        assert json.loads(run("tests/ngspice_smoke.py", "--corner", corner))["ok"]
    print("102 analog interface and 3 LV transient cases passed")
    print(run("stdcells/test_logic.py").decode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline-models", action="store_true")
    args = parser.parse_args()
    symbols()
    if args.offline_models:
        simulation()
