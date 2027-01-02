"""Resolve the standard-library search path for pre-refresh RNL runtimes."""
import os
from pathlib import Path


def rnl_args():
    override = os.environ.get("RNL_STD_PATH")
    if override:
        return ["--path", str(Path(override).resolve())]
    bundled = Path(__file__).resolve().parents[1] / "rnl-compat" / "0.4"
    return ["--path", str(bundled)] if bundled.is_dir() else []


def mos_bulk_rules(cells):
    """Override only the drawing of four-terminal D/G/S/B standard devices."""
    rails = {"NMOS": "n", "DEPLETION_NMOS": "n", "NDMOS": "n", "PMOS": "p", "PDMOS": "p"}
    rules = []
    for cell in cells:
        symbol = cell.get("resolved_symbol", "")
        if cell.get("symbol_package") != "rnl-std-semiconductors" or not symbol.endswith("_4TERM"):
            continue
        compact = symbol.removesuffix("_4TERM")
        if compact not in rails or cell["symbol_terminals"] != ["d", "g", "s", "b"]:
            continue
        for model in cell.get("selectors", [cell["model"]]):
            rules.append(
                f'  %pdk_bulk_{rails[compact]} @SELECT-TERMINAL(model="{model}", terminal=4, recursive=true)'
                ' => @SELECT-INSTANCE(terminals=4, recursive=true)'
                f' => @SET-SYMBOL(terminals=["d", "g", "s"]) ${compact};')
    if not rules:
        return []
    # Copy the sets locally. Recognizing conventional rails must not modify other rules.
    return [
        "",
        "  %pdk_bulk_n = $GROUND_NET_SET @UNION;",
        '  # @SELECT-NET(name="vss", recursive=true) => @ADD-TO %pdk_bulk_n;',
        '  # @SELECT-NET(name="VSS", recursive=true) => @ADD-TO %pdk_bulk_n;',
        "  %pdk_bulk_p = $SUPPLY_NET_SET @UNION;",
        '  # @SELECT-NET(name="vdd", recursive=true) => @ADD-TO %pdk_bulk_p;',
        '  # @SELECT-NET(name="VDD", recursive=true) => @ADD-TO %pdk_bulk_p;',
        *rules,
    ]
