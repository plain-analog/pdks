# Build a PlainAnalog PDK

A pack is a portable directory. Its manifest declares the files and tools
needed to use each capability. A pack can wrap a dependency installed
elsewhere. Decide what may be distributed before collecting files.

## 1. Start with a new directory

~~~sh
python pdk.py init lab180 --kind synthetic --out out
python pdk.py check out/lab180 --tools --hashes --json
~~~

The output is `out/lab180/`. Without --out, the parent is the repository
root. Existing destinations are never overwritten. For a private project
choose a local **non-repository** parent instead. See the
[agent procedure](CONVERT_PDK_FOR_AGENTS.md) for parameterized commands.

The [v1 schema](../schemas/pdk-v1.schema.json) has two delivery kinds.
Complete packs carry their inputs. Adapters declare missing external
inputs. The synthetic starter selects complete and retains
`maturity: placeholder`. Each starter begins as a placeholder with a
working strip and symbol, so its first check exercises the loader and
toolchain. Planned capabilities do not run. JSON has no comment syntax.
The [starter manifest](../_template/pdk.json) uses description and notes
as editable instructions.

| Path | Responsibility |
| --- | --- |
| pdk.json | ID matching the folder, version, scope, licenses, units, symbols and test counts |
| ORIGIN.md, license files | Revisions, attribution, modifications and distribution scope |
| devices.csv | Stable crosswalk between cell, model, terminal order, callback and PCell |
| frontend/models | Corner libraries and deterministic simulation benches |
| frontend/callbacks | Parameter validation, derived values and explicit exceptions |
| frontend/symbols | RNL package, ordered pin catalog and instance fixture |
| backend/laylark | Root configuration, technology, layout generators and example entrypoints |
| backend/styles, backend/samples | Viewer styles and checked GDS examples |
| verification | Rule decks or runners, test references, coverage and omissions |
| SHA256SUMS | Inventory of distributable inputs and samples |

## 2. Build a synthetic process

Use [mock180](../mock180/README.md) as a complete example. The same
[generator](../scripts/generate_openpdk_mocks.py) builds all six packs.
Use the checked-in inputs in [scripts/openpdk](../scripts/openpdk) together
with the pack's pinned Spectre and native standard-cell files to regenerate
offline with Python, klayout.db, Laylark and TOA. See the
[OpenPDK migration guide](OPENPDK_MIGRATION.md) for clean source imports. The generator rewrites
managed files. Edit shared inputs first and use a clean working copy.

~~~sh
python -B scripts/generate_openpdk_mocks.py mock180
python -B scripts/generate_openpdk_mocks.py
python pdk.py check --tools --hashes --json
~~~

1. Record the source revision, drawing pairs, DBU, manufacturing grid,
   minimum dimensions and via enclosures. The shared node data retains
   the public rule tables. The drawing style was converted from the
   common display packets. Keep the upstream MIT notice with every copy.
2. Define SPICE terminal order and models. The example preserves
   BSIM4 MOS cards across tt, ss, ff, sf and fs, then translates the native
   resistor and MOM equations into geometric R and C cards. Test the DC bias, low-frequency gain, transient response,
   relative low/high threshold drive and divider voltage at every corner.
   Run `python mock180/frontend/models/verify.py` for the actual readings.
3. Choose a single unit boundary. The example callback accepts micrometres.
   MOS width snaps before and after division by nf. Use `spice_nf_um`
   for the adjusted total width with physical fingers. The legacy
   `spice_um` uses finger width and parallel multiplicity. Test both
   against the same routed layout, including a disconnected finger as a
   negative control. MOM finger count and SPICE multiplier are different
   quantities. Pass the callback's equivalent
   dimensions to the capacitor card. Test minimums, half-grid inputs and
   invalid counts.
4. Match the model, RNL symbol and drawing arguments using devices.csv.
   Use the actual order of a subcircuit call. Check for implicit body and
   supply pins. Explicitly bind two-terminal symbols where SPICE resolves
   an element as a primitive. Check both the symbol library and example.
5. Implement the layer table and Tech class. Keep the placeholder marker
   on the technology root in every evaluation config. Use gate material
   to split diffusion, remove the resistor body from conducting poly and
   require landed cuts. Derive the substrate from the top extent minus
   wells, and connect real taps. A matching pin name alone draws no wire.
6. Add a gallery, a connected analog circuit and a passive fixture.
   Use the same subcircuit file in simulation and comparison. Declare
   dimensions in Laylark, check nets and isolation, then replay against
   the generated GDS. Set layout counts from the measured full report,
   including child assertions. Review any count change before release.
7. Exercise real negative cases. The example runner checks deliberately
   narrow metal, a physical short, wrong MOS dimensions, an incorrect
   gate connection, and wrong R/C geometry. Run it with --self-test.
   Its LVS supports small flat rectilinear fixtures. It does not cover
   arbitrary hierarchy, compact-model behavior or parasitic extraction.

## 3. Adapt an open process

Start with `--kind adapter`. Pin a redistributable upstream version and
retain all notices, including separately licensed tools and rule decks.
Record exact source subpaths, destinations, version compatibility and a
content digest for every external bundle. See the existing
[adapter manifest](../sky130A/upstream.json).

Run the generic scanners on a small explicit input set. Keep the output in
staging until it is reviewed. These examples assume a local raw/ directory.

~~~sh
python scripts/convert/spice.py raw/models.lib raw/cells.spi --package pdk-lab --out out/scan
python scripts/convert/layers.py --techfile raw/techfile --layermap raw/layermap --drf raw/display.drf --out out/mapping
rnl check out/scan/frontend/symbols/example.sp
laylark check out/mapping/tech.lyk
~~~

