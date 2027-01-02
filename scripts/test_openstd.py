"""Exercise the pinned BWP12T views, physical body ties and portable aliases."""
import argparse
import json
from pathlib import Path
import re
import runpy
import shutil
import tempfile

import klayout.db as db

from openpdk_inputs import LOCK, install_std, models
from verify_logic import ROOT, call, masks


def read(path):
    return json.loads(path.read_bytes())


def check_row(pack, runner):
    """Four native inverters with actual M2 routing, sharing one TAPCELL."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root/"app").mkdir()
        shutil.copyfile(ROOT/"scripts/openpdk/row.lyk", root/"app/row.lyk")
        cfg = dict(schema="laylark.eval_config", schema_version="0.2",
                   entry_root="app", entry_file="row.lyk", entry_name="main", roots={
                       "app": dict(path="app", mounts={"pdk": "pdk", "logic": "logic"}),
                       "logic": dict(path=(pack/"stdcells").as_posix(), mounts={"pdk": "pdk"}),
                       "pdk": dict(path=(pack/"backend/laylark/tech").as_posix(), maturity="placeholder")})
        (root/"config.json").write_text(json.dumps(cfg), encoding="utf8")
        call(["laylark", "build", "--config", "config.json", "--out-dir", "out", "--check",
              "--check-level", "full", "--fail-on", "violation,unchecked"], root)
        source = (pack/"stdcells/native/cells.sp").read_text(encoding="ascii")
        body = re.search(r"(?ms)^\.SUBCKT INVD1 I ZN VDD VSS\n(.*?)^\.ENDS INVD1$", source)[1]
        lines = [".subckt CHAIN I Z VDD VSS"]
        nets = ["I", "N1", "N2", "N3", "Z"]
        for i in range(4):
            names = {"I": nets[i], "ZN": nets[i+1]}
            for mos in body.strip().splitlines():
                device, *fields = mos.split()
                lines.append(" ".join([device+"_"+str(i)] + [names.get(k, k) for k in fields]))
        spice = root/"chain.spi"
        spice.write_text("\n".join(lines+[".ends CHAIN", ""]), encoding="ascii")
        gds = root/"out/layout.gds"
        assert runner["drc"](gds, "CHAIN")["ok"]
        assert runner["lvs"](gds, "CHAIN", spice, "CHAIN")["ok"]


def verify(pack):
    node = pack.name
    native = install_std(pack)
    spec = read(pack/"process.json")
    assert models(pack, spec).encode() == (pack/"frontend/models/models.lib").read_bytes()
    library = read(native/"catalog.json")
    cells = library["cells"]
    assert len(cells) == 82
    for name in ("symbols.rnl", "example.sp"):
        assert b"0 errors, 0 violations, 0 warnings" in call(["rnl", "check", name], native)
    level = json.loads(call(["rnl", "dump", "example.sp"], native))["levels"][0]
    assert {s["name"] for s in level["symbols"]} == {"$"+n for n in cells}
    runner = runpy.run_path(str(pack/"verification/run_klayout.py"))
    check_row(pack, runner)
    reference = db.Layout()
    reference.read(str(native/"cells.gds"))
    tap_pitch = round(cells["TAPCELL"]["width_um"] / reference.dbu)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)/"out"
        cfg = ["--config", "eval-config.json"]
        flags = ["--check-level", "full", "--fail-on", "violation,unchecked"]
        call(["laylark", "check", *cfg, "--deep"], native)
        call(["laylark", "build", *cfg, "--out-dir", out, "--check", *flags], native)
        call(["laylark", "assert", out/"layout.gds", out/"check-evidence.json",
              "--out", out/"replay.json", *flags], native)
        report = read(out/"check-report.json")
        assert report["completed"] and report == read(out/"replay.json")
        pins = {g["final_strname"]["utf8"]: g["pins"]
                for g in read(out/"check-evidence.json")["generations"]}
        ly = db.Layout()
        ly.read(str(out/"layout.gds"))
        assert ly.dbu == reference.dbu and len(ly.top_cells()) == len(cells)
        target = Path(tmp)/"row.gds"
        for name, item in cells.items():
            top = "BWP_"+name
            assert {p["pin_name"] for p in pins[top]} == set(item["ports"]), name
            assert len(pins[top]) == item["accesses"], name
            a, b = masks(reference, reference.cell(name)), masks(ly, ly.cell(top))
            assert a.keys() == b.keys() and all((a[k] ^ b[k]).is_empty() for k in a), name
            # Retain the native texttype 2 labels, use a physical body tie and
            # compare to the original flat CDL. No implicit power short.
            row = db.Layout()
            row.dbu = ly.dbu
            dut = row.create_cell(top)
            dut.copy_tree(ly.cell(top))
            if name == "INVD1":
                row.write(str(target))
                untied = runner["lvs"](target, top, native/"cells.sp", name)
                assert not untied["ok"] and len(untied["ports"]) == 4
            if name != "TAPCELL":
                tap = row.create_cell("TAPCELL")
                tap.copy_tree(reference.cell("TAPCELL"))
                dut.insert(db.CellInstArray(tap.cell_index(), db.Trans(-tap_pitch, 0)))
            row.write(str(target))
            assert runner["drc"](target, top)["ok"], name
            assert runner["lvs"](target, top, native/"cells.sp", name)["ok"], name

    bench = runpy.run_path(str(pack/"stdcells/test_logic.py"))
    measured = {}
    for key, lib in library["liberty"].items():
        readings = bench["simulate"](native.parent, lib["voltage_v"],
                                     [f'.lib "models.lib" {key}', f'.temp {lib["temperature_c"]}'])
        measured[key] = readings["measured"]
    full = sum(t["summary"]["state_counts"]["satisfied"] for t in report["tops"])
    print(node, "native XOR/DRC/LVS and pin checks:", len(cells),
          "full:", full, "portable samples:", measured, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nodes", nargs="*")
    for node in parser.parse_args().nodes or LOCK["sha256"]:
        verify(ROOT/node)
