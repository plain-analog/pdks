# Portable logic

The 21 interface names in catalog.json are SPICE subcircuits, Verilog
modules, RNL symbols and Laylark `stdcell(part)` keys. The source library
has 84 masters. Use one set of native model definitions per simulation.
Do not include the full 84-master netlist alongside cells.sp.

Native calls use CDL order. The logical DFF uses the resettable primitive
with RESET_B tied high and Q_N internal. Its layout_variant contains the
matching Metal2 strap and two Via1 cuts. The unmodified split master stays
available for comparison. TAP uses sg13g2_fill_1 with real contacts to
both supply rails. TAP and FILL have no logic to compare. The logic test
measures 106 samples per corner including reset during a steady clock.
Regenerate the split source views with scripts/generate_stdcells.py
using --upstream PATH_TO_SOURCE_TREE and --pack PATH_TO_PACK.
