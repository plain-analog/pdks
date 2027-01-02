"""Validate device model aliases and terminal mappings with the RNL runtime."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from rnl_support import rnl_args

ROOT = Path(__file__).resolve().parents[1]


def read(file):
    return json.loads(file.read_bytes())


def verify_pack(pack, standard):
    folder = pack / "frontend/symbols"
    catalog = read(folder / "catalog.json")
    items = [(selector, cell) for cell in catalog["cells"]
             for selector in cell.get("selectors", [cell["model"]])]
    lines = [
        "* Interface test only. Each terminal has a separate net.",
        '* @RNL(type="header") { @VERSION("0.4"); '
        f'@USE-PACKAGE(name="{catalog["package"]}", version="{catalog["version"]}", path="symbols.rnl"); }}',
    ]
    for i, (model, cell) in enumerate(items):
        nodes = " ".join(f"n{i}_{j}" for j in range(len(cell["pins"])))
        lines.append(f"X{i} {nodes} {model}")
    lines += ["* @RNL {", *[f"* #X{i} @PLACE({(i % 10)*50}, {-30*(i // 10)});"
                             for i in range(len(items))], "* }", ".end"]

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copyfile(folder / "symbols.rnl", work / "symbols.rnl")
        (work / "test.sp").write_bytes(("\n".join(lines) + "\n").encode())
        args = rnl_args()

        def run(command, *flags):
            return json.loads(subprocess.check_output(
                [os.environ.get("RNL_CLI", "rnl"), command, "test.sp", *args, *flags], cwd=work))

        host = run("snapshot", "--parts", "host")["levels"][0]["host"]
        order = {v["id"]: [t["name"] for t in v["terminals"]] for v in host["instances"]}
        for flags in ([], ["--include-std"]):
            doc = run("dump", *flags)
            assert not doc["failed"] and all(d["severity"] == "hint" for d in doc["diagnostics"]), pack
            lv = doc["levels"][0]
            shapes = {v["id"]: lv["symbols"][v["symbol"]] for v in lv["items"] if v["kind"] == "instance"}
            assert len(shapes) == len(items)
            for i, (model, cell) in enumerate(items):
                key = f"#X{i}"
                pins = cell["pins"]
                # RNL identifiers for numeric SPICE terminals are T1, T2, ...
                terms = [f"T{n}" if n.isdecimal() else n for n in cell.get("terminals", pins)]
                shape = shapes[key]
                assert order[key] == terms and shape["name"] == "$"+cell["resolved_symbol"], (pack, model)
                # Explicit terminals= bindings may be emitted as 1-based positions.
                bound = {terms[int(t)-1] if t.isdecimal() and t not in terms else t: p["pos"]
                         for p in shape["pins"] for t in p["terminals"]}
                assert set(bound) == set(terms), (pack, model, bound)
                roles = cell["symbol_terminals"]
                assert len(terms) == len(roles) == len(set(roles))
                if cell["symbol_package"] == catalog["package"]:
                    assert roles == terms and cell["symbol"] == cell["resolved_symbol"], model
                else:
                    mapping = standard[cell["symbol_package"], shape["name"]]
                    assert set(mapping) == set(roles)
                    assert [bound[t] for t in terms] == [mapping[r] for r in roles], (pack, model)
                for t, pin in zip(terms, pins):
                    if isinstance(pin, dict):
                        assert pin["name"] == t and bound[t] == [pin["x"], pin["y"]], (pack, model, t)
    print(pack.name, len(items), "selectors,", sum(len(c["pins"]) for _, c in items), "pins")


if __name__ == "__main__":
    data = json.loads(subprocess.check_output([os.environ.get("RNL_CLI", "rnl"), "catalog", *rnl_args()]))
    coords = {(s["package"], s["symbol"]): {p["terminal"]: p["at"] for p in s["pins"]}
              for s in data["symbols"]}
    for f in sorted(ROOT.glob("*/pdk.json")):
        if not f.parent.name.startswith("_"):
            verify_pack(f.parent, coords)
