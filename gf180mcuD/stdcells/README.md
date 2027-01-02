# gf180mcuD portable logic

[Catalog](catalog.json) lists 21 interface names, ordered SPICE ports,
original master names, supply bindings, LEF pin access and view paths.
[Source records](sources.json) pin the upstream Apache-2.0 files.
This is the 7-track 5 V library. TAP maps to filltie. Use the 5 V device models and supply.

Load `stdcell` from [cells.lyk](cells.lyk) as in [main.lyk](main.lyk).
For example, `place(stdcell("INV_X1"))` references the original GDS.
The wrapper adds LEF-based accesses without painting extra geometry.
The placement box is the LEF size. Native rails and wells can overhang.
The RNL symbol and SPICE wrapper present VDD and VSS and tie body pins
to the corresponding supplies. Provide real well ties at layout level.

Use [cells.sp](cells.sp) with the models bundled in the complete pack
or fetched separately for a Git adapter.
The source CDL has separate body connections. A standalone master's
LVS requires the native pin order, appropriate substrate naming, model
names and length units. [cells.v](cells.v) provides functional logic only.
DFF and DFFR sample rising CLK, RESET_B is asynchronous active low, GATE
opens DLATCH high and MUX2 selects B when S is high.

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
laylark build --config eval-config.json --production --out-dir ../../gf180mcuD-logic --check --check-level full --fail-on violation,unchecked
~~~

Import tests compare the wrappers against the supplied geometry.
Production routing, well ties, simulation and rule closure depend on
the surrounding circuit. No timing library is included.

For a leaf-level physical comparison, use [inv-lvs.spi](inv-lvs.spi)
with the explicit names in the [pack guide](../README.md). This fixture
keeps the physical well topology separate from the circuit wrapper.

## Nominal model smoke test

Use the 5 V models with the typical section and `design.ngspice`.
W and L in `cells.sp` use explicit micrometre suffixes.

From the repository root use an open_pdks variant directory containing
`libs.tech/ngspice`. Load only one standard-cell library at a time.

~~~sh
python -B scripts/test_adapter_logic.py gf180mcuD <variant-root>
~~~
