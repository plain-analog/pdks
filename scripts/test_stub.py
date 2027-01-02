"""Exercise the public stub exporter without any installed model overlay."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pdk
from scripts.stub_tech import Interface
from scripts.rnl_support import rnl_args


def run(*args, cwd=ROOT):
    proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if proc.returncode:
        raise AssertionError((args, proc.stdout, proc.stderr))
    return proc.stdout


def export(source, out, *args):
    return json.loads(run(sys.executable, "-B", ROOT/"pdk.py", "export-stub", source,
                          "--out", out, "--json", *args))


def fixture(tmp, api):
    draft = tmp / "lay_draft-smoke"
    (draft/"src").mkdir(parents=True)
    (draft/"toa.yaml").write_bytes(b"toa: 1\ntype: lay\ntitle: Interface smoke test\n")
    types = {**api.abstract, api.name: (api.entry, api.bases)}
    nodes = []
    for name, (source, bases) in types.items():
        base_names = ", ".join(bases) or "BaseTech"
        abstract = "false" if name == api.name else "true"
        nodes.append(f"  {name}: {{abstract: {abstract}, source: {{slot: pdk, path: {source}}}, bases: [{base_names}]}}")
    (draft/"lay.yaml").write_bytes((f"""kind: laylark
language: laylark_0_2
uses:
  pdk: external
cells:
  main.lyk:sample: {{tech: {api.name}}}
entries:
  main.lyk:main: {{tech: {api.name}}}
techmap:
""" + "\n".join(nodes) + "\n").encode("ascii"))
    (draft/"src/main.lyk").write_bytes(f'''from __future__ import laylark_0_2
load("@pdk/{api.entry}", "{api.name}")

@cell(tech={api.name}, name="sample")
def sample() -> Structure:
    place(tech().NMOS(w=1, l=1, nf=1))

@entry(tech={api.name}, dbu={api.name}.dbu, grid={api.name}.grid)
def main():
    place(sample())
'''.encode("ascii"))
    return draft


class StubTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()

    def check_pack(self, group, node):
        dst, tar = group / (node+"-stub"), group / "client.tar.gz"
        source = ROOT / node
        exported = export(source if node == "sky130A" else node, dst, "--tar", tar)
        self.assertEqual(hashlib.sha256(tar.read_bytes()).hexdigest(), exported["sha256"])
        manifest = pdk.read_json(dst/"pdk.json")
        self.assertEqual(manifest["pack_kind"], "stub")
        self.assertEqual(manifest["maturity"], "placeholder")
        self.assertEqual(manifest["layouts"], {})
        for name in ("models", "callbacks", "drc", "lvs", "pex"):
            self.assertEqual(manifest["capabilities"][name]["status"], "external")
            self.assertEqual(manifest["capabilities"][name]["entries"], [])
        with tarfile.open(tar) as ar:
            members = {node+"/"+f.relative_to(dst).as_posix(): f for f in dst.rglob("*") if f.is_file()}
            self.assertEqual(set(ar.getnames()), set(members))
            for name, f in members.items():
                self.assertEqual(ar.extractfile(name).read(), f.read_bytes())
        src = pdk.read_json(source/"pdk.json")["capabilities"]["layout"]
        old = Interface(source/src["laylark_root"], src["laylark_entry"])
        mount = dst/"backend/laylark/stub"
        new = Interface(mount, src["laylark_entry"])
        self.assertTrue(new.methods and new.layers)
        self.assertEqual(old.methods, new.methods)
        self.assertEqual(old.layers, new.layers)
        self.assertFalse(old.pairs & new.pairs)
        check = run(sys.executable, "-B", ROOT/"pdk.py", "check", dst, "--tools", "--hashes", "--json")
        self.assertTrue(json.loads(check)["ok"])
        run("rnl", "check", dst/"frontend/symbols/symbols.rnl", "--offline", *rnl_args())
        draft = fixture(group, new)
        common = ["toa", "--offline", "--no-workspace", "--json"]
        report = run(*common, "verify", "--types", "--rnl-path", dst/"frontend/symbols",
                     "--mount", "pdk="+str(mount), draft)
        result = json.loads(report.splitlines()[-1])
        self.assertTrue(result["ok"])
        self.assertFalse(result["unchecked"])
        assembled = group/"assemble"
        run(*common, "lay", "assemble", draft, "--mount", "pdk="+str(mount),
            "--entry", "main.lyk:main", "-o", assembled)
        cfg = assembled/"eval-config.json"
        data = pdk.read_json(cfg)
        slot = data["roots"][data["entry_root"]]["mounts"]["pdk"]
        data["roots"][slot]["maturity"] = "placeholder"
        cfg.write_text(json.dumps(data), encoding="utf8")
        run("laylark", "check", "--config", cfg)
        run("laylark", "check", "--deep", "--config", cfg)
        bad = subprocess.run(["laylark", "check", "--production", "--config", cfg], capture_output=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn(b"E4-10", bad.stderr)

    def test_interfaces(self):
        for node in ("mock180", "sky130A", "gf180mcuD"):
            with self.subTest(node=node):
                self.check_pack(self.tmp/node, node)

    def test_reject_unexpected_content_without_relying_on_checksums(self):
        dst = self.tmp/"stub"
        export("mock180", dst)
        for name in ("frontend/models/a.scs", "frontend/callbacks/f.py", "verification/lvs/map.json",
                     "backend/laylark/native/t.lyk", "backend/samples/geom.gds", "server-lock.json",
                     "sources.json", "stdcells/test.sp", "extra.oas", "secret.lib", "x.drc", "x.lvs", "x.rcx"):
            with self.subTest(name=name):
                f = dst/name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("unexpected", encoding="utf8")
                self.assertFalse(self.valid(dst))
                f.unlink()
                for parent in f.parents:
                    if parent == dst or any(parent.iterdir()):
                        break
                    parent.rmdir()
        self.assertTrue(self.valid(dst))
        entry = dst/"backend/laylark/stub/tech.lyk"
        original = entry.read_text(encoding="utf8")
        for before, after in [("layer(60000, 60000)", "layer(1, 0)"), ("def nch(", "def missing("),
                              ("nf: int=1", "fingers: int=1"), ("grid =", "rule = 42\n    grid =")]:
            self.assertIn(before, original)
            entry.write_text(original.replace(before, after), encoding="utf8")
            sums = pdk.compute_sha256sums_lines(dst, "stub")
            (dst/"SHA256SUMS").write_bytes(("\n".join(sums) + "\n").encode())
            self.assertFalse(self.valid(dst))

    def test_collision_rejected_before_publication(self):
        import shutil
        source = self.tmp/"source"
        shutil.copytree(ROOT/"mock180", source)
        tech = source/"backend/laylark/tech/devices.lyk"
        tech.write_bytes(tech.read_bytes().replace(b"layer(1, 0)", b"layer(60000, 60000)"))
        dest, tar = self.tmp/"out", self.tmp/"bad.tar.gz"
        proc = subprocess.run([sys.executable, "-B", ROOT/"pdk.py", "export-stub", source,
                               "--out", dest, "--tar", tar, "--json"], capture_output=True)
        self.assertIn("collide", json.loads(proc.stdout)["error"])
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(dest.exists() or tar.exists())

    def valid(self, dst):
        proc = subprocess.run([sys.executable, "-B", ROOT/"pdk.py", "check", dst, "--json"],
                              capture_output=True, text=True)
        return json.loads(proc.stdout)["ok"]


if __name__ == "__main__":
    unittest.main()
