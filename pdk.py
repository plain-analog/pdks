"""PlainAnalog PDK Pack CLI (plain-analog-pdk/1). Python 3.9+ (model downloads need Zstandard).

Commands:
  python pdk.py list [--json]
  python pdk.py show <id>
  python pdk.py callback <id> info|solve --cell <cell> [--set key=value] [--json]
  python pdk.py device <id> <cell> [--json]
  python pdk.py init <id> --kind complete|adapter|synthetic [--out parent]
  python pdk.py check [id|directory] [--tools] [--hashes] [--json]
  python pdk.py fetch-models <adapter> [--model-archive FILE]
  python pdk.py export-stub <id|dir> --out DIR [--tar FILE] [--json]
  python pdk.py pack <id> --out DIR [--with-models] [--upstream-dir PATH | --model-cache DIR | --model-archive FILE] [--json]
  python pdk.py hashes [id] [--write]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA_VERSION = "plain-analog-pdk/1"
TOA_REPOSITORY = "https://github.com/plain-analog/pdks.git"
CAPABILITY_KEYS = ("models", "callbacks", "symbols", "layout", "drc", "lvs", "pex")
CAPABILITY_STATUSES = ("ready", "partial", "external", "planned", "none")
PACK_KINDS = ("complete", "adapter", "stub")
FIXED_TAR_MTIME = 1767225600  # 2026-01-01T00:00:00Z for reproducible tarballs


def read_json(path: Path) -> dict:
    return json.loads(path.read_bytes().decode("utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def discover_pdks() -> dict[str, Path]:
    found: dict[str, Path] = {}
    for manifest in sorted(HERE.glob("*/pdk.json")):
        folder = manifest.parent.resolve()
        if folder.name.startswith((".", "_")):
            continue
        found[folder.name] = folder
    return found


def resolve_tool(name: str, env_var: str) -> str | None:
    env_val = os.environ.get(env_var)
    if env_val:
        p = Path(env_val)
        if p.is_file():
            return str(p.resolve())
        resolved = shutil.which(env_val)
        if resolved:
            return resolved
    on_path = shutil.which(name)
    if on_path:
        return on_path
    exe = f"{name}.exe" if os.name == "nt" else name
    home = Path.home()
    candidates = [
        home / ".plain-analog" / "bin" / exe,
        home / ".local" / "bin" / exe,
    ]
    plain_home = os.environ.get("PLAIN_ANALOG_HOME")
    if plain_home:
        candidates.insert(0, Path(plain_home) / "bin" / exe)
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return None


def run_cmd(argv: list[str], cwd: Path, *, env=None) -> subprocess.CompletedProcess:
    proc = subprocess.run(argv, cwd=str(cwd), capture_output=True, env=env)
    if proc.returncode != 0:
        out = (proc.stderr + proc.stdout).decode("utf-8", "replace").strip()
        raise RuntimeError(f"{argv[0]} exited {proc.returncode}: {out[:800]}")
    return proc


def _ensure_inside(root: Path, rel_path: str) -> Path:
    resolved = (root / rel_path).resolve()
    if root not in resolved.parents or not resolved.exists():
        raise RuntimeError(f"entry missing or escapes pack root: {rel_path}")
    return resolved


def validate_manifest(pdk_dir: Path, info: dict) -> list[str]:
    """Validate pdk.json against the plain-analog-pdk/1 contract using stdlib only."""
    errors: list[str] = []

    def check(cond: bool, msg: str) -> None:
        if not cond:
            errors.append(msg)

    check(info.get("schema") == SCHEMA_VERSION, f"schema must be '{SCHEMA_VERSION}'")
    stub = info.get("pack_kind") == "stub"
    if stub:
        # Export destinations can be named independently of the selected PDK.
        check(info.get("maturity") == "placeholder", "stub maturity must be placeholder")
    else:
        expected_id = "starter" if pdk_dir == HERE / "_template" else pdk_dir.name
        check(info.get("id") == expected_id, f"id '{info.get('id')}' must match folder '{pdk_dir.name}'")
    check(isinstance(info.get("version"), str) and bool(info["version"]), "version must be non-empty string")
    check(isinstance(info.get("title"), str) and bool(info["title"]), "title must be non-empty string")
    if not stub:
        check(isinstance(info.get("license"), str) and bool(info["license"]), "license must be non-empty string")
    check(info.get("pack_kind") in PACK_KINDS, f"pack_kind must be one of {PACK_KINDS}")

    check(info.get("maturity", "reviewed") in ("placeholder", "release", "reviewed"), "invalid maturity")
    check(bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", str(info.get("id") or ""))), "invalid pack ID")
    lic_files = info.get("license_files")
    if stub:
        check(lic_files is None, "stub must not include source license files")
    elif isinstance(lic_files, list) and lic_files:
        for lf in lic_files:
            try:
                _ensure_inside(pdk_dir, lf)
            except RuntimeError as exc:
                errors.append(str(exc))
    else:
        errors.append("license_files must be a non-empty list")

    required = ["devices.csv", "SHA256SUMS"]
    if not stub:
        required.extend(["README.md", "ORIGIN.md"])
    for req_file in required:
        check((pdk_dir / req_file).is_file(), f"missing required file: {req_file}")

    proc = info.get("process")
    if isinstance(proc, dict):
        check(isinstance(proc.get("stack"), str) and bool(proc["stack"]), "process.stack required")
        check(isinstance(proc.get("dbu_nm"), (int, float)) and proc["dbu_nm"] > 0, "process.dbu_nm must be > 0")
        check(isinstance(proc.get("grid_nm"), (int, float)) and proc["grid_nm"] > 0, "process.grid_nm must be > 0")
    else:
        errors.append("process object required")

    syms = info.get("symbols")
    if isinstance(syms, dict):
        check(isinstance(syms.get("package"), str) and bool(syms["package"]), "symbols.package required")
        check(isinstance(syms.get("version"), str) and bool(syms["version"]), "symbols.version required")
        check(isinstance(syms.get("count"), int) and syms["count"] >= 1, "symbols.count must be >= 1")
        check(isinstance(syms.get("pins"), int) and syms["pins"] >= 1, "symbols.pins must be >= 1")
    else:
        errors.append("symbols object required")

    layouts = info.get("layouts")
    if stub:
        check(layouts == {}, "stubs cannot declare physical examples")
    elif isinstance(layouts, dict) and layouts:
        for case, expected in layouts.items():
            check(isinstance(expected, int) and expected >= 0, f"layouts.{case} must be int >= 0")
            try:
                _ensure_inside(pdk_dir, f"backend/laylark/{case}.json")
            except RuntimeError as exc:
                errors.append(str(exc))
    else:
        errors.append("layouts object must contain at least one case")

    caps = info.get("capabilities")
    if isinstance(caps, dict):
        sim = caps.get("simulation", {})
        if not isinstance(sim, dict):
            errors.append("capabilities.simulation must be an object")
        elif "spinit" in sim:
            path = sim["spinit"]
            # External overlays can be absent during pack validation.
            if (not isinstance(path, str) or not path or ":" in path or "\\" in path
                    or path.startswith("/") or any(part in ("", ".", "..") for part in path.split("/"))
                    or pdk_dir.resolve() not in (pdk_dir / path).resolve().parents):
                errors.append("capabilities.simulation.spinit must be a pack-relative file path")
        for key in CAPABILITY_KEYS + tuple(k for k in ("stdcells", "simulation") if k in caps):
            cap = caps.get(key)
            if not isinstance(cap, dict):
                errors.append(f"capabilities.{key} missing")
                continue
            check(cap.get("status") in CAPABILITY_STATUSES, f"capabilities.{key}.status invalid")
            check(isinstance(cap.get("tool"), str) and bool(cap["tool"]), f"capabilities.{key}.tool required")
            check(isinstance(cap.get("notes"), str) and bool(cap["notes"]), f"capabilities.{key}.notes required")
            if key == "layout" and ("laylark_root" in cap or "laylark_entry" in cap):
                root = cap.get("laylark_root")
                entry = cap.get("laylark_entry")
                if not (isinstance(root, str) and root and isinstance(entry, str)
                        and entry.endswith(".lyk") and not Path(root).anchor and not Path(entry).anchor):
                    errors.append("layout requires a relative laylark_root and .lyk laylark_entry")
                else:
                    try:
                        mount = _ensure_inside(pdk_dir, root)
                        check(mount.is_dir() and _ensure_inside(mount, entry).is_file(),
                              "layout technology entry must be a file inside its mount")
                    except RuntimeError as exc:
                        errors.append(f"capabilities.layout: {exc}")
            entries = cap.get("entries")
            if isinstance(entries, list):
                if key in ("drc", "lvs") and "runner" in cap:
                    field = {"python": "script", "strmrun": "deck"}.get(cap["runner"])
                    check(bool(field) and cap.get(field) in entries,
                          f"capabilities.{key}: declare the runner file in entries")
                    if field == "deck":
                        check(isinstance(cap.get("vars"), dict),
                              f"capabilities.{key}: deck variables required")
                if key == "stdcells":
                    check(isinstance(cap.get("cell_count"), int) and cap["cell_count"] >= 0,
                          "capabilities.stdcells: expected a nonnegative cell_count")
                for entry in entries:
                    try:
                        _ensure_inside(pdk_dir, entry)
                    except RuntimeError as exc:
                        errors.append(f"capabilities.{key}: {exc}")
            else:
                errors.append(f"capabilities.{key}.entries must be a list")
    else:
        errors.append("capabilities object required")

    if "upstream" in info:
        try:
            _ensure_inside(pdk_dir, info["upstream"])
        except RuntimeError as exc:
            errors.append(f"upstream: {exc}")

    return errors


def _pack_files_for_hashes(pdk_dir: Path, pack_kind: str) -> list[Path]:
    """Return sorted relative file paths included in SHA256SUMS."""
    skip_dirs = {"__pycache__"}
    if pack_kind == "adapter":
        # Upstream overlay folders are excluded from Git SHA256SUMS for adapter packs
        skip_prefixes = {("frontend", "models")}
    else:
        skip_prefixes = set()

    files: list[Path] = []
    for path in sorted(pdk_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(pdk_dir)
        if rel.name == "SHA256SUMS":
            continue
        if any(part in skip_dirs for part in rel.parts):
            continue
        if len(rel.parts) >= 2 and (rel.parts[0], rel.parts[1]) in skip_prefixes:
            continue
        files.append(rel)
    files.sort(key=lambda p: p.as_posix())
    return files


def compute_sha256sums_lines(pdk_dir: Path, pack_kind: str) -> list[str]:
    lines: list[str] = []
    for rel in _pack_files_for_hashes(pdk_dir, pack_kind):
        lines.append(f"{sha256_file(pdk_dir / rel)}  {rel.as_posix()}")
    return lines


def check_laylark_case(laylark_bin: str, work: Path, case: str, expected_satisfied: int | None,
                       placeholder: bool = False, *, assembled: bool = False) -> dict:
    cfg = f"{case}.json"
    full = ["--check-level", "full", "--fail-on", "violation,unchecked"]
    with tempfile.TemporaryDirectory(prefix="plain-analog-pdk-") as td:
        out = Path(td) / case
        flags = ["--config", cfg]
        if placeholder:
            refusal = subprocess.run([laylark_bin, "check", *flags, "--production"],
                                     cwd=work, capture_output=True)
            if refusal.returncode != 1 or b"E4-10" not in refusal.stderr:
                raise RuntimeError(f"{case}: expected placeholder rejection E4-10")
        elif not assembled:  # Generated TOA configs do not carry the pack maturity flag.
            flags.append("--production")
        run_cmd([laylark_bin, "check", *flags], work)
        run_cmd([laylark_bin, "check", "--deep", *flags], work)
        run_cmd(
            [laylark_bin, "build", *flags, "--out-dir", str(out), "--check", *full],
            work,
        )
        replay = run_cmd(
            [
                laylark_bin,
                "assert",
                str(out / "layout.gds"),
                str(out / "check-evidence.json"),
                *full,
                "--out",
                str(out / "replay.json"),
            ],
            work,
        )
        sample = work.parent / "samples" / (case + ".gds")
        if placeholder and sample.is_file() and sha256_file(sample) != sha256_file(out / "layout.gds"):
            raise RuntimeError(f"{case}: sample GDS differs from current build")
        unmodeled = replay.stderr.count(b"warning:unmodeled-connectivity-layer")
        if unmodeled:
            raise RuntimeError(f"{work.name}/{case}: {unmodeled} unmodeled connectivity layer warnings")

        satisfied_total = 0
        for report_name in ("check-report.json", "replay.json"):
            report = read_json(out / report_name)
            if not report.get("completed") or report.get("check_level") != "full":
                raise RuntimeError(f"{case}/{report_name}: incomplete or wrong check_level")
            hits = 0
            for top in report.get("tops", []):
                summary = top["summary"]
                counts = summary["state_counts"]
                if (
                    not top.get("completed")
                    or summary.get("skipped_subcell_assertions")
                    or summary.get("unvisited_instances")
                ):
                    raise RuntimeError(f"{case}/{report_name}: skipped assertions or unvisited instances")
                if counts.get("violation") or counts.get("unchecked") or counts.get("waived"):
                    raise RuntimeError(f"{case}/{report_name}: non-zero violation/unchecked/waived: {counts}")
                hits += counts.get("satisfied", 0)
            if expected_satisfied is None:
                if hits == 0:
                    raise RuntimeError(f"{case}: no assertions exercised")
                expected_satisfied = hits
            if hits != expected_satisfied:
                raise RuntimeError(f"{case}/{report_name}: expected {expected_satisfied} satisfied, got {hits}")
            satisfied_total = hits
    return {"case": case, "satisfied": satisfied_total, "ok": True, "placeholder_rejected": placeholder}


def _toa(cwd: Path, *args: str, workspace: bool = False) -> list[dict]:
    cli = resolve_tool("toa", "TOA_CLI")
    if not cli:
        raise RuntimeError("TOA 0.3 CLI not found (set TOA_CLI or add toa to PATH)")
    flags = [] if workspace else ["--no-workspace"]
    result = run_cmd([cli, "--offline", "--json", *flags, *args], cwd)
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    # Library check reports Git history and file modes as out of scope on a checkout.
    summary = events[-1] if events else {}
    if (not summary.get("ok") or summary.get("warnings") or summary.get("missing_tools")
            or (args[0] != "check" and summary.get("unchecked"))):
        raise RuntimeError(f"TOA {args[0]} did not pass cleanly: {str(events[-1:])[:600]}")
    return events[:-1]


def _toa_stage(work: Path) -> None:
    # Isolate seal's Git index and attributes from the caller, even in ignored build directories.
    run_cmd(["git", "init", "--quiet"], work)
    (work / ".gitattributes").write_bytes(b"* -text\n")


def _lay_inputs(pack: Path, info: dict) -> tuple[dict, dict, str, str]:
    """Read only the public entry module's sibling sources and viewer style assets."""
    import ast

    layout = info["capabilities"]["layout"]
    root = _ensure_inside(pack, layout["laylark_root"])
    entry = layout["laylark_entry"]
    folder = _ensure_inside(root, entry).parent
    files = {}
    classes = {}
    license_id = None
    for path in sorted(folder.glob("*.lyk")):
        rel = path.relative_to(root).as_posix()
        files[rel] = path.read_bytes()
        code = files[rel].decode("utf-8")
        header = re.match(r"# SPDX-License-Identifier: ([\w.-]+)\nfrom __future__ import laylark_0_2\n", code)
        if not header or (license_id and header[1] != license_id):
            raise ValueError(f"{rel}: expected matching SPDX and Laylark 0.2 headers")
        license_id = header[1]
        for cls in ast.parse(code, filename=rel).body:
            if isinstance(cls, ast.ClassDef):
                abstract = any(isinstance(d, ast.Name) and d.id == "abstract" for d in cls.decorator_list)
                classes[cls.name] = (rel, abstract, [base.id for base in cls.bases])
    for path in [*folder.glob("*.styles.json"), *(folder / "display").glob("*.styles.json")]:
        files[path.relative_to(root).as_posix()] = path.read_bytes()
    # Include frozen GDS collateral referenced by complex technology modules.
    gds_dir = folder / "gds"
    if gds_dir.is_dir():
        for path in sorted(gds_dir.rglob("*.gds")):
            if path.is_file() and not path.is_symlink():
                files[path.relative_to(root).as_posix()] = path.read_bytes()
    concrete = [key for key, (rel, abstract, _) in classes.items() if rel == entry and not abstract]
    if not license_id or len(concrete) != 1:
        raise ValueError(f"{entry}: expected one concrete technology")
    return files, classes, concrete[0], license_id


