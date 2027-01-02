# Portable logic

The 21 interface names in catalog.json are SPICE subcircuits, Verilog
modules, RNL model selectors and Laylark `stdcell(part)` keys. The source library
has 84 masters. Use one set of native model definitions per simulation.
Do not include the full 84-master netlist alongside cells.sp.

Native calls use CDL order. The logical DFF uses the resettable primitive
with RESET_B tied high and Q_N internal. Its layout_variant contains the
matching Metal2 strap and two Via1 cuts. The unmodified split master stays
available for comparison. TAP uses sg13g2_fill_1 with real contacts to
both supply rails. TAP and FILL have no logic to compare. The logic test
measures 106 samples per corner including reset during a steady clock.

The catalog lists the drawing in `resolved_symbol` and its source in
`symbol_package`. Each `symbol_terminals` entry maps the corresponding
`ports` entry to a drawing pin. The 19 logic functions use
`rnl-std-logic` 0.4 with explicit supplies. Labels include the cell name
so that drive variants such as INV_X1 and INV_X4 remain distinct.
TAP and FILL keep local symbols.

Run the example from this directory. The path below points to the
repository's compatibility copy of the RNL 0.4 standard library.
Standalone packs omit that copy. Use the equivalent standard library
directory or omit `--path` if your RNL already has these symbols.

~~~sh
rnl check example.sp --path ../../rnl-compat/0.4
~~~

To regenerate the split source views, run the generator from the root
of the PDK repository. It shares the symbol generator in `scripts/logic.py`.

~~~sh
python ihp_sg13g2/scripts/generate_stdcells.py --upstream PATH_TO_SOURCE_TREE --pack ihp_sg13g2
~~~
