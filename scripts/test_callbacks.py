"""Local checks for the callback command and technology discovery."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pdk


class CallbackTests(unittest.TestCase):
    def invoke(self, *args, ok=True):
        proc = subprocess.run([sys.executable, "-B", ROOT / "pdk.py", "callback", *args, "--json"],
                              capture_output=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        return json.loads(proc.stdout)

    def test_summary(self):
        result = self.invoke("mock180", "solve", "--cell", "nch", "--set", "w=8",
                             "--set", "l=0.6", "--set", "nf=2")
        self.assertEqual(result["summary"], dict(w_finger_um=4, w_total_um=8, l_um=0.6, nf=2))
        self.assertEqual(result["result"]["values"]["w"], 8)
        self.assertIsNone(self.invoke("mock180", "solve", "--cell", "rpoly")["summary"])
        self.assertEqual(self.invoke("mock180", "solve", "--cell", "nch", "--set", "nf=0",
                                     ok=False)["status"], "error")

    def test_mock_fingers(self):
        for folder in ROOT.glob("mock[0-9]*"):
            with self.subTest(node=folder.name):
                def solve(nf):
                    return self.invoke(folder.name, "solve", "--cell", "nch", "--set", "w=20",
                                       "--set", "l=0.36", "--set", f"nf={nf}")["result"]

                wide = solve(1)
                self.assertTrue(wide["warnings"])
                self.assertEqual(wide["values"]["nf"], 1)
                self.assertEqual(wide["derived"]["recommended_nf"], 4)
                adjusted = solve(3)
                self.assertTrue(adjusted["warnings"])
                self.assertEqual(adjusted["derived"]["recommended_nf"], 4)
                self.assertEqual(adjusted["spice_nf_um"], adjusted["values"])
                self.assertAlmostEqual(adjusted["spice_um"]["w"] * 3, adjusted["values"]["w"])
                solved = solve(4)
                self.assertFalse(solved["warnings"])
                self.assertAlmostEqual(solved["derived"]["w_finger_over_l"], 5 / .36)
                self.assertEqual(solved["spice_nf_um"], dict(w=20, l=.36, nf=4))
                self.assertEqual(solved["spice_um"], dict(w=5, l=.36, m=4))

        boundary = self.invoke("mock180", "solve", "--cell", "pch_lvt", "--set", "w=24",
                               "--set", "l=0.4", "--set", "nf=3")["result"]
        self.assertFalse(boundary["warnings"])
        self.assertEqual(boundary["derived"]["w_finger_over_l"], 20)
        too_wide = self.invoke("mock180", "solve", "--cell", "pch", "--set", "w=10000",
                               "--set", "l=0.18")["result"]
        self.assertIsNone(too_wide["derived"]["recommended_nf"])

    def test_mock_passives(self):
        for folder in ROOT.glob("mock[0-9]*"):
            node = folder.name
            width = pdk.read_json(folder / "process.json")["d"]["mom_fw"]
            mom = self.invoke(node, "solve", "--cell", "mom", "--set", "l=4", "--set", "m=6",
                              "--set", "botLayer=1", "--set", "topLayer=3")["result"]
            self.assertEqual(mom["derived"]["spectre_params"], dict(l_um=4, nfinger=6, nlayer=3))
            self.assertAlmostEqual(mom["derived"]["c_nom_ff"], .2 * 3 * 5 * (4-width))
            self.assertEqual(mom["spice_um"], dict(w=15, l=round(4-width, 6)))
            rp = self.invoke(node, "solve", "--cell", "rpoly")["result"]
            self.assertEqual(rp["derived"]["r_ohm_by_corner"],
                             dict(tt=400, ss=440, ff=360, sf=400, fs=400))

    def test_all_packs(self):
        for node, path in pdk.discover_pdks().items():
            manifest = pdk.read_json(path / "pdk.json")
            layout = manifest["capabilities"]["layout"]
            self.assertTrue((path / layout["laylark_root"] / layout["laylark_entry"]).is_file())
            if manifest["pack_kind"] == "adapter":
                report = subprocess.check_output([sys.executable, "-B", "callback.py", "verify"],
                                                 cwd=path / "frontend/callbacks")
                verified = json.loads(report)
                self.assertEqual(verified["status"], "ok")
                tested = pdk.read_json(path / "frontend/callbacks/tested.json")
                sample = tested["result"]
                self.assertEqual(pdk.callback_summary(sample)["w_total_um"], 2.0)
                cell = sample["cell"]
                edits = [arg for k, v in sample["changes"] for arg in ("--set", f"{k}={v}")]
                solved = self.invoke(node, "solve", "--cell", cell, *edits)
                self.assertEqual(solved["result"]["values"], sample["values"])
                self.assertEqual(solved["summary"], pdk.callback_summary(sample))
                vendor = path / "frontend/callbacks/vendor/checked-cells.json"
                expected = len(pdk.read_json(vendor)["cells"]) if vendor.exists() else manifest["symbols"]["count"]
                self.assertEqual(verified["result"]["defaults"], expected)
            else:
                cell = "nch"
            self.assertEqual(self.invoke(node, "info", "--cell", cell)["status"], "ok")

    def test_legacy_manifest(self):
        for path in pdk.discover_pdks().values():
            manifest = pdk.read_json(path / "pdk.json")
            manifest["maturity"] = "reviewed"
            layout = manifest["capabilities"]["layout"]
            del layout["laylark_entry"]
            self.assertTrue(pdk.validate_manifest(path, manifest))
            del layout["laylark_root"]
            self.assertFalse(pdk.validate_manifest(path, manifest))


if __name__ == "__main__":
    unittest.main()