def _lay_yaml(classes: dict, consumer: str = "", tech: str = "") -> bytes:
    lines = ["kind: laylark", "language: laylark_0_2"]
    if consumer:
        lines += [f"uses: {{pdk: {consumer}}}", "cells:", f"  main.lyk:sample: {{tech: {tech}}}",
                  "entries:", f"  main.lyk:main: {{tech: {tech}}}"]
    else:
        lines += ["classes:", *(f"  {rel}:{key}: {{tech: {key}}}" for key, (rel, _, _) in classes.items())]
    lines.append("techmap:")
    for key, (rel, abstract, bases) in classes.items():
        source = f"object: {consumer}, path: {rel}" if consumer else f"self: {rel}"
        lines.append(f"  {key}: {{abstract: {str(abstract).lower()}, source: {{{source}}}, bases: [{', '.join(bases)}]}}")
    return ("\n".join(lines) + "\n").encode()


def _lay_payload(info: dict, inputs: tuple) -> dict[str, bytes]:
    files, classes, _, license_id = inputs
    return {
        "toa.yaml": f"toa: 1\ntype: lay\ntitle: {info['id']}-tech\nlicense: {license_id}\n".encode(),
        "lay.yaml": _lay_yaml(classes),
        **{"src/" + name: data for name, data in files.items()},
    }