The SPICE scanner joins continuation lines, reads literal .model and
.subckt headers, preserves explicit subcircuit ports, and flags unknown
models. It does not follow includes or evaluate conditional sections.
Identical repeated interfaces collapse across corners. Conflicting
interfaces fail. Primitive terminal order is inferred. Box symbols are
drafts and do not copy the original drawings.

The layer converter accepts literal techLayers, maskLayout micron units,
mfgGridResolution, techDisplays, four-column stream maps and a subset of
display colors, stipples, line styles and packets. The stream map controls
layer and datatype. Check fallbacks, visibility, drawing order and any
unusual bitmap size manually. It does not execute technology procedures,
infer design rules or generate PCells.

For adapters the source hash and default archive exclude the model overlay.
Use `pdk.py pack ID --with-models --out dist` to make a complete archive
from pinned Volare assets. Use `--model-cache DIR` to retain compressed
archives by digest, or `--upstream-dir ROOT` to supply local files.
The latter accepts a variant root, a model directory or a pack containing
`frontend/models`. The old `--upstream-dir` alone retains the full overlay
format. Use both `--upstream-dir` and `--with-models` for offline releases.

Declare a single frontend/models overlay in `upstream.json`. Review
`upstream_subpaths`, optional `exclude_subpaths` and pack-relative model
`entries`. The `tree_sha256` field locks the selected subset. Hash UTF-8
lines in the same format as SHA256SUMS, sorted by case-sensitive POSIX
path relative to frontend/models, with two spaces after each digest and
a final LF. Check the model license, file list and notices before release.
Verify a clean extraction with `pdk.py check DIR --hashes --tools --json`
and run a circuit against the extracted models while offline.

## 4. Keep private bindings local

Use a dedicated read-only input mount and a separate private scratch
directory outside all Git checkouts. Work under the applicable agreement.
Keep the public design limited to reviewed interfaces, symbolic roles,
dependency slots and public tests. Bind the actual model corner, metal
stack, PCell library, styles and decks in a private workspace. Store
immutable object references and exact file digests in a private lock
record. Mount local inputs explicitly and check that every dependency is
resolved. Never use a public archive as private staging.

When readable and permitted, translate parameter logic and drawing
operations from the authorized specification. Otherwise call the
authorized external generator in its supported environment. Record
unsupported options. A static master can be wrapped as a fixed cell.
A sampled layout does not establish the generator's behavior on new
parameters.

Compare originals and ports at the same revision and options. Include
off-grid and rejected inputs, thresholds, finger counts, body ties, via
arrays and boundary sizes. Compare per-layer XOR, raw object multiplicity,
ports, directions, transformed access areas and actual open/short behavior.
Check callback values and units separately. Only qualified reference tools
can establish signoff for the selected process.

Identical public design hashes demonstrate source identity within that
scope. They do not establish equivalence of different bindings or rights
to disclose the design. Keep internal paths, raw samples, logs, screenshots,
private dependency names and generated reports private. Use separate review
for any material proposed for release.

## 5. Declare the technology and verify devices

Set `maturity` to `placeholder` for demonstration content and `release` for
a production-mode binding. Older manifests may omit this field or use
`reviewed`. Inside `capabilities.layout`, supply both `laylark_root` (a
pack-relative directory) and `laylark_entry` (a module relative to that
directory), or omit both for legacy discovery. Mount the directory and
import the module. Keep the existing config files and layout case names.
For example, the synthetic packs mount `backend/laylark/tech` and load
`tech.lyk`. The open adapters expose their original native classes.

~~~sh
python pdk.py callback mock180 info --cell nch --json
python pdk.py callback mock180 solve --cell nch --set w=8 --set l=0.6 --set nf=2 --json
~~~

Edits are applied in order. The JSON response keeps the provider's `result`.
For MOS dimensions, `summary` gives `w_finger_um`, `w_total_um`, `l_um`
and `nf` after grid adjustment. It is null when these fields do not apply
or are unavailable. The synthetic example has total width 8 and finger
width 4 in micrometres. Both open adapters use a local Tcl interpreter via
Python tkinter without a display or external model installation. Finger count is distinct from instance multiplicity.

- Exercise both polarities at minimum digital length and representative
  analog lengths (4 to 8 times the minimum within the supported range).
  Include adjacent grid points on both sides of each rule transition.
  Run the intended deck on the resulting geometry, including dummy gates.
- Test both tap polarities as single cuts and arrays. Measure the implant
  enclosure of the active region on every side, including edge cuts.
- Compare simulation model names and aliases against RNL device declarations
  and instance selectors. Solve a netlist using each supported call form
  and verify the selected symbol and actual pin order.
- An optional `verification/lvs/device_map.json` may document how to map
  subcircuit calls to LVS primitives. Record the source model, ordered
  terminals, target element and model, parameter units, width convention,
  finger count and multiplicity. Reference it in `capabilities.lvs.entries`.
  The deck adapter must explicitly consume this file and report unmapped
  calls. Preserve the input netlist and test a deliberate mismatch.

## 6. Freeze and verify

Validate the manifest against the schema. Keep unimplemented capabilities
planned or none. Retain placeholder status on synthetic roots permanently.
For a reviewed non-synthetic pack, change both the manifest and root
metadata deliberately and require the production gate to pass.
Refresh hashes after review, then run checks against an unpacked copy too.

~~~sh
python pdk.py hashes lab180 --write
python pdk.py check lab180 --tools --hashes --json
python pdk.py pack lab180 --out dist --json
~~~

These final commands assume a reviewed pack under the repository root.
Use a directory argument for external hashes and checks. Keep all build
products outside pack directories unless explicitly declared as samples.
