# IHP SG13G2

This adapter targets the public SG13G2 early-access process. Use it for
design experiments. It has no production qualification. The contribution
from lmm2024 in [PR 1](https://github.com/plain-analog/pdks/pull/1)
provides the technology, symbols, model integration and cell library.

## Install

For offline use extract the **ihp_sg13g2 complete** release archive.
The Git adapter includes the rule runtime, netlist interfaces and layout
examples. Simulation requires the pinned overlay. From the repository root
choose one of the following commands.

~~~sh
python -B pdk.py fetch-models ihp_sg13g2
python -B pdk.py pack ihp_sg13g2 --with-models --out dist
~~~

Both accept `--model-archive FILE` for the exact source tarball specified in
[upstream.json](upstream.json). Packaging also accepts `--upstream-dir DIR`
pointing to the extracted ihp-sg13g2 tree. Only the listed 32 model libraries
and the 84-master SPICE file are selected. Both archive and model tree have
pinned SHA-256 digests. A directory input is checked against the tree digest.
A plain `pack` produces the light adapter. The larger upstream QA tree stays
outside the install.

## Front end

Use RNL 0.4 package `pdk-ihp-sg13g2` version `0.2` from
[frontend/symbols](frontend/symbols/README.md). The 118 interfaces have
554 terminals. The [callback guide](frontend/callbacks/README.md) describes
the difference between model limits and supported layouts.

~~~sh
python -B pdk.py callback ihp_sg13g2 info --cell sg13_lv_nmos --json
python -B pdk.py callback ihp_sg13g2 solve --cell sg13_lv_nmos --set w=1.2 --set nf=2 --json
~~~

Set `NGSPICE_OSDI_DIR` to the ngspice 47 plugin directory containing
`psp103.osdi`, `psp103_nqs.osdi`, `r3_cmc.osdi` and `mosvar.osdi` for the
host OS and architecture. A simulator built with OSDI support can lack
these modules. They are tool dependencies and are not in the PDK archive.
If any are missing, simulation is unsupported on that installation.
Use X instances and the model corner files under
`frontend/models/libs.tech/ngspice/models`. The tests show the correct
per-family sections. Run the following from this pack directory.

~~~sh
python -B tests/analog_devices_smoke.py
python -B tests/ngspice_smoke.py --corner tt
python -B stdcells/test_logic.py
~~~

The first test checks 34 interface calls for each of three corner selections.
Some cells use fixed models. These are load and operating-point checks.
The [portable library](stdcells/README.md) tests logic levels and storage.

## Layout and verification

Mount `backend/laylark` as `pdk` or use the sealed object in `pdk.json`.
Load `@pdk/native/ihp_sg13g2.lyk`, class `IHP_SG13G2`.
The LV NMOS and PMOS take total width, length (micrometres) and finger
count. Adjacent fingers share diffusion. Route all repeated S and D accesses.
The inverter connects those accesses and the body ties. It labels
A, VDD, VSS and Y on Metal1 text. See the one-, two- and four-finger tests.

~~~sh
laylark build --config backend/laylark/inv2.json --out-dir out --production --check --check-level full
pa-verify drc --pdk . --gds out/layout.gds --top sg13_inv_x2 --json
pa-verify lvs --pdk . --gds out/layout.gds --top sg13_inv_x2 --schematic verification/samples/inv2.cdl --json
pa-verify pex --pdk . --gds out/layout.gds --top sg13_inv_x2 --schematic verification/samples/inv2.cdl --out out/rc.sp --mode rc --coupling --json
python -B tests/physical.py --logic
~~~

The physical regression needs Python KLayout, Laylark and pa-verify.
It checks four named ports, gate and body connections, device sizes,
deliberate opens and [annotated BEOL RC](verification/pex/README.md).
The other galleries illustrate interfaces and placement. The 34 named
wrappers include fixed QA layouts and generic templates. No full electrical
or mask equivalence is claimed for those galleries. The 43 official PyCell
modules remain external. Source compilation does not verify their geometry.

The optional `verification/run_complex_lvs.py --upstream DIR` evaluates
the separate upstream unit fixtures. It reports raw matches separately
from the documented dpantenna WELL reporting exception. These results
apply to the upstream layouts only.