def _source_bytes(rows: list[dict]) -> bytes:
    return b'{"toa":"source/2"}\n' + b"".join((json.dumps(row) + "\n").encode() for row in rows)


def _source_rows(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    if not rows or rows[0] != {"toa": "source/2"}:
        raise ValueError(f"invalid TOA source/2 list: {path}")
    return rows[1:]


def _toa_anchor(name: str, oid: str) -> dict:
    return dict(laylark_tech=oid, object_path=f"toa/{oid}", library_root="toa", label=name + "-tech")


def _toa_git_source(name: str, oid: str) -> dict:
    return {"git": TOA_REPOSITORY, "path": f"{name}/toa/{oid}"}


def _toa_index(pdks: dict[str, Path]) -> bytes:
    rows = []
    for name, pack in sorted(pdks.items()):
        anchor = read_json(pack / "pdk.json").get("toa")
        if not anchor:
            continue
        # Keep older sealed generations discoverable, recommending only the active one.
        for path in sorted((pack / "toa").glob("lay_*.source.jsonl")):
            entry, = _source_rows(path)
            oid = entry["object"]
            row = {"object": oid, "sources": [{"local": f"{name}/toa/{oid}"}],
                   "label": anchor["label"]}
            if oid == anchor["laylark_tech"]:
                row["latest"] = True
            row["license"] = entry["license"]
            rows.append(row)
    return _source_bytes(rows)


def write_toa_index(pdks: dict[str, Path]) -> None:
    (HERE / "library.source.jsonl").write_bytes(_toa_index(pdks))


def _lay_tree_id(folder: Path) -> str:
    """Check the regular, non-executable Git tree even outside a checkout."""
    def digest(kind: bytes, data: bytes) -> bytes:
        header = kind + b" " + str(len(data)).encode() + b"\0"
        return hashlib.sha1(header + data).digest()

    tree = bytearray()
    for path in sorted(folder.iterdir(), key=lambda p: p.name + ("/" if p.is_dir() else "")):
        if path.is_symlink():
            raise ValueError(f"unexpected link in technology object: {path.name}")
        mode, oid = ((b"40000", bytes.fromhex(_lay_tree_id(path))) if path.is_dir() else
                     (b"100644", digest(b"blob", path.read_bytes())))
        tree.extend(mode + b" " + path.name.encode() + b"\0" + oid)
    return digest(b"tree", bytes(tree)).hex()


def _check_lay_files(folder: Path, payload: dict[str, bytes]) -> None:
    actual = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    if actual != payload:
        diff = sorted(k for k in actual.keys() | payload.keys() if actual.get(k) != payload.get(k))
        raise ValueError(f"TOA technology drift in {diff}. Regenerate with pdk.py export-toa")
    if folder.name != "lay_" + _lay_tree_id(folder):
        raise ValueError("sealed technology name does not match its Git tree")


def export_toa(pack: Path) -> dict:
    info = read_json(pack / "pdk.json")
    inputs = _lay_inputs(pack, info)
    payload = _lay_payload(info, inputs)
    library = pack / "toa"
    with tempfile.TemporaryDirectory(prefix="pdk-tech-") as tmp:
        work = Path(tmp)
        _toa_stage(work)
        # TOA draft tags allow hyphens, while pack IDs may contain underscores.
        draft = "lay_draft-" + info["id"].lower().replace("_", "-") + "-tech"
        for rel, data in payload.items():
            path = work / draft / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        _toa(work, "lay", "check", draft)
        sealed = _toa(work, "seal", draft)
        oid = next(row["object"] for row in sealed if row["kind"] == "sealed")
        _check_lay_files(work / oid, payload)
        _toa(work, "verify", "--types", oid)
        library.mkdir(exist_ok=True)
        if (library / oid).exists():
            _check_lay_files(library / oid, payload)
        else:
            shutil.copytree(work / oid, library / oid)
        sidecar = oid + ".source.jsonl"
        # Publication sidecars locate objects in Git. Only the root index uses local sources.
        row, = _source_rows(work / sidecar)
        row["sources"] = [_toa_git_source(info["id"], oid)]
        (library / sidecar).write_bytes(_source_bytes([row]))
    info["toa"] = _toa_anchor(info["id"], oid)
    (pack / "pdk.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").encode())
    sums = compute_sha256sums_lines(pack, info["pack_kind"])
    (pack / "SHA256SUMS").write_bytes(("\n".join(sums) + "\n").encode())
    return {"id": info["id"], "object": oid, "class": inputs[2], "classes": list(inputs[1]),
            "entry": info["capabilities"]["layout"]["laylark_entry"]}


def _check_consumer(source: dict, oid: str, entry: str, inputs: tuple) -> dict:
    """Exercise a hash-bound PCell via the checkout index or a standalone object locator."""
    laylark = resolve_tool("laylark", "LAYLARK_CLI")
    if not laylark:
        raise RuntimeError("Laylark CLI not found")
    _, classes, tech, _ = inputs
    with tempfile.TemporaryDirectory(prefix="pdk-consumer-") as tmp:
        work = Path(tmp)
        _toa_stage(work)
        (work / "workspace.source.jsonl").write_bytes(_source_bytes([source]))
        draft = work / "lay_draft-consumer"
        (draft / "src").mkdir(parents=True)
        (draft / "toa.yaml").write_bytes(
            f"toa: 1\ntype: lay\ntitle: consumer\nlicense: MIT\ndependencies:\n  toa: [{oid}]\n".encode())
        (draft / "lay.yaml").write_bytes(_lay_yaml(classes, oid, tech))
        (draft / "src/main.lyk").write_bytes(f"""# SPDX-License-Identifier: MIT
from __future__ import laylark_0_2
load("@pdk/{entry}", "{tech}")

@cell(tech={tech}, name="sample")
def sample() -> Structure:
    place(tech().NMOS(w=1, l=1, nf=1))
    assert_area(tech().l_m1, min_area=0.001, name="metal_access")

@entry(tech={tech}, dbu={tech}.dbu, grid={tech}.grid)
def main():
    place(sample())
""".encode())
        sealed = _toa(work, "seal", draft.name, workspace=True)
        top = next(row["object"] for row in sealed if row["kind"] == "sealed")
        # Seal also writes local locators. Exercise assembly from the workspace list alone.
        (work / (top + ".source.jsonl")).unlink()
        events = _toa(work, "lay", "assemble", top, "--entry", "main.lyk:main",
                      "--require-locked-inputs", "-o", "assembled", workspace=True)
        run = next(row["run"] for row in events if row["kind"] == "layout")
        if run["roots"][top]["mounts"].get("pdk") != oid or run["unlocked"]:
            raise ValueError("assembly did not resolve the sealed technology")
        result = check_laylark_case(laylark, work / "assembled", "eval-config", None, assembled=True)
        return {"object": top, "pdk": oid, "satisfied": result["satisfied"], "locked": True}


