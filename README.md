# PlainAnalog PDK packs

Start with [mock180](mock180/README.md) for a self-contained, 1.8 V teaching
flow. The same five-transistor OTA netlist drives ngspice, RNL, Laylark
parameter checks and the layout comparison. The mock processes are
**placeholders only. Never use them for tapeout.**

## Offline installation (recommended)

All nine [v0.6.2 release packs](https://github.com/plain-analog/pdks/releases/tag/v0.6.2)
are **complete**. Download the `*-complete.tar.gz` asset for your process
and the release `SHA256SUMS`. Choose the release assets instead of GitHub's
automatic source archives. The [sky130A](https://github.com/plain-analog/pdks/releases/download/v0.6.2/sky130A-0.6.2-complete.tar.gz)
and [gf180mcuD](https://github.com/plain-analog/pdks/releases/download/v0.6.2/gf180mcuD-0.6.2-complete.tar.gz)
assets include the verified Apache-2.0 SPICE models in `frontend/models/`.
The [IHP SG13G2](https://github.com/plain-analog/pdks/releases/download/v0.6.2/ihp_sg13g2-0.6.2-complete.tar.gz) complete package includes models
and the KLayout rule runtime. Simulation also requires four compatible
OSDI modules. Check the simulator installation before going offline.
The packs require no network access after extraction.

A PDK archive contains data and tests. Bring the tools separately or choose
a [PlainAnalog tools offline bundle](https://github.com/plain-analog/tools/releases)
with the matching PDK packs and verification engine. Copy
`pdk.py` from this version of the checkout for the optional manager checks.

For example, in a fresh directory with the selected archive, checksums
and manager, run the following commands. On Windows, use `Get-FileHash`
to compare the archive with its row in `SHA256SUMS`.

~~~sh
sha256sum --ignore-missing -c SHA256SUMS
tar -xzf sky130A-0.6.2-complete.tar.gz
python -B pdk.py check ./sky130A --hashes --json
cd sky130A
ngspice -b smoke.cir
~~~

Each pack has a second `SHA256SUMS` covering its files. The same procedure
works with gf180mcuD. Use the named adapter's README for model sections,
power supplies and physical checks.

## RNL symbols

The nine packs share RNL 0.4 symbols for ordinary devices and logic.
Keep the normal PDK import. Each model selector preserves the original
terminal order and maps it onto the standard drawing. Local definitions
cover physical cells and device interfaces without a matching symbol.
See [symbol selection and migration](docs/RNL_SYMBOLS.md).

For Core 0.7.0 and 0.7.1, use `--path rnl-compat/0.4` from this checkout.
The [pinned upstream files](rnl-compat/README.md) supply the newer RNL
0.4 symbols. The pack manager includes them automatically in tool checks.

## Quick start

The manager runs on Python 3.9+ with the standard library. Full verification
also needs RNL Core 0.7 with RNL 0.4, Laylark 0.2 with placeholder and
non-rendered pin support, ngspice (tested with 47), and the Python
`klayout` package. Put the tools on PATH or set RNL_CLI, LAYLARK_CLI and
NGSPICE_CLI to their executables. A fresh Python environment can install
the headless dependency with `python -m pip install klayout`.

~~~sh
python pdk.py list --json
python pdk.py show mock180
python pdk.py device mock180 nch --json
python pdk.py check mock180 --tools --hashes --json
python mock180/frontend/models/verify.py
python mock180/verification/run_klayout.py --self-test
python pdk.py pack mock180 --out dist
~~~

To reproduce the OTA, use a fresh output directory. All commands below
run from the repository root.

~~~sh
rnl check mock180/backend/laylark/app/ota.spi
laylark build --config mock180/backend/laylark/ota.json --out-dir out/ota --check --check-level full --fail-on violation,unchecked
laylark assert out/ota/layout.gds out/ota/check-evidence.json --check-level full --fail-on violation,unchecked
python mock180/verification/run_klayout.py drc --gds out/ota/layout.gds --top ota --json
python mock180/verification/run_klayout.py lvs --gds out/ota/layout.gds --top ota --schematic mock180/backend/laylark/app/ota.spi --subckt ota --json
~~~

## Catalog

The six [OpenPDK](https://github.com/ted-team/openpdk) packs each ship
eight devices, 17 drawing layers, four metals, a 1 nm DBU, five simulation
corners and three layout suites. The node names identify teaching examples.
The table shows the **Git checkout**. To keep the repository small,
Git excludes large adapter model overlays. The mock models are included. Clone users can extract a complete
release in a separate directory or fetch the pinned models into the
ignored directories on a connected machine.

~~~sh
uv run --no-project --with zstandard python -B pdk.py fetch-models sky130A
uv run --no-project --with zstandard python -B pdk.py fetch-models gf180mcuD
python -B pdk.py fetch-models ihp_sg13g2
~~~

| Pack | Git kind | Nominal VDD | Grid | Scope |
| --- | --- | --- | --- | --- |
| [mock180](mock180/README.md) | complete | 1.8 V | 5 nm | Primary reference |
| [mock130](mock130/README.md) | complete | 1.2 V | 5 nm | Synthetic |
| [mock90](mock90/README.md) | complete | 1.2 V | 5 nm | Synthetic |
| [mock65](mock65/README.md) | complete | 1.2 V | 5 nm | Synthetic |
| [mock40](mock40/README.md) | complete | 1.1 V | 5 nm | Synthetic |
| [mock28](mock28/README.md) | complete | 0.9 V | 1 nm | Synthetic |
| [sky130A](sky130A/README.md) | adapter | See manifest | 5 nm | 76 symbols, six layout suites |
| [gf180mcuD](gf180mcuD/README.md) | adapter | See manifest | 5 nm | 73 symbols, six layout suites |
| [ihp_sg13g2](ihp_sg13g2/README.md) | adapter | 1.2 V | 5 nm | 118 symbols, contacted LV inverters, 21 portable cells |

### Reference interfaces

- Load `.lib "mock180/frontend/models/models.lib" tt` from the repository root.
  Sections are tt, ss, ff, sf and fs. Models are nch, pch, nch_lvt, pch_lvt, nch_hvt,
  pch_hvt, rpoly and mom. Load one pack at a time.
  All six mocks now use the synthetic OpenPDK BSIM4.8.1 MOS cards.
  Re-run old bias, gain and noise baselines after migration. The bundled
  [Spectre library](mock180/frontend/models/spectre/toplevel.scs) includes
  an additional native Monte Carlo section. See [model and placement
  changes](docs/OPENPDK_MIGRATION.md) before upgrading a design.
- [RNL package](mock180/frontend/symbols/symbols.rnl) `pdk-mock180`, version
  0.1, binds `nch` to `$NMOS_4TERM` in D/G/S/B order. The [device table](mock180/devices.csv)
  gives exact names, terminal order and callback keys.
- Mount [tech](mock180/backend/laylark/tech) as a placeholder root. Load
  `@pdk/tech.lyk` and bind `Tech`. Dimensions are in micrometres.
  The native MOS methods take **total** width. See the [pack guide](mock180/README.md)
  for SPICE conversion, passive dimensions and connection conventions.
- The mock suites include main (gallery), ota, rc and a
  [routed four-finger MOS](mock180/backend/laylark/app/mf.lyk).
  For a physical multi-finger MOS use the callback's `spice_nf_um`
  with total width and `nf`. See the [matching schematic](mock180/backend/laylark/app/mf.spi)
  and [LVS scope](mock180/verification/lvs/README.md). The headless checks
  cover a teaching subset and have no signoff qualification.

## Native callbacks and verification

IHP uses Python callbacks. Its complete archive includes the 32 pinned
ngspice libraries and 84 native cell models. Build with
`python -B pdk.py pack ihp_sg13g2 --with-models --out dist` or add
`--model-archive PATH_TO_PINNED_TARBALL` for an offline build. See the
[IHP pack guide](ihp_sg13g2/README.md) for layout scope, unit conventions
and the simulator plugin check.

SKY130A and GF180MCU D include the open parameter procedures and use the Tcl
interpreter in Python's `tkinter` without creating a window. Install
`python3-tk` where packaged separately. No layout engine is needed for
parameter editing. See [SKY130A](sky130A/README.md) and
[GF180MCU D](gf180mcuD/README.md) for native deck invocations and
SPICE preparation.

Each manifest declares a `pa-verify` runner. Teaching DRC/LVS uses Python
and KLayout. Open adapters use the headless Ruby engine with DRC/LVS
support. All nine packs supply a 2.5D RC stack. Use the matching tools
distribution with PEX support. The RC tables omit device parasitics and
the extraction estimates require circuit-level review.

~~~sh
python pdk.py callback sky130A solve --cell sky130_fd_pr__nfet_01v8 --set w=1 --set nf=2 --json
pa-verify pex --pdk mock180 --gds mock180/backend/samples/ota.gds --top ota --mode rc --out out/post.sp --json
~~~

## Mixed-signal logic

Every pack has 21 portable interfaces under `stdcells/`. Use
[catalog.json](mock180/stdcells/catalog.json) for the ordered pins and
GDS master. Start with [an example row](mock180/stdcells/README.md).
For circuit simulation include one pack's `cells.sp` and the matching
device models. For placement load `stdcell` from `cells.lyk`. Select
one library at a time to avoid collisions between portable names.
Functional Verilog for these portable names has no timing annotation.

The six mocks also ship the full [OpenSTD](https://github.com/ted-team/OpenSTD)
BWP12T library under [stdcells/native](mock180/stdcells/native). Its 82 native
cells include the implementations of the 21 portable aliases. For compact
rows use the native LEF, GDS, CDL, RNL, Laylark, Verilog and three Liberty
corners together. Standalone portable gates add their own body contacts.
Native rows require TAPCELL. Existing placements must be revisited.

~~~sh
python -B scripts/verify_logic.py
python -B scripts/verify_logic.py mock180 --pa-verify <path-to-pa-verify>
python -B scripts/test_pex.py --pa-verify <path-to-pa-verify>
python -B scripts/test_openstd.py
~~~

The first command builds and replays all cell assertions, compares the
generated masks with the reference GDS, and checks pin and RNL coverage.
It runs transistor-level truth vectors and per-cell DRC/LVS on teaching
packs. The second routes physical checks through the installed CLI.
The third checks MOM leads, resistor nets, MIM plate isolation and all
21 mock180 standard-cell RC estimates, plus same-layer and interlayer
coupling on every mock. The last command verifies native masks and pin
access, DRC and tapped LVS, then exercises portable transistor netlists at
the three Liberty conditions. For adapter simulation,
use `python -B scripts/test_adapter_logic.py ID VARIANT_ROOT` with the
matching open_pdks model installation. To exercise an extracted release, use
`python -B scripts/test_adapter_logic.py sky130A --unpacked PATH_TO_SKY130A`.
This checks the shipped inverter and 19 logic functions. These suites run separately from
`pdk.py check --tools`.

Rebuild teaching packs with `python -B scripts/generate_openpdk_mocks.py`.
For the SKY130A and GF180MCU D adapters, download the commit tarball named in its
`stdcells/sources.json` from the upstream repository. Run
`python -B scripts/import_logic.py ID ARCHIVE` then review and update
the pack hashes. Keep the native cell names and supply mappings intact.

## Bind a layout to a sealed technology

The checkout and all nine complete packs include
sealed TOA 0.3 Laylark technology objects. Read
`toa.laylark_tech` in the chosen `pdk.json` to pin a technology. The
[aggregate index](library.source.jsonl) lists the recommended objects
for all nine processes. Each pack declares its object directory in
`toa.object_path` relative to the pack root. Its publication sidecar
uses the public Git address. Local discovery uses the root index or an
explicit workspace object row.

| Process | Laylark import | Concrete class |
| --- | --- | --- |
| All six teaching packs | `@pdk/tech.lyk` | `Tech` |
| sky130A | `@pdk/native/sky130a.lyk` | `Sky130A` |
| gf180mcuD | `@pdk/native/gf180mcud.lyk` | `Gf180McuD` |

For example, put the following `workspace.source.jsonl` in a design
workspace **outside the library tree** next to the `pdks` checkout.
TOA ignores workspace lists inside a library. Use forward slashes.

```jsonl
{"toa":"source/2"}
{"include":"library.source.jsonl","sources":[{"local":"../pdks"}]}
```

For a standalone archive, use an object row instead of the include.
For example, if the workspace is next to the extracted mock180 directory,
the following list works offline without a repository checkout.

```jsonl
{"toa":"source/2"}
{"object":"lay_d9a871c2c6b700746f41b89b8e07bf884bcaf3aa","sources":[{"local":"../mock180/toa/lay_d9a871c2c6b700746f41b89b8e07bf884bcaf3aa"}]}
```

For a mock180 design, declare the same object under `dependencies.toa`
in the design's `toa.yaml` and bind the `pdk` slot in its `lay.yaml`.
The following fragment shows the binding and the two technology nodes.
Keep the design's own cells and entries.

```yaml
kind: laylark
language: laylark_0_2
uses: {pdk: lay_d9a871c2c6b700746f41b89b8e07bf884bcaf3aa}
techmap:
  Devices: {abstract: true, source: {object: lay_d9a871c2c6b700746f41b89b8e07bf884bcaf3aa, path: devices.lyk}, bases: [BaseTech]}
  Tech: {abstract: false, source: {object: lay_d9a871c2c6b700746f41b89b8e07bf884bcaf3aa, path: tech.lyk}, bases: [Devices]}
```

Keep `load("@pdk/tech.lyk", "Tech")` in the design. Run the following
from the design workspace, substituting the design's object ID and entry.

```sh
toa --offline lay assemble DESIGN_ID --entry main.lyk:main --require-locked-inputs -o assembled
laylark check --config assembled/eval-config.json --deep
laylark build --config assembled/eval-config.json --out-dir build --check --check-level full --fail-on violation,unchecked
```

The hash binding works without a manual mount. Existing external mounts
still use the original `capabilities.layout.laylark_root` and
`laylark_entry`. Teaching technologies remain placeholders in both modes.

### Regenerate and verify

Maintain technology sources under `backend/laylark/` or regenerate the
teaching files with their shared generator. Never edit a sealed directory.
The exporter copies the entry module, sibling Laylark sources and viewer
styles byte for byte. It leaves out applications, evaluation configs,
test bindings and sample layouts. Use Git, TOA 0.3.3 and Laylark 0.2.2
for the following checks. The full pack suite also needs RNL and KLayout.

```sh
python -B pdk.py export-toa mock180
python -B pdk.py export-toa --json
python -B pdk.py check --tools --hashes --json
toa --offline --no-workspace verify --types library.source.jsonl
toa --offline --no-workspace check . --types
```

The first command updates one pack. The second seals all packs. Each
updates the root index, manifest anchors and checksums. Previous
objects remain available to consumers pinned to older hashes.
`check` compares the current sealed files and Git tree ID against the
canonical sources. With `--tools` it also verifies types, seals a small
NMOS design, resolves it through the workspace include, and runs deep
checking, full build and assertion replay.

Run the repository-wide checks in a clean checkout. The repository
is one TOA library with a single root `.gitattributes` and a single
`library.source.jsonl`. Individual pack directories hold sealed objects
and sidecars. When checking a standalone pack, the manager reads its
object path directly and does not need an index or a network connection.

## Export a client stub

Run the exporter on the machine that holds the complete pack. Give it a
pack ID or a pack directory and an empty destination outside that pack.

~~~sh
python -B pdk.py export-stub mock180 --out out/mock180-stub --tar out/mock180-stub.tar.gz --json
python -B pdk.py check out/mock180-stub --tools --hashes --json
python -B scripts/test_stub.py
~~~

The optional archive uses the PDK ID as its top directory. The stub retains
the original ID and version, declares `pack_kind: stub` and requires
`maturity: placeholder`. Keep it separate from installed physical packs.
Use the same `@pdk` slot on both sides. Read the relative root and entry
from `capabilities.layout` in each manifest. For example, a client can run

~~~sh
toa --offline --no-workspace verify --types --rnl-path out/mock180-stub/frontend/symbols --mount pdk=out/mock180-stub/backend/laylark/stub PATH_TO_OBJECT
~~~

Replace `PATH_TO_OBJECT` with the layout object path. Mark that root as
`placeholder` in the assembled evaluation config before invoking Laylark.
Never promote a client stub based on a project's requested maturity.

The exporter reads declarations without running source callbacks or layout
generators. It mirrors the entry path, checks inherited method signatures
and layer names, substitutes synthetic defaults and virtual layers, and
compares the result with the source interface. The API digest covers the
contract, including required and keyword-only arguments. The client can
check the digest and file inventory without access to the original.
The packed symbol view preserves drawing coordinates and terminal order.
The optional standard-cell view contains portable logic interfaces and
functional Verilog. Only explicit numeric W/L bounds in micrometres and
finger-count bounds in the device table are eligible for export.

Review the exported names, interfaces and symbol drawings before sharing.
The stub intentionally discloses these fields. A hash alone cannot authorize
a client or attest that the remote pack is genuine. Bind jobs to an approved
server pack revision. Keep source models, callbacks, real layout evaluation,
rule decks, mapping, extraction, detailed diagnostics and derived files on
the server. Only release approved summaries and opaque job references.

Ordinary `laylark check` checks imports. Placeholder pins are illustrative.
Designs that inspect physical regions, routing rules or exact pin shapes may
fail `--deep` locally. Reassemble with the real mount and run full checks
on the server. The exporter targets the declarative Laylark and RNL subsets
used by these packs. Unsupported syntax or a layer collision aborts export.

## Package models for offline use

~~~sh
uv run --no-project --with zstandard python -B pdk.py pack sky130A --with-models --model-cache dist/cache --out dist
python -B pdk.py pack gf180mcuD --with-models --upstream-dir gf180mcuD/frontend/models --out dist
~~~

The first command verifies the compressed archives before extraction
and caches them by SHA-256. A complete cache also works offline.
Without a cache argument, `--with-models` uses an existing verified
`frontend/models/` tree or downloads the pinned archives. The second
command requires only a local model tree. Both paths verify the selected
files against the model tree digest in `upstream.json`. Packaging changes
the manifest and checksums inside the archive only. Plain `pack` on a
Git adapter still builds a model-free adapter without network access.

## Build and convert

- [Engineer guide](docs/HOW_TO_BUILD_A_PDK.md)
- [Agent procedure](docs/CONVERT_PDK_FOR_AGENTS.md)
- [Starter](_template/README.md) and [manifest schema](schemas/pdk-v1.schema.json)

~~~sh
python pdk.py init lab180 --kind synthetic --out out
python pdk.py check out/lab180 --tools --hashes --json
python -B scripts/test_starter.py
python pdk.py check --tools --hashes --json
~~~

`check --tools` runs shipped code. Review unfamiliar packs first. For the
mock packs this runs all simulation corners, default callbacks, RNL checks,
full Laylark builds and replays, sample comparison, style rendering and
KLayout verification. It separately expects production mode to reject mock
roots. A complete directory can still have partial verification coverage.
For adapters, a successful check covers only declared local tests.

Keep restricted inputs and generated private bindings outside public
repositories. The repository code and teaching packs are MIT licensed.
See [third-party notices](THIRD-PARTY-LICENSES.txt) and individual pack
licenses for OpenPDK attribution and the adapter licenses.
