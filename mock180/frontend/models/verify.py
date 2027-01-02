"""Run the same OTA at every corner. Keep simulator logs out of the pack."""
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def verify():
    exe = os.getenv("NGSPICE_CLI", "ngspice")
    vdd = json.loads((ROOT / "process.json").read_bytes())["vdd"]
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for rel in ("frontend/models/models.lib", "backend/laylark/app/ota.spi"):
            target = Path(tmp) / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, target)
        d = Path(tmp) / "frontend/models"
        bench = (ROOT / "frontend/models/smoke.cir").read_text(encoding="utf8")
        for corner in ("tt", "ss", "ff", "sf", "fs"):
            (d / "smoke.cir").write_bytes(bench.replace('"models.lib" tt', f'"models.lib" {corner}').encode())
            proc = subprocess.run([exe, "-n", "-b", "smoke.cir"], cwd=d, capture_output=True, timeout=60)
            log = (proc.stdout + proc.stderr).decode("utf8", "replace")
            if proc.returncode or re.search(r"(?i)\b(warning|error|failed|aborted|singular)\b", log):
                raise RuntimeError(f"{corner}: {log[-1200:]}")
            data = {}
            for key in ("v(output)", "v(rc)", "v(nl)", "v(nh)", "v(pl)", "v(ph)", "i(vdd)", "gain_1k", "peak", "low",
                        "@r1[resistance]", "@c1[capacitance]", "onoise_total", "inoise_total"):
                m = re.search(rf"(?im)^\s*{re.escape(key)}\s*=\s*([-+.e0-9]+)", log)
                if not m or not math.isfinite(float(m[1])):
                    raise RuntimeError(f"{corner}: missing or invalid {key}")
                data[key] = float(m[1])
            expected_r = {"ff": 360, "ss": 440}.get(corner, 400)
            if not (math.isclose(data["@r1[resistance]"], expected_r, rel_tol=1e-5)
                    and math.isclose(data["@c1[capacitance]"], 2.4e-15, rel_tol=1e-5)
                    and data["onoise_total"] > 0 and data["inoise_total"] > 0
                    and 0 < data["v(output)"] < vdd and data["gain_1k"] > 1
                    and data["peak"] > data["low"] > 0 and data["i(vdd)"] < 0
                    and data["v(nl)"] < data["v(nh)"] and data["v(pl)"] > data["v(ph)"]
                    and 0.4 < data["v(rc)"] / vdd < 0.6):
                raise RuntimeError(f"{corner}: unexpected operating point or response {data}")
            results[corner] = data
    return results


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