def check_toa(pack: Path, info: dict, tools: bool) -> dict:
    anchor = info["toa"]
    oid = anchor["laylark_tech"]
    if not re.fullmatch(r"lay_[a-f0-9]{40}", oid) or anchor != _toa_anchor(info["id"], oid):
        raise ValueError("invalid TOA technology binding")
    library = pack / anchor["library_root"]
    if any((library / name).exists() for name in (".gitattributes", "library.source.jsonl")):
        raise ValueError("nested TOA library metadata is not allowed")
    inputs = _lay_inputs(pack, info)
    obj = _ensure_inside(pack, anchor["object_path"])
    _check_lay_files(obj, _lay_payload(info, inputs))
    sidecar, = _source_rows(library / (oid + ".source.jsonl"))
    if (sidecar.get("object") != oid or sidecar.get("license") != inputs[3] or
            sidecar.get("sources") != [_toa_git_source(info["id"], oid)]):
        raise ValueError("invalid TOA publication sidecar")

    # Extracted archives are self-contained. No Git fetch or nested library list is needed.
    source = {"object": oid, "sources": [{"local": obj.as_posix()}]}
    if pack.parent == HERE and pack.name == info["id"] and (HERE / "library.source.jsonl").is_file():
        rows = _source_rows(HERE / "library.source.jsonl")
        latest = [row for row in rows if row.get("label") == anchor["label"] and row.get("latest")]
        if latest != [dict(object=oid, label=anchor["label"], license=inputs[3], latest=True,
                           sources=[{"local": f"{pack.name}/{anchor['object_path']}"}])]:
            raise ValueError("invalid technology binding in the root library")
        source = {"include": "library.source.jsonl", "sources": [{"local": HERE.as_posix()}]}
    checks = {"object": oid, "class": inputs[2], "sources": len(inputs[0])}
    if tools:
        _toa(library, "lay", "check", oid)
        events = _toa(library, "verify", "--types", ".")
        if not any(r.get("name") == oid and r.get("ok") for r in events):
            raise ValueError("TOA did not verify the expected technology")
        checks["verified"] = True
        checks["consumer"] = _check_consumer(source, oid, info["capabilities"]["layout"]["laylark_entry"], inputs)
    return checks


