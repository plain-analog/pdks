"""Read pinned MIT inputs from local checkouts or their copies in a pack."""
import hashlib
import json
import re
from pathlib import Path

LOCK = json.loads(Path(__file__).with_name("openpdk").joinpath("upstream.json").read_bytes())
CORNERS = ("tt", "ss", "ff", "sf", "fs")


def checked(node, source, raw):
    data = raw if source.endswith(".gds") else raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != LOCK["sha256"][node][source]:
        raise ValueError(f"Unexpected input {source}. Use the revisions in scripts/openpdk/upstream.json")
    return data


def models(pack, node, checkout=None):
    """Preserve upstream Spectre decks and translate deterministic passives."""
    directory = pack / "frontend/models/spectre"
    for source in LOCK["sha256"][pack.name]:
        if not source.startswith("pdks/"):
            continue
        output = directory / Path(source).name
        raw = (checkout / source).read_bytes() if checkout else output.read_bytes()
        data = checked(pack.name, source, raw)
        if checkout:
            directory.mkdir(parents=True, exist_ok=True)
            output.write_bytes(data)
    lines = [f"* Synthetic BSIM4.8.1 and passives from ted-team/openpdk {LOCK['openpdk']}",
             "* See LICENSE.openpdk. The MOM W/L convention is documented in README.md."]
    for corner in CORNERS:
        cards = (directory / (corner + ".sp")).read_text(encoding="ascii")
        wrappers = (directory / (corner + ".scs")).read_text(encoding="ascii")
        res = re.search(r"r=\(([\d.]+)\*l/w\) isnoisy=yes", wrappers)
        cap = re.search(r"c=nlayer\*\(nfinger-1\)\*\(l_um-([\d.]+)\)\*([\de.-]+)", wrappers)
        if not res or not cap or float(cap[1]) != node["d"]["mom_fw"]:
            raise ValueError(f"Unexpected passive expression in {pack.name}/{corner}")
        # W in um counts adjacent gaps across plates. L is finger overlap in um.
        # ngspice's geometric capacitor takes F/m^2.
        cj = float(cap[2]) * 1e12
        lines.extend([f".lib {corner}", cards.rstrip(),
                      f".model rpoly r (rsh={res[1]} defw=1u tnom=27)",
                      f".model mom c (cj={cj:g} cjsw=0 defw=1u tnom=27)",
                      f".endl {corner}", ""])
    return "\n".join(lines)


def install_std(pack, checkout=None):
    """The delivered native files are also the offline regeneration inputs."""
    node = pack.name
    folder = pack / "stdcells/native"
    for source in LOCK["sha256"][node]:
        if source.startswith("stdcells/"):
            ext = Path(source).suffix
            name = "lib/" + Path(source).name if ext == ".lib" else "cells" + (".sp" if ext == ".cdl" else ext)
            output = folder / name
            raw = (checkout / source).read_bytes() if checkout else output.read_bytes()
            data = checked(node, source, raw)
            if checkout:
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(data)
    return folder
