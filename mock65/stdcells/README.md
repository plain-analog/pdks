# OpenSTD BWP12T for mixed-signal designs

Use the 21 portable names in [catalog.json](catalog.json) for individual
gates or the 82 original masters in [native/catalog.json](native/catalog.json)
for rows. Both use the same physical library and NMOS/PMOS netlists.
Cell sizes, drive and pin locations changed from the earlier teaching layout.
Re-place and re-route existing designs. Preserve old packs to reproduce them.

## Standalone gates

Load `stdcell` from [cells.lyk](cells.lyk) using [eval-config.json](eval-config.json).
For example, `place(stdcell("INV_X1"))` imports INVD1 and places a physical
TAPCELL on the right. Each of the 19 logic functions gets its own tap.
TAP and FILL map to TAPCELL and FILL1. Standalone GDS files in gds/ are
flat. The wrappers keep the LEF access shapes and add portable label aliases.
Label the actual external nets at the top of a multi-instance layout.

Use [cells.sp](cells.sp) with the parent pack's BSIM4 library.
The RNL package in [symbols.rnl](symbols.rnl) and [cells.v](cells.v)
keep the portable port order including VDD and VSS. DFF and DFFR sample
on a rising CLK. RESET_B asynchronously clears DFFR when low. DLATCH
is transparent while GATE is high. MUX2 selects B for S=1.

## Compact rows and timing

Load `native` from [native/cells.lyk](native/cells.lyk) as in
[native/main.lyk](native/main.lyk). Use `place(native("INVD1"))`.
The wrapper is BWP_INVD1 and the imported master is INVD1. These cells
are tapless. Abut TAPCELL in each connected well and substrate row and
route both supplies. Place by LEF SIZE and SITE. Power rails and wells
extend beyond the placement boundary. Use the registered LEF rectangles
rather than assuming a single access or a fixed routing layer.

Use [native/cells.sp](native/cells.sp) for explicit four-terminal MOS
and [native/symbols.rnl](native/symbols.rnl) for the native RNL package.
The upstream behavioral [Verilog](native/cells.v) omits power pins.
Use the native catalog's liberty table with native names. Its FF, TT and
SS files retain the upstream voltage and temperature conditions. There are
no SF or FS timing tables. These tables characterize the tapless masters
in the upstream flow. They do not include extra tap, load or routing
parasitics introduced by the portable wrapper or guarantee ngspice timing.

Run in this directory with fresh output directories.

~~~sh
python test_logic.py
rnl check example.sp
rnl check native/example.sp
laylark build --config eval-config.json --out-dir ../../portable-out --check --check-level full --fail-on violation,unchecked
laylark build --config native/eval-config.json --out-dir ../../native-out --check --check-level full --fail-on violation,unchecked
pa-verify drc --pdk .. --gds gds/INV_X1.gds --top INV_X1 --json
pa-verify lvs --pdk .. --gds gds/INV_X1.gds --top INV_X1 --schematic cells.sp --subckt INV_X1 --json
~~~

The transient smoke test exercises the portable functions at nominal
conditions. Native DRC and LVS tests use an abutting physical TAPCELL.
See the repository verification scripts for coverage. Teaching use only.