def check_pdk(pdk_dir: Path, run_tools: bool, verify_hashes: bool) -> dict:
    info = read_json(pdk_dir / "pdk.json")
    result: dict = {
        "id": pdk_dir.name,
        "schema": info.get("schema"),
        "pack_kind": info.get("pack_kind"),
        "ok": True,
        "errors": [],
        "warnings": [],
        "checks": {},
    }

    manifest_errors = validate_manifest(pdk_dir, info)
    if manifest_errors:
        result["ok"] = False
        result["errors"].extend(manifest_errors)
        return result

    is_stub = info["pack_kind"] == "stub"
    if is_stub:
        from scripts.stub import audit
        try:
            result["checks"]["interface"] = audit(pdk_dir.resolve())
        except (ValueError, KeyError, OSError, SyntaxError, TypeError) as exc:
            result["ok"] = False
            result["errors"].append(f"invalid client interface: {exc}")
            return result

    if "toa" in info:
        result["checks"]["toa"] = check_toa(pdk_dir, info, run_tools)
    elif any((pdk_dir / "toa").glob("lay_*")):
        raise ValueError("technology library present without a TOA binding")

    # Verify symbol catalog consistency
    cat = read_json(pdk_dir / "frontend" / "symbols" / "catalog.json")
    cells = cat.get("cells", [])
    pin_count = sum(len(c.get("pins", [])) for c in cells)
    if len(cells) != info["symbols"]["count"] or pin_count != info["symbols"]["pins"]:
        result["ok"] = False
        result["errors"].append(
            f"catalog mismatch: found {len(cells)} cells / {pin_count} pins vs "
            f"manifest {info['symbols']['count']} / {info['symbols']['pins']}"
        )
        return result

    # Verify devices.csv readability
    with (pdk_dir / "devices.csv").open("r", encoding="utf-8", newline="") as fh:
        dev_rows = list(csv.DictReader(fh))
    result["checks"]["manifest"] = {
        "ok": True,
        "devices_csv_rows": len(dev_rows),
        "symbols": len(cells),
        "pins": pin_count,
        "layouts": len(info["layouts"]),
    }

    caps = info["capabilities"]
    try:
        if caps["pex"].get("runner") == "pa-verify-pex":
            stack = read_json(_ensure_inside(pdk_dir, "verification/pex/stack.json"))
            if stack["schema"] != "plain-analog-pex-stack/1" or stack["pdk_id"] != info["id"]:
                raise ValueError("PEX stack version or pack mismatch")
            layers = {row["name"] for row in stack["layers"]}
            if not layers or len(layers) != len(stack["layers"]):
                raise ValueError("empty or duplicated RC layer")
            # A device contact may contribute series resistance at one routed end.
            non_rc = set(stack.get("non_rc_conductors", []))
            if non_rc & layers:
                raise ValueError("RC conductors cannot be non-RC endpoints")
            for row in stack["vias"]:
                ends = {row["lower"], row["upper"]}
                if not ends & layers or not ends <= layers | non_rc:
                    raise ValueError("invalid RC via endpoints")
            for row in stack["overlaps"]:
                if not {row["lower"], row["upper"]} <= layers:
                    raise ValueError("unknown RC conductor")
            result["checks"]["pex_stack"] = {"ok": True, "layers": len(layers), "vias": len(stack["vias"])}
        if "stdcells/catalog.json" in caps.get("stdcells", {}).get("entries", []):
            logic = pdk_dir / "stdcells"
            catalog = read_json(logic / "catalog.json")
            count = len(catalog["cells"])
            if catalog["pdk_id"] != info["id"] or count != caps["stdcells"]["cell_count"]:
                raise ValueError("standard-cell catalog mismatch")
            if not is_stub:
                for item in catalog["cells"].values():
                    _ensure_inside(logic, item["gds"])
                    for view in ("cdl", "lef"):
                        if view in item:
                            _ensure_inside(logic, item[view])
            result["checks"]["stdcells"] = {"ok": True, "cells": count}
            native = caps["stdcells"].get("native")
            if native and not is_stub:
                library = read_json(_ensure_inside(pdk_dir, native["catalog"]))
                if library["pdk_id"] != info["id"] or len(library["cells"]) != native["cell_count"]:
                    raise ValueError("native library inventory mismatch")
                if any(item["native_master"] not in library["cells"] for item in catalog["cells"].values()):
                    raise ValueError("unknown native master")
                if native["liberty"] != {k: (Path(native["catalog"]).parent / v["path"]).as_posix()
                                         for k, v in library["liberty"].items()}:
                    raise ValueError("native timing catalog mismatch")
                result["checks"]["stdcells"]["native_cells"] = len(library["cells"])
    except (KeyError, TypeError, RuntimeError, ValueError, OSError) as exc:
        result["ok"] = False
        result["errors"].append(f"invalid pack data: {exc}")
        return result

    # Verify SHA256SUMS
    if verify_hashes:
        sums_path = pdk_dir / "SHA256SUMS"
        recorded: dict[str, str] = {}
        for lineno, raw in enumerate(sums_path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            if "  " not in raw:
                result["ok"] = False
                result["errors"].append(f"SHA256SUMS:{lineno}: malformed line")
                return result
            digest, rel_str = raw.split("  ", 1)
            target = _ensure_inside(pdk_dir, rel_str)
            actual = sha256_file(target)
            if actual != digest:
                result["ok"] = False
                result["errors"].append(f"SHA256 mismatch for {rel_str}: expected {digest}, got {actual}")
                return result
            recorded[rel_str] = digest

        expected_files = {p.as_posix() for p in _pack_files_for_hashes(pdk_dir, info["pack_kind"])}
        missing_in_sums = sorted(expected_files - set(recorded))
        if missing_in_sums:
            result["ok"] = False
            result["errors"].append(f"files missing from SHA256SUMS: {missing_in_sums[:10]}")
            return result
        result["checks"]["hashes"] = {"ok": True, "files_verified": len(recorded)}

    # Run external tool verification (RNL, Laylark, KLayout DRC/LVS if configured)
    if run_tools:
        # 1. RNL checks
        rnl_bin = resolve_tool("rnl", "RNL_CLI")
        if not rnl_bin:
            result["ok"] = False
            result["errors"].append("rnl CLI not found (set RNL_CLI or install rnl on PATH)")
            return result
        sym_dir = pdk_dir / "frontend" / "symbols"
        placeholder = info.get("maturity") == "placeholder"
        if is_stub:
            files = [sym_dir / "symbols.rnl"]
            if "stdcells" in caps:
                files.append(pdk_dir / "stdcells/symbols.rnl")
        else:
            files = [sym_dir / "symbols.rnl", sym_dir / "example.sp"]
        if not is_stub and caps.get("stdcells", {}).get("status") == "ready":
            directories = ("", "native") if caps["stdcells"].get("native") else ("",)
            files.extend(pdk_dir / "stdcells" / directory / name
                         for directory in directories for name in ("symbols.rnl", "example.sp"))
        ver = info.get("verification", {})
        if placeholder:
            files.extend(_ensure_inside(pdk_dir, c["reference_netlist"]) for c in ver.get("lvs_cases", []))
        from scripts.rnl_support import rnl_args
        flags = rnl_args()
        for path in files:
            checked = run_cmd([rnl_bin, "check", path.name, *flags], path.parent)
            if re.search(rb"\b[1-9]\d* (?:warnings?|violations?|errors?)\b", checked.stdout + checked.stderr):
                raise RuntimeError(f"RNL diagnostics for {path.name}")
        result["checks"]["rnl"] = {"ok": True, "tool": Path(rnl_bin).name, "files": [p.relative_to(pdk_dir).as_posix() for p in files]}

        if "frontend/models/verify.py" in info["capabilities"]["models"]["entries"]:
            models = pdk_dir / "frontend/models"
            env = os.environ.copy()
            exe = resolve_tool("ngspice", "NGSPICE_CLI")
            if not exe:
                raise RuntimeError("ngspice not found (set NGSPICE_CLI)")
            env["NGSPICE_CLI"] = str(Path(exe).resolve())
            metrics = json.loads(run_cmd([sys.executable, "-B", "verify.py"], models, env=env).stdout)
            if set(metrics) != set(info["capabilities"]["models"]["corners"]):
                raise RuntimeError("missing model corner")
            result["checks"]["ngspice"] = {"ok": True, "corners": metrics}
        if placeholder and "frontend/callbacks/callback.py" in info["capabilities"]["callbacks"]["entries"] and info["capabilities"]["callbacks"]["status"] == "ready":
            cb = pdk_dir / "frontend/callbacks"
            for entry in cells:
                argv = [sys.executable, "-B", "callback.py", "solve", "--cell", entry["cell"]]
                if json.loads(run_cmd(argv, cb).stdout)["status"] != "ok":
                    raise RuntimeError(f"callback failed: {entry['cell']}")
            result["checks"]["callbacks"] = {"ok": True, "cells": len(cells)}

        if ("frontend/callbacks/vendor/parameters.tcl" in caps["callbacks"]["entries"]
                or caps["callbacks"].get("runner") == "python" and not placeholder):
            cb = pdk_dir / "frontend/callbacks"
            report = json.loads(run_cmd([sys.executable, "-B", "callback.py", "verify"], cb).stdout)
            if report["status"] != "ok":
                raise RuntimeError("native parameter verification failed")
            result["checks"]["callbacks"] = {"ok": True, **report["result"]}

        # 2. Laylark checks
        laylark_bin = resolve_tool("laylark", "LAYLARK_CLI")
        if not laylark_bin:
            result["ok"] = False
            result["errors"].append("laylark CLI not found (set LAYLARK_CLI or install laylark on PATH)")
            return result
        lay_work = pdk_dir / "backend" / "laylark"
        if is_stub:
            layout = caps["layout"]
            root = pdk_dir / layout["laylark_root"]
            run_cmd([laylark_bin, "check", layout["laylark_entry"]], root)
            result["checks"]["laylark"] = {"ok": True, "scope": "interface", "cases": []}
            return result
        lay_results = []
        for case, expected_n in info["layouts"].items():
            lay_results.append(check_laylark_case(laylark_bin, lay_work, case, expected_n, placeholder))
        result["checks"]["laylark"] = {"ok": True, "tool": Path(laylark_bin).name, "cases": lay_results}
        styles = pdk_dir / "backend/styles/viewer.styles.json"
        if placeholder and styles.is_file():
            with tempfile.TemporaryDirectory() as temp:
                args = [laylark_bin, "render", next(iter(info["layouts"])) + ".json", "--styles", str(styles),
                        "--width", "480", "-o", str(Path(temp) / "check.png")]
                run_cmd(args, lay_work)
            result["checks"]["viewer"] = {"ok": True}

        # 3. KLayout Python runner (if declared in pdk.json verification block)
        runner_rel = ver.get("klayout_runner")
        if runner_rel:
            runner_path = _ensure_inside(pdk_dir, runner_rel)
            try:
                import klayout.db  # noqa: F401
                has_klayout = True
            except ImportError:
                has_klayout = False
            if has_klayout:
                drc_out = []
                for dc in ver.get("drc_cases", []):
                    argv = [sys.executable, str(runner_path), "drc", "--gds", str(_ensure_inside(pdk_dir, dc["gds"])), "--json"]
                    if dc.get("top_cell"):
                        argv.extend(["--top", dc["top_cell"]])
                    proc = run_cmd(argv, pdk_dir)
                    drc_out.append(json.loads(proc.stdout.decode("utf-8")))
                lvs_out = []
                for lc in ver.get("lvs_cases", []):
                    argv = [
                        sys.executable,
                        str(runner_path),
                        "lvs",
                        "--gds",
                        str(_ensure_inside(pdk_dir, lc["gds"])),
                        "--top",
                        lc["top_cell"],
                        "--schematic",
                        str(_ensure_inside(pdk_dir, lc["reference_netlist"])),
                        "--subckt",
                        lc["reference_subckt"],
                        "--json",
                    ]
                    proc = run_cmd(argv, pdk_dir)
                    lvs_out.append(json.loads(proc.stdout.decode("utf-8")))
                if not all(row.get("ok") for row in drc_out + lvs_out):
                    raise RuntimeError("KLayout verification failed")
                result["checks"]["klayout"] = {"ok": True, "drc": drc_out, "lvs": lvs_out}
            else:
                raise RuntimeError("KLayout runner declared but Python klayout is unavailable")

    return result


def cmd_list(pdks: dict[str, Path], as_json: bool) -> int:
    rows = []
    for pdk_id, pdk_dir in sorted(pdks.items()):
        info = read_json(pdk_dir / "pdk.json")
        rows.append(
            {
                "id": pdk_id,
                "version": info.get("version"),
                "title": info.get("title"),
                "pack_kind": info.get("pack_kind"),
                "stack": info.get("process", {}).get("stack"),
                "maturity": info.get("maturity"),
                "license": info.get("license"),
                "symbols": info.get("symbols", {}).get("count"),
                "layouts": len(info.get("layouts", {})),
                "capabilities": {k: v["status"] for k, v in info.get("capabilities", {}).items()},
            }
        )
    if as_json:
        print(json.dumps({"schema": "plain-analog-pdk-list/1", "pdks": rows}, indent=2))
    else:
        for row in rows:
            caps = " ".join(f"{k}={v}" for k, v in row["capabilities"].items())
            print(f"{row['id']:<14} {row['pack_kind']:<8} {row['stack']:<6} {caps}")
    return 0


def cmd_show(pdks: dict[str, Path], pdk_id: str) -> int:
    print((pdks[pdk_id] / "pdk.json").read_text(encoding="utf-8"), end="")
    return 0


def cmd_device(pdks: dict[str, Path], pdk_id: str, cell_query: str, as_json: bool) -> int:
    pdk_dir = pdks[pdk_id]
    with (pdk_dir / "devices.csv").open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    q_low = cell_query.lower()
    match = None
    for row in rows:
        if row.get("cell", "").lower() == q_low:
            match = row
            break
    if match is None:
        for row in rows:
            if row.get("model", "").lower() == q_low or row.get("rnl_symbol", "").lower() == q_low:
                match = row
                break
    if match is None:
        msg = f"device '{cell_query}' not found in {pdk_id}/devices.csv"
        if as_json:
            print(json.dumps({"ok": False, "error": msg}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 1

    symbol_info = None
    cat_path = pdk_dir / "frontend" / "symbols" / "catalog.json"
    if cat_path.is_file():
        cat = read_json(cat_path)
        for item in cat.get("cells", []):
            if item.get("cell") == match.get("cell"):
                symbol_info = item
                break

    payload = {
        "schema": "plain-analog-pdk-device/1",
        "ok": True,
        "pdk": pdk_id,
        "device": match,
        "symbol_catalog": symbol_info,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        for k, v in match.items():
            print(f"{k}: {v}")
    return 0


def callback_summary(result: dict) -> dict | None:
    """Use the solved dimensions. Device multiplicity is separate from finger count."""
    raw = result.get("values", result.get("defaults", {}))
    derived = result.get("derived", {})
    if not {"w", "l", "nf"}.issubset(raw):
        return None
    nf = int(raw["nf"])
    if "w_finger_um" in derived:
        finger, total = derived["w_finger_um"], derived["w_total_um"]
    elif raw.get("class") == "mosfet":
        finger = float(raw["w"])
        total = round(finger * nf, 12)
    elif "defaults" in result:
        total = float(raw["w"])
        finger = total / nf
    else:
        return None
    return dict(w_finger_um=finger, w_total_um=total, l_um=float(raw["l"]), nf=nf)


def cmd_callback(directory: Path, args: argparse.Namespace) -> int:
    callback = directory / "frontend/callbacks/callback.py"
    try:
        if args.changes and args.operation != "solve":
            raise ValueError("--set requires solve")
        if any(not k or not v for k, _, v in (item.partition("=") for item in args.changes)):
            raise ValueError("expected --set KEY=VALUE")
        if not callback.is_file():
            raise ValueError("no packaged callback")
        cmd = [sys.executable, "-B", str(callback), args.operation, "--cell", args.cell]
        for pair in args.changes:
            cmd.extend(["--set", pair])
        proc = subprocess.run(cmd, cwd=callback.parent, capture_output=True)
        if not proc.stdout:
            raise ValueError(proc.stderr.decode("utf8", "replace").strip() or "callback returned no data")
        reply = json.loads(proc.stdout)
        if proc.returncode or reply.get("status") != "ok":
            raise ValueError(reply.get("error") or "callback failed")
        reply["summary"] = callback_summary(reply["result"])
    except (OSError, KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
        reply = dict(provider=args.id, operation=args.operation, status="error", error=str(exc))
    if args.json:
        print(json.dumps(reply, indent=2))
    elif reply["status"] == "ok":
        print(json.dumps(reply["result"], indent=2))
        if reply["summary"]:
            print(" ".join(f"{k}={v}" for k, v in reply["summary"].items()))
    else:
        print(reply["error"], file=sys.stderr)
    return int(reply["status"] != "ok")


def cmd_hashes(pdks: dict[str, Path], target_id: str | None, write: bool) -> int:
    targets = [target_id] if target_id else sorted(pdks)
    for pdk_id in targets:
        pdk_dir = pdks[pdk_id]
        info = read_json(pdk_dir / "pdk.json")
        lines = compute_sha256sums_lines(pdk_dir, info["pack_kind"])
        content = "\n".join(lines) + "\n"
        if write:
            (pdk_dir / "SHA256SUMS").write_bytes(content.encode("utf-8"))
            print(f"Wrote {pdk_id}/SHA256SUMS ({len(lines)} files)")
        else:
            print(f"=== {pdk_id} ({len(lines)} files) ===")
            print(content, end="")
    return 0


def _add_file_to_tar(tar: tarfile.TarFile, arcname: str, data: bytes, mode: int = 0o644) -> None:
    ti = tarfile.TarInfo(name=arcname)
    ti.size = len(data)
    ti.mtime = FIXED_TAR_MTIME
    ti.mode = mode
    ti.uid = 0
    ti.gid = 0
    ti.uname = ""
    ti.gname = ""
    tar.addfile(ti, io.BytesIO(data))


def _extract_models(stream, stage: Path, variant: str, overlay: dict) -> None:
    prefix = variant.rstrip("/") + "/"
    prefixes = tuple(f"{prefix}{sub}/" for sub in overlay["upstream_subpaths"])
    with tarfile.open(fileobj=stream, mode="r|") as tar:
        for member in tar:
            if not member.name.startswith(prefixes) or member.isdir():
                continue
            # Only write regular files within the selected model directories.
            parts = member.name[len(prefix):].split("/")
            if not member.isfile() or any(p in ("", ".", "..") or "\\" in p or ":" in p for p in parts):
                raise ValueError(f"Invalid model file in release: {member.name}")
            if not _include_model("/".join(parts), overlay):
                continue
            dest = stage.joinpath(*parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(member) as src, dest.open("xb") as out:
                shutil.copyfileobj(src, out)


def _include_model(name: str, overlay: dict) -> bool:
    if "include_files" in overlay and name not in overlay["include_files"]:
        return False
    return not any(name == prefix or name.startswith(prefix + "/")
                   for prefix in overlay.get("exclude_subpaths", []))


def _model_plan(pdk_dir: Path) -> tuple[dict, dict]:
    meta = read_json(pdk_dir / "upstream.json")
    provider = meta.get("archive") or meta["volare"]
    overlay, = meta["overlays"]
    if overlay["target_path"] != "frontend/models" or provider["variant"] != pdk_dir.name:
        raise ValueError("Model overlay does not match this adapter")
    if "archive" in meta and not (overlay.get("include_files") and overlay.get("tree_sha256")):
        raise ValueError("Archive providers require a file list and tree hash")
    for name in (overlay["upstream_subpaths"] + overlay["entries"] +
                 overlay.get("include_files", []) + [provider.get("prefix", provider["variant"])]):
        if any(part in ("", ".", "..") or "\\" in part or ":" in part for part in name.split("/")):
            raise ValueError(f"Invalid model path: {name}")
    return provider, overlay


def _model_files(root: Path, overlay: dict) -> dict[str, bytes]:
    """Accept a local variant or an installed pack. Select and verify the same tree for both."""
    target = overlay["target_path"]
    if (root / target).is_dir():
        root = root / target
    root = root.resolve()
    files = {}
    for sub in overlay["upstream_subpaths"]:
        folder = root / sub
        if not folder.is_dir() or root not in folder.resolve().parents:
            raise ValueError(f"Missing or invalid model directory: {sub}")
        for file in folder.rglob("*"):
            rel = file.relative_to(root).as_posix()
            if not _include_model(rel, overlay) or not file.is_file():
                continue
            if root not in file.resolve().parents or any(c in rel for c in "\\:\r\n"):
                raise ValueError(f"Invalid model file: {rel}")
            files[rel] = file.read_bytes()
    for entry in overlay["entries"]:
        if Path(entry).relative_to(target).as_posix() not in files:
            raise ValueError(f"Missing model entry: {entry}")
    # Same sorted UTF-8 format as SHA256SUMS, relative to the overlay root.
    if "tree_sha256" in overlay:
        digest = hashlib.sha256()
        for name in sorted(files):
            digest.update(f"{hashlib.sha256(files[name]).hexdigest()}  {name}\n".encode("utf8"))
        if digest.hexdigest() != overlay["tree_sha256"]:
            raise ValueError("Model tree SHA-256 mismatch. Use the pinned model version in upstream.json.")
    return {f"{target}/{name}": data for name, data in files.items()}


def _download_models(provider: dict, overlay: dict, stage: Path, cache: Path | None = None,
                     local_archive: Path | None = None) -> dict[str, bytes]:
    """Expand only verified assets. Cache names are pinned digests, independent of the variant."""
    from urllib.request import urlopen

    if provider.get("format") == "tar.gz":
        open_archive = gzip.open
    else:
        try:
            from compression.zstd import open as open_archive
        except ImportError:
            try:
                from zstandard import open as open_archive
            except ImportError as exc:
                raise RuntimeError("Use Python 3.14+ or install zstandard with python -m pip install zstandard") from exc

    if local_archive is not None and (len(provider["assets"]) != 1 or not local_archive.is_file()):
        raise ValueError("Use one existing local archive for a single-asset overlay")
    if cache is not None:
        cache.mkdir(parents=True, exist_ok=True)
    for asset in provider["assets"]:
        digest = asset["sha256"]
        if not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Invalid model archive SHA-256")
        archive = local_archive or (cache if cache is not None else stage.parent) / digest
        if not archive.is_file():
            print(f"Fetching {asset['url']}", file=sys.stderr)
            with tempfile.TemporaryDirectory(dir=archive.parent) as tmp:
                part = Path(tmp) / "asset.tar.zst"
                with urlopen(asset["url"], timeout=120) as src, part.open("wb") as out:
                    shutil.copyfileobj(src, out, length=1024 * 1024)
                if sha256_file(part) != digest:
                    raise ValueError(f"SHA-256 mismatch for {asset['url']}")
                part.replace(archive)
        elif sha256_file(archive) != digest:
            raise ValueError(f"Cached archive SHA-256 mismatch: {archive.name}")
        with open_archive(archive, "rb") as stream:
            _extract_models(stream, stage, provider.get("prefix", provider["variant"]), overlay)
    return _model_files(stage, overlay)


def fetch_models(pdk_dir: Path, local_archive: Path | None = None) -> Path:
    """Install a verified model subset without activating a global variant."""
    provider, overlay = _model_plan(pdk_dir)
    target = pdk_dir / overlay["target_path"]
    if target.exists():
        raise RuntimeError(f"{target} already exists. Move it aside before fetching a new overlay.")
    with tempfile.TemporaryDirectory(dir=pdk_dir.parent, prefix=".models-") as tmp:
        stage = Path(tmp) / "models"
        _download_models(provider, overlay, stage, local_archive=local_archive)
        stage.rename(target)
    return target


def _complete_models(pdk_dir: Path, info: dict, members: dict[str, bytes],
                     upstream_dir: Path | None, cache: Path | None, local_archive: Path | None = None) -> int:
    """Promote an adapter in memory. The source manifest and model directory stay untouched."""
    if info["pack_kind"] != "adapter" or info.get("upstream") != "upstream.json":
        raise ValueError("--with-models requires an adapter with an upstream.json model overlay")
    if cache and (cache.resolve() == pdk_dir.resolve() or pdk_dir.resolve() in cache.resolve().parents):
        raise ValueError("Use a model cache outside the source pack")
    provider, overlay = _model_plan(pdk_dir)
    local = pdk_dir / overlay["target_path"]
    if upstream_dir is not None:
        models = _model_files(upstream_dir, overlay)
    elif local_archive is None and cache is None and local.is_dir() and overlay.get("tree_sha256"):
        models = _model_files(local, overlay)
    else:
        with tempfile.TemporaryDirectory(prefix="pdk-models-") as tmp:
            models = _download_models(provider, overlay, Path(tmp) / "models", cache, local_archive)

    caps = info["capabilities"]
    description = overlay.get("purpose", "Device models")
    caps["models"].update(status="ready", entries=overlay["entries"],
                          notes=description + ". Included for offline simulation.")
    sim = caps.get("simulation", {})
    if sim.get("requires_osdi"):
        sim.update(status="ready", notes="The model overlay is complete. The simulator must supply the listed OSDI modules.")
    if sim.get("spinit"):
        if sim["spinit"] not in models:
            raise ValueError("Missing ngspice initialization file in model overlay")
        sim.update(status="ready", entries=[sim["spinit"]], notes="Included ngspice initialization file.")
    info["pack_kind"] = "complete"
    members.update(models)
    members["pdk.json"] = (json.dumps(info, indent=2, ensure_ascii=False) + "\n").encode("utf8")
    return len(models)


def write_archive(archive_path: Path, pdk_id: str, members: dict[str, bytes], *, exclusive=False):
    with archive_path.open("xb" if exclusive else "wb") as raw_fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_fh, mtime=FIXED_TAR_MTIME) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for rel_posix in sorted(members):
                    mode = 0o755 if rel_posix.endswith((".py", ".sh")) else 0o644
                    _add_file_to_tar(tar, f"{pdk_id}/{rel_posix}", members[rel_posix], mode=mode)


def cmd_pack(pdks: dict[str, Path], pdk_id: str, out_dir: Path, upstream_dir: Path | None,
             as_json: bool, *, with_models: bool = False, model_cache: Path | None = None, model_archive: Path | None = None) -> int:
    pdk_dir = pdks[pdk_id]
    info = read_json(pdk_dir / "pdk.json")
    if "toa" in info:
        check_toa(pdk_dir, info, tools=False)
    version = info["version"]
    out_dir.mkdir(parents=True, exist_ok=True)
    if info["pack_kind"] == "stub":
        from scripts.stub import audit
        audit(pdk_dir.resolve())
        if upstream_dir:
            raise ValueError("Stub packs cannot carry an upstream overlay")
    if upstream_dir is not None and info.get("upstream") and not with_models:
        # A locked archive provider uses the same verified file selection for
        # an extracted source directory, even with the legacy directory flag.
        with_models = "archive" in read_json(pdk_dir / info["upstream"])
    suffix = "complete" if with_models else ("full" if upstream_dir else info["pack_kind"])
    archive_name = f"{pdk_id}-{version}-{suffix}.tar.gz"
    archive_path = out_dir / archive_name
    sha_path = out_dir / f"{archive_name}.sha256"

    # Collect relative path -> bytes map cleanly
    members: dict[str, bytes] = {}
    for rel in _pack_files_for_hashes(pdk_dir, info["pack_kind"]):
        members[rel.as_posix()] = (pdk_dir / rel).read_bytes()

    # Optional upstream overlay for full release bundles
    overlaid_count = 0
    if with_models:
        overlaid_count = _complete_models(pdk_dir, info, members, upstream_dir, model_cache, model_archive)
    elif upstream_dir is not None:
        up_manifest_rel = info.get("upstream")
        if not up_manifest_rel:
            raise RuntimeError(f"{pdk_id} does not declare an upstream.json overlay manifest")
        up_manifest = read_json(pdk_dir / up_manifest_rel)
        for ov in up_manifest.get("overlays", []):
            target_base = Path(ov["target_path"])
            for sub in ov.get("upstream_subpaths", []):
                src_root = upstream_dir / sub
                if not src_root.exists():
                    # Also support an already-structured PDK directory where target_path/sub exists
                    alt_root = upstream_dir / target_base / sub
                    if alt_root.exists():
                        src_root = alt_root
                    else:
                        raise RuntimeError(f"upstream overlay path not found: {src_root}")
                for f in sorted(src_root.rglob("*")):
                    if not f.is_file():
                        continue
                    rel_dest = (target_base / sub / f.relative_to(src_root)).as_posix()
                    members[rel_dest] = f.read_bytes()
                    overlaid_count += 1

    # Recompute deterministic SHA256SUMS inside the packaged tarball
    sum_lines = [
        f"{hashlib.sha256(members[k]).hexdigest()}  {k}"
        for k in sorted(members)
    ]
    members["SHA256SUMS"] = ("\n".join(sum_lines) + "\n").encode("utf-8")

    write_archive(archive_path, pdk_id, members)

    archive_sha = sha256_file(archive_path)
    sha_path.write_bytes(f"{archive_sha}  {archive_name}\n".encode("utf-8"))

    payload = {
        "schema": "plain-analog-pdk-pack/1",
        "ok": True,
        "id": pdk_id,
        "version": version,
        "variant": suffix,
        "archive": str(archive_path),
        "sha256_file": str(sha_path),
        "sha256": archive_sha,
        "size_bytes": archive_path.stat().st_size,
        "file_count": len(members),
        "overlaid_upstream_files": overlaid_count,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Packed {archive_path} ({payload['size_bytes']} bytes, "
            f"{payload['file_count']} files) sha256={archive_sha[:16]}..."
        )
    return 0


def cmd_init(identifier: str, kind: str, parent: Path, as_json: bool) -> int:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", identifier) or identifier.endswith("."):
        raise SystemExit("Expected a single pack identifier starting with a letter or digit")
    dest = parent.resolve() / identifier
    if dest.exists():
        raise SystemExit(f"Refusing to overwrite {dest.name}")
    source = HERE / "_template"
    if source == dest or source in dest.parents:
        raise SystemExit("Choose a parent outside the template")
    dest.mkdir(parents=True)
    package = "pdk-" + re.sub(r"[._]", "-", identifier).lower()
    for original in source.rglob("*"):
        if not original.is_file() or original.name == "SHA256SUMS":
            continue
        rel = original.relative_to(source)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        text = original.read_text(encoding="utf8").replace("pdk-starter", package)
        text = text.replace('"starter"', json.dumps(identifier)).replace("starter PDK skeleton", identifier + " PDK skeleton")
        target.write_bytes(text.encode("utf8"))
    manifest = dest / "pdk.json"
    info = read_json(manifest)
    info["title"] = identifier + " " + kind + " development pack"
    info["pack_kind"] = "adapter" if kind == "adapter" else "complete"
    if kind == "adapter":
        # The adapter overlay stays outside the pack's hash inventory.
        tip = dest / "frontend/models/README.md"
        tip.replace(dest / "frontend/MODELS.md")
        info["upstream"] = "upstream.json"
        info["capabilities"]["models"]["entries"] = ["frontend/MODELS.md", "upstream.json"]
        (dest / "upstream.json").write_bytes(b'{"overlays": []}\n')
    manifest.write_bytes((json.dumps(info, indent=2) + "\n").encode())
    lines = compute_sha256sums_lines(dest, info["pack_kind"])
    (dest / "SHA256SUMS").write_bytes(("\n".join(lines) + "\n").encode())
    result = check_pdk(dest, run_tools=False, verify_hashes=True)
    if not result["ok"]:
        raise RuntimeError(result["errors"])
    print(json.dumps(result) if as_json else f"Created {dest} ({kind}, placeholder)")
    return 0


def main(argv: list[str] | None = None) -> int:
    pdks = discover_pdks()
    parser = argparse.ArgumentParser(description="PlainAnalog PDK pack manager (plain-analog-pdk/1).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available PDK packs")
    p_list.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", help="Print a PDK pack's pdk.json manifest")
    p_show.add_argument("id", choices=sorted(pdks))

    p_dev = sub.add_parser("device", help="Inspect a device entry from devices.csv and symbol catalog")
    p_dev.add_argument("id", choices=sorted(pdks))
    p_dev.add_argument("cell", help="Cell name, SPICE model name, or RNL symbol name")
    p_dev.add_argument("--json", action="store_true")

    p_cb = sub.add_parser("callback", help="Inspect or solve device parameters using the pack callback")
    p_cb.add_argument("id", choices=sorted(pdks))
    p_cb.add_argument("operation", choices=("info", "solve"))
    p_cb.add_argument("--cell", required=True)
    p_cb.add_argument("--set", dest="changes", action="append", default=[], metavar="KEY=VALUE")
    p_cb.add_argument("--json", action="store_true")

    p_toa = sub.add_parser("export-toa", help="Seal Laylark technologies and refresh source lists and hashes")
    p_toa.add_argument("id", nargs="?", help="One pack identifier (default: all bundled technologies)")
    p_toa.add_argument("--json", action="store_true")

    p_chk = sub.add_parser("check", help="Validate manifest, hashes, and optional tool checks")
    p_chk.add_argument("id", nargs="?", help="Pack identifier or local pack directory")
    p_chk.add_argument("--tools", action="store_true", help="Run TOA, RNL, Laylark full build+replay, and KLayout DRC/LVS")
    p_chk.add_argument("--hashes", action="store_true", help="Verify all files against SHA256SUMS")
    p_chk.add_argument("--json", action="store_true")

    p_fetch = sub.add_parser("fetch-models", help="Download the pinned model overlay into frontend/models")
    p_fetch.add_argument("id", choices=sorted(k for k,v in pdks.items() if (v/"upstream.json").is_file()))
    p_fetch.add_argument("--model-archive", type=Path)

    p_pack = sub.add_parser("pack", help="Build a reproducible release .tar.gz + .sha256")
    p_pack.add_argument("id", choices=sorted(pdks))
    p_pack.add_argument("--out", type=Path, default=HERE / "dist", help="Output directory for tarball and checksum")
    p_pack.add_argument("--with-models", action="store_true", help="Build an offline complete pack from an adapter")
    model_source = p_pack.add_mutually_exclusive_group()
    model_source.add_argument("--upstream-dir", type=Path, help="Local variant, model directory or installed pack")
    model_source.add_argument("--model-archive", type=Path, help="Local compressed asset matching the pinned digest")
    model_source.add_argument("--model-cache", type=Path, help="Cache verified compressed model archives by SHA-256")
    p_pack.add_argument("--json", action="store_true")

    p_hash = sub.add_parser("hashes", help="Compute or update SHA256SUMS for one or all packs")
    p_hash.add_argument("id", nargs="?", help="Pack identifier or local pack directory")
    p_hash.add_argument("--write", action="store_true", help="Write updated SHA256SUMS files")

    p_stub = sub.add_parser("export-stub", help="Export an interface-only client pack")
    p_stub.add_argument("id", help="Pack ID or source directory")
    p_stub.add_argument("--out", type=Path, required=True, help="Exact destination directory")
    p_stub.add_argument("--tar", type=Path, help="Optional new .tar.gz file")
    p_stub.add_argument("--json", action="store_true")

    p_init = sub.add_parser("init", help="Create a new placeholder pack under a parent directory")
    p_init.add_argument("id")
    p_init.add_argument("--kind", choices=("complete", "adapter", "synthetic"), required=True)
    p_init.add_argument("--out", type=Path, default=HERE)
    p_init.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "export-toa":
        if args.id and args.id not in pdks:
            parser.error("unknown pack")
        try:
            targets = [args.id] if args.id else sorted(pdks)
            results = [export_toa(pdks[key]) for key in targets]
            write_toa_index(pdks)
        except (OSError, ValueError, KeyError, SyntaxError, RuntimeError) as exc:
            if args.json:
                print(json.dumps({"ok": False, "error": str(exc)}))
                return 1
            parser.error(str(exc))
        if args.json:
            print(json.dumps({"ok": True, "results": results}, indent=2))
        else:
            for row in results:
                print(f"{row['id']}: {row['object']}  {row['entry']}:{row['class']}")
        return 0
    if args.cmd == "export-stub":
        from scripts.stub import export
        try:
            result = export(pdks.get(args.id, Path(args.id)), args.out, args.tar, sys.modules[__name__])
        except (OSError, ValueError, TypeError, KeyError, SyntaxError, RuntimeError) as exc:
            if args.json:
                print(json.dumps({"ok": False, "error": str(exc)}))
                return 1
            parser.error(str(exc))
        print(json.dumps(result, indent=2) if args.json else f"Exported {result['id']} to {args.out}")
        return 0
    if args.cmd == "init":
        return cmd_init(args.id, args.kind, args.out, args.json)
    if args.cmd in ("check", "hashes") and args.id and args.id not in pdks:
        directory = Path(args.id).resolve()
        if not (directory / "pdk.json").is_file():
            parser.error("no pdk.json at requested directory")
        args.id = directory.name
        pdks = {args.id: directory}


    if args.cmd == "list":
        return cmd_list(pdks, args.json)
    if args.cmd == "show":
        return cmd_show(pdks, args.id)
    if args.cmd == "callback":
        return cmd_callback(pdks[args.id], args)
    if args.cmd == "device":
        return cmd_device(pdks, args.id, args.cell, args.json)
    if args.cmd == "hashes":
        return cmd_hashes(pdks, args.id, args.write)
    if args.cmd == "fetch-models":
        try:
            print(f"Installed models in {fetch_models(pdks[args.id], args.model_archive)}")
        except (OSError, RuntimeError, ValueError, tarfile.TarError) as exc:
            parser.error(str(exc))
        return 0
    if args.cmd == "pack":
        if (args.model_cache or args.model_archive) and not args.with_models:
            parser.error("--model-cache and --model-archive require --with-models")
        try:
            return cmd_pack(pdks, args.id, args.out, args.upstream_dir, args.json,
                            with_models=args.with_models, model_cache=args.model_cache, model_archive=args.model_archive)
        except (OSError, RuntimeError, ValueError, tarfile.TarError) as exc:
            if args.json:
                print(json.dumps({"ok": False, "error": str(exc)}))
                return 1
            parser.error(str(exc))

    # cmd == "check"
    targets = [args.id] if args.id else sorted(pdks)
    results = []
    all_ok = True
    if not args.id and (HERE / ".gitattributes").exists():
        try:
            if (HERE / "library.source.jsonl").read_bytes() != _toa_index(pdks):
                raise ValueError("TOA index drift. Regenerate with pdk.py export-toa")
            if args.tools:
                _toa(HERE, "check", ".", "--types")
                _toa(HERE, "verify", "--types", "library.source.jsonl")
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            all_ok = False
            results.append({"id": "library", "ok": False, "errors": [str(exc)], "warnings": [], "checks": {}})
    for pdk_id in targets:
        try:
            res = check_pdk(pdks[pdk_id], run_tools=args.tools, verify_hashes=args.hashes)
        except Exception as exc:
            res = {"id": pdk_id, "ok": False, "errors": [str(exc)], "warnings": [], "checks": {}}
        if not res["ok"]:
            all_ok = False
        results.append(res)

    if args.json:
        print(json.dumps({"schema": "plain-analog-pdk-check/1", "ok": all_ok, "results": results}, indent=2))
    else:
        for r in results:
            status = "OK" if r["ok"] else "FAIL"
            m = r.get("checks", {}).get("manifest", {})
            print(
                f"{r['id']:<12} {status}  "
                f"symbols={m.get('symbols', '-')} layouts={m.get('layouts', '-')}"
            )
            for warn in r.get("warnings", []):
                print(f"  WARN: {warn}", file=sys.stderr)
            for err in r.get("errors", []):
                print(f"  ERROR: {err}", file=sys.stderr)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
