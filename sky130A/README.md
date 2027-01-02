# `sky130A` — SkyWater 130 nm CMOS Open PDK

PlainAnalog **`plain-analog-pdk/1`** pack for the open-source SkyWater SKY130A
130 nm CMOS process (`5M` backend stack with local interconnect, high-resistance poly,
and MIM capacitors).

See [`devices.csv`](devices.csv) · [`pdk.json`](pdk.json) · [`ORIGIN.md`](ORIGIN.md) · [`upstream.json`](upstream.json) · [RNL Usage](frontend/symbols/README.md).

## Offline use (recommended)

Download [`sky130A-0.6.1-complete.tar.gz`](https://github.com/plain-analog/pdks/releases/download/v0.6.1/sky130A-0.6.1-complete.tar.gz)
and verify it against the [release checksums](https://github.com/plain-analog/pdks/releases/download/v0.6.1/SHA256SUMS).
The complete archive and tools offline bundles containing this version
include the pinned Apache-2.0 models. No model download is needed.
Install ngspice, RNL, Laylark and the pa-verify runtime separately if
you are using the standalone PDK archive.

~~~sh
tar -xzf sky130A-0.6.1-complete.tar.gz
cd sky130A
ngspice -b smoke.cir
~~~

The [inverter test](smoke.cir) uses the 1.8 V standard cell at the `tt`
corner. Expect `voh` and `recovered` near 1.8 V and `vol` near zero.
Use these directives with the working directory set to the extracted pack root.

~~~spice
.lib "frontend/models/libs.tech/ngspice/sky130.lib.spice" tt
~~~

## Local checks

Python 3.9+ with Tcl support runs 60 device callbacks without a display.
Install the Python Tk binding if your distribution separates it. Layout,
symbols, interconnect data and the selected cell library are local.
The Git adapter needs a model overlay for device simulation.

From the repository root run the following commands.

~~~sh
python pdk.py check sky130A --tools --hashes --json
python pdk.py callback sky130A solve --cell sky130_fd_pr__nfet_01v8 --set w=1 --set nf=2 --json
python sky130A/frontend/callbacks/callback.py verify
python scripts/verify_logic.py sky130A
python pdk.py pack sky130A --out dist
~~~

## Fetch simulation models

The Git checkout excludes the model files. Either extract the complete
release separately or run this command from the checkout on a connected
machine with [uv](https://docs.astral.sh/uv/).

~~~sh
uv run --no-project --with zstandard python -B pdk.py fetch-models sky130A
~~~

With Python 3.14+ or the Python zstandard package installed, the shorter
command is `python -B pdk.py fetch-models sky130A`. Both use the
[pinned Volare release](https://github.com/chipfoundry/volare/releases/tag/sky130-c6d73a35f524070e85faff4a6a9eef49553ebc2b)
directly. The helper downloads common.tar.zst and sky130_fd_pr.tar.zst (20.8 MB total),
checks each SHA-256 and streams just the listed model directories into
`sky130A/frontend/models/` (about 54.7 MB). It leaves any existing overlay
untouched. This avoids global variant switching and Windows file locks
(WinError 32) during `volare enable`.

In [upstream.json](upstream.json), `volare.commit` identifies the model
download. `provenance.open_pdks_commit` records the original adapter source
snapshot. Use the release URL or the helper for models.

~~~sh
python -B scripts/test_adapter_logic.py sky130A sky130A/frontend/models
python -B pdk.py pack sky130A --with-models --out dist --upstream-dir sky130A/frontend/models
~~~

In a complete pack or after the download, `capabilities.simulation.spinit` points to
`frontend/models/libs.tech/combined/spinit`. The project template loads
its `set ngbehavior=hsa` directive with the simulator initialization file.

## LVS input conventions

The project template can apply [the LVS map](verification/lvs/device_map.json)
to a copy of a simulation netlist. Use explicit **bare micrometre** numbers
for `w` and `l`, for example the following macro calls.

~~~spice
X1 y a gnd sub sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X2 y z sub sky130_fd_pr__res_xhigh_po_0p35 w=0.35 l=4
X3 z gnd sky130_fd_pr__cap_mim_m3_1 w=6 l=6
~~~

The 28 mappings cover nine four-terminal MOS models, fixed-width high
and extra-high poly resistors, generic poly and routing resistors, and
two rectangular MIM models. MOS width is the aggregate width for one
instance. Use explicit bulk terminals on four-terminal MOS and three-terminal
resistors. For MOS and resistors the map scales W and L to metres. The
MIM rules derive A in square metres and P in metres for the M3 or M4
extraction class. Expand arrays and resolve parameter expressions first.
The regression uses unit multiplicity. Verify other multiplicities separately.

Apply this map once. The template also recognizes primitive instance
prefixes, so feeding already scaled dimensions into this conversion would
scale them twice. Pass an existing primitive reference such as
`stdcells/inv-lvs.spi` directly to `pa-verify`. From the repository root,
test the macro conversion and the three layouts with the following command. For series resistors
represented as separate schematic instances, the test passes
`--var schematic_simplify=true` to mirror layout series reduction.

~~~sh
python -B scripts/test_sky130_lvs.py --template ../project-template
~~~

## Physical verification

From this pack directory with a Ruby-enabled headless `pa-verify` runtime,
use the native master for physical checks. Run the commands independently.
The first reports all enabled rules, including chip-level checks.

~~~sh
pa-verify drc --pdk . --gds stdcells/gds/sky130_fd_sc_hd__inv_1.gds --top sky130_fd_sc_hd__inv_1 --json
pa-verify lvs --pdk . --gds stdcells/gds/sky130_fd_sc_hd__inv_1.gds --top sky130_fd_sc_hd__inv_1 --schematic stdcells/inv-lvs.spi --var lvs_sub=VNB --json
pa-verify pex --pdk . --gds stdcells/gds/sky130_fd_sc_hd__inv_1.gds --mode rc --out ../sky130A-inv.sp --json
~~~

SKY130 uses `top_cell`. The default LVS substrate name is VSS. For this
standalone cell select VNB explicitly. The example expands primitive model
names and gives W and L in SI units with suffixes. The full-chip supply
connection belongs in the application schematic.

See [portable logic](stdcells/README.md) for 21 reusable interfaces and
[RC scope](verification/pex/README.md) for the interconnect model.
A ready capability denotes packaged inputs and an execution contract.
Sample passes do not qualify a design for tapeout.
