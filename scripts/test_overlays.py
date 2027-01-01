"""Offline checks of the adapter release metadata and selective model import."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

try:
    from compression import zstd
except ImportError:
    import zstandard as zstd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pdk


class ModelTests(unittest.TestCase):
    def test_release_pins(self):
        for pack in ("sky130A", "gf180mcuD"):
            spec = pdk.read_json(ROOT / pack / "upstream.json")["volare"]
            tag = f"{spec['pdk_family']}-{spec['commit']}"
            self.assertEqual(spec["variant"], pack)
            self.assertEqual(spec["tag"], tag)
            self.assertEqual(spec["command"], f"python -B pdk.py fetch-models {pack}")
            self.assertTrue(spec["assets"])
            self.assertRegex(pdk.read_json(ROOT / pack / "upstream.json")["overlays"][0]["tree_sha256"],
                             "^[0-9a-f]{64}$")
            for asset in spec["assets"]:
                self.assertTrue(asset["url"].startswith(f"https://github.com/chipfoundry/volare/releases/download/{tag}/"))
                self.assertRegex(asset["sha256"], "^[0-9a-f]{64}$")

    def test_nested_archive(self):
        # A local gzip provider must use its pinned digest and exact file list.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            root = folder / "tiny"
            (root / "frontend").mkdir(parents=True)
            archive = folder / "source.tar.gz"
            with tarfile.open(archive, mode="w:gz") as tar:
                for file in ("a", "other"):
                    item = tarfile.TarInfo("project/node/models/" + file)
                    item.size = 1
                    tar.addfile(item, io.BytesIO(b"x"))
            tree = hashlib.sha256((hashlib.sha256(b"x").hexdigest() + "  models/a\n").encode()).hexdigest()
            overlay = dict(target_path="frontend/models", upstream_subpaths=["models"],
                           include_files=["models/a"], entries=["frontend/models/models/a"], tree_sha256=tree)
            asset = dict(sha256="0" * 64)
            provider = dict(variant="tiny", prefix="project/node", format="tar.gz", assets=[asset])
            manifest = root / "upstream.json"
            spec = dict(archive=provider, overlays=[overlay])
            manifest.write_text(json.dumps(spec), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                pdk.fetch_models(root, archive)
            asset["sha256"] = pdk.sha256_file(archive)
            manifest.write_text(json.dumps(spec), encoding="utf8")
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected download")):
                dest = pdk.fetch_models(root, archive)
            self.assertEqual((dest / "models/a").read_bytes(), b"x")
            self.assertFalse((dest / "models/other").exists())

    def test_fetch(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack = Path(tmp) / "sky130A"
            (pack / "frontend").mkdir(parents=True)
            spec = pdk.read_json(ROOT / pack.name / "upstream.json")
            overlay = spec["overlays"][0]
            overlay.pop("tree_sha256")  # The tiny fixture has its own archive digest.
            expected = [Path(p).relative_to("frontend/models") for p in overlay["entries"]]
            expected.append(Path("libs.ref/sky130_fd_pr/spice/example.spice"))
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w") as tar:
                for name in [f"sky130A/{p.as_posix()}" for p in expected] + [
                    "sky130B/libs.tech/ngspice/wrong.spice", "sky130A/libs.tech/other/example"
                ]:
                    item = tarfile.TarInfo(name)
                    item.size = 1
                    tar.addfile(item, io.BytesIO(b"*"))
            payload = zstd.compress(buf.getvalue())
            asset = spec["volare"]["assets"][0]
            spec["volare"]["assets"] = [asset]
            manifest = pack / "upstream.json"
            manifest.write_text(json.dumps(spec), encoding="utf8")
            with patch("urllib.request.urlopen", return_value=io.BytesIO(payload)):
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    pdk.fetch_models(pack)
            self.assertFalse((pack / "frontend/models").exists())
            asset["sha256"] = hashlib.sha256(payload).hexdigest()
            manifest.write_text(json.dumps(spec), encoding="utf8")
            with patch("urllib.request.urlopen", return_value=io.BytesIO(payload)):
                target = pdk.fetch_models(pack)
            self.assertCountEqual([p.relative_to(target) for p in target.rglob("*") if p.is_file()], expected)
            with self.assertRaisesRegex(RuntimeError, "already exists"):
                pdk.fetch_models(pack)

    def test_offline_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            node = "sky130A"
            pack = root / node
            shutil.copytree(ROOT / node, pack, ignore=shutil.ignore_patterns("models", "__pycache__"))
            info = pdk.read_json(pack / "pdk.json")
            meta = pdk.read_json(pack / "upstream.json")
            spec = meta["overlays"][0]
            files = {k.removeprefix("frontend/models/"): b"* test" for k in spec["entries"]}
            spinit = info["capabilities"]["simulation"]["spinit"]
            files[spinit.removeprefix("frontend/models/")] = b"set ngbehavior=hsa"
            files["libs.ref/sky130_fd_pr/spice/device.spice"] = b"* test device"
            tree = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                           for name, data in sorted(files.items()))
            spec["tree_sha256"] = hashlib.sha256(tree.encode()).hexdigest()
            raw = io.BytesIO()
            with tarfile.open(fileobj=raw, mode="w") as ar:
                for name, data in {**files, "libs.tech/combined/test/extra.log": b"omit"}.items():
                    member = tarfile.TarInfo(node + "/" + name)
                    member.size = len(data)
                    ar.addfile(member, io.BytesIO(data))
            asset = zstd.compress(raw.getvalue())
            pin = hashlib.sha256(asset).hexdigest()
            meta["volare"]["assets"] = [dict(url="https://example.org/test", sha256=pin)]
            (pack / "upstream.json").write_text(json.dumps(meta), encoding="utf8")

            def build(**options):
                stdout = io.StringIO()
                with redirect_stdout(stdout):
                    pdk.cmd_pack({node: pack}, node, root / "dist", options.pop("local", None), True, **options)
                return json.loads(stdout.getvalue())

            cache = root / "cache"
            with patch("urllib.request.urlopen", return_value=io.BytesIO(asset)):
                result = build(with_models=True, model_cache=cache)
            self.assertEqual(result["variant"], "complete")
            self.assertEqual(result["overlaid_upstream_files"], len(files))
            self.assertFalse((pack / "frontend/models").exists())
            self.assertEqual(pdk.read_json(pack / "pdk.json"), info)
            installed = root / "offline" / node
            with tarfile.open(result["archive"]) as ar:
                for member in ar:
                    dest = installed / Path(member.name).relative_to(node)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(ar.extractfile(member).read())
            unpacked = pdk.read_json(installed / "pdk.json")
            self.assertEqual(unpacked["pack_kind"], "complete")
            self.assertEqual(unpacked["capabilities"]["models"]["status"], "ready")
            self.assertEqual(unpacked["capabilities"]["models"]["entries"], spec["entries"])
            self.assertEqual(unpacked["capabilities"]["simulation"]["entries"], [spinit])
            self.assertEqual(pdk.read_json(installed / "upstream.json"), meta)
            self.assertTrue(pdk.check_pdk(installed, False, True)["ok"])
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected download")):
                self.assertEqual(build()["variant"], "adapter")
                for options in (dict(model_cache=cache), dict(local=installed),
                                dict(local=installed / "frontend/models")):
                    self.assertEqual(build(with_models=True, **options)["sha256"], result["sha256"])
                (cache / pin).write_bytes(b"corrupt")
                with self.assertRaisesRegex(ValueError, "Cached archive SHA-256 mismatch"):
                    build(with_models=True, model_cache=cache)
                (installed / spinit).write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "tree SHA-256 mismatch"):
                    build(with_models=True, local=installed)
                (installed / spinit).unlink()
                with self.assertRaisesRegex(ValueError, "initialization file"):
                    spec.pop("tree_sha256")
                    (pack / "upstream.json").write_text(json.dumps(meta), encoding="utf8")
                    build(with_models=True, local=installed)


if __name__ == "__main__":
    unittest.main()
