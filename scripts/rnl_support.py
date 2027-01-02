"""Resolve the standard-library search path for pre-refresh RNL runtimes."""
import os
from pathlib import Path


def rnl_args():
    override = os.environ.get("RNL_STD_PATH")
    if override:
        return ["--path", str(Path(override).resolve())]
    bundled = Path(__file__).resolve().parents[1] / "rnl-compat" / "0.4"
    return ["--path", str(bundled)] if bundled.is_dir() else []
