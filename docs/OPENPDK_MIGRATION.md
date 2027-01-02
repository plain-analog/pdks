# Upgrading the synthetic teaching packs

Applies to mock180, mock130, mock90, mock65, mock40 and mock28.
The other packs keep their own model libraries. A synthetic node name does
not imply physical equivalence to an industrial process.

## Reproducing previous designs

Keep the original pack and its SHA256SUMS with previous measurements. The
old MOS cards were independently chosen BSIM3v3.3 teaching parameters.
Re-run DC bias, gain, transient, stability, noise and loading checks on the
new models. The model names and pin orders remain stable but the curves
and parasitics change. The process layer table, MOS layout generator and
TOA technology objects are unchanged. Their object IDs alone do not
identify the model library or the standard cells. Pin the pack as well.

Older TOA templates that match the BSIM3 header will reject this library
with `E_RUN_MODEL`. Keep those sealed objects for reproducing old runs.
For an upgraded design, update the model dependency in a new draft to
match `Synthetic BSIM4.8.1 and passives from ted-team/openpdk`, reseal
affected objects and regenerate evidence with the new models.

## Models and units

Use one section of `frontend/models/models.lib` for ngspice. For example,
from the repository root use `.lib "mock180/frontend/models/models.lib" tt`.
All five sections contain nch, pch, nch_lvt, pch_lvt, nch_hvt, pch_hvt,
rpoly and mom. The first six use level 54, BSIM4 version 4.8.1, including
OpenPDK noise parameters. Add the micrometre suffix `u` to dimensions.

For physical MOS fingers use `result.spice_nf_um` from the callback.
For example, `w=20u l=0.5u nf=4` means four 5 um fingers. The existing
`result.spice_um` still gives `w=5u l=0.5u m=4`. Both pass the flat LVS
check against the [routed example](../mock180/backend/laylark/app/mf.lyk).
Count each finger once. With both parameters present the unit count is
`m * nf` and the finger width is `w / nf`. A single wide channel fails
against a layout split into multiple narrower channels.

Check mismatch results when changing a multiplier into physical fingers.
The upstream Monte Carlo wrapper uses `w * l` for instance area. A single
multiplied wrapper shares the mismatch draw. Use individual instances for
independent draws. The 2.5D interconnect estimate excludes shared diffusion
resistance and junction capacitance.

| ngspice section | N / P | rpoly ohm/square | MOM fF per effective square um |
| --- | --- | ---: | ---: |
| tt | typical / typical | 100 | 0.2 |
| ss | slow / slow | 110 | 0.2 |
| ff | fast / fast | 90 | 0.2 |
| sf | slow / fast | 100 | 0.2 |
| fs | fast / slow | 100 | 0.2 |

The upstream resistor has thermal noise and resistance R_sheet times L/W.
The earlier extra temperature coefficient is removed. MOM uses
`0.2 * nlayer * (nfinger - 1) * (l_um - finger_width_um)` fF in every
deterministic section. The old independent fast/slow capacitance factors
are removed. In the geometric ngspice card, effective width in um counts
finger gaps across all selected layers, and length is overlap in um.
The example `R1 a b rpoly w=1u l=4u` is 400 ohm at TT and
`C1 b 0 mom w=3u l=4u` is 2.4 fF at every corner.

For the native Spectre circuit interface, load
`frontend/models/spectre/toplevel.scs` with a section named above or
`mc`. Use rpoly w and l with SI units. Use mom l_um as a bare number in um
and integer nfinger and nlayer. The callback provides those three fields
in `derived.spectre_params`. Keep the Spectre deck's relative includes.
Its process and mismatch distributions are supplied as upstream sources.
The five deterministic ngspice runs do not validate Spectre Monte Carlo.

## Standard cells

The [portable catalog](../mock180/stdcells/catalog.json) retains 21 names,
explicit power pins and functional Verilog. Each record gives its native
master and a native-to-portable pin map. For example DFFR maps to DFCNQD1,
CP maps to CLK, and CDN maps to RESET_B. The 19 standalone logic gates
include their own TAPCELL on the right. Compared to the old library the
height, drive strengths, access layers and cell boundaries change. Always
query pins and sizes, and re-place and re-route existing designs.

The [native catalog](../mock180/stdcells/native/catalog.json) has 82 masters,
including the underlying implementations of all 21 portable roles.
The Liberty files use the original cell and pin names. Select the matching
FF, TT or SS nominal voltage and temperature recorded in the catalog.
These upstream timing and power tables include their own characterization
assumptions. They are not measurements of PA routing or of an arbitrary
ngspice operating point. Native Verilog uses signal ports only. Behavioral
unknown-state semantics can differ from the portable wrappers.

Use `stdcell("INV_X1")` from stdcells/cells.lyk for a standalone gate, or
`native("INVD1")` from stdcells/native/cells.lyk for a compact row. The
latter requires real body ties. See [the row guide](../mock180/stdcells/README.md).
In a hierarchical design put explicit labels on the routed external nets of
the verification top. PEX also needs unique names on internal nets that
must be back-annotated. Avoid propagating repeated local cell names into
the top-level connectivity.

For abutting cells explicitly bind both shared rails in each placement,
for example `place(native("TAPCELL"), netmap={"VDD": "VDD", "VSS": "VSS"})`.
Otherwise adjacent local rails can be interpreted as distinct nets even
when the metal is physically continuous. See the [routed chain](../scripts/openpdk/row.lyk).

## Verification changes

The teaching LVS reader recognizes PO (2), NW (5), implicit substrate
(250) and metal texttypes 0, 1 and 2. It checks actual body connectivity.
The six standalone test transistors require four distinct ports and a
gate/body swap must fail. The RC stack uses the upstream M1-M4 resistance,
area, lateral and crossover coefficients. The two-wire and crossing-wire
test checks 0.25 fF of lateral coupling plus 0.1 fF of interlayer coupling.
The MOM footprint and resistor-body exclusions remain in force.
This is a 2.5D routing estimate, with no signoff or shielding equivalence.

For the passive `rc vin vout ref` example, connect the reference pin and
provide a DC reference for the stack's substrate. With the default stack
use `.global VSS` and `Vsub VSS 0 0` in the bench if no other source drives
VSS. Alternatively, if the capacitor return is the substrate, pass a copy
of the stack with `"substrate_net": "ref"` via `--stack` and ground `ref`.
Leaving the extracted substrate floating can cause a singular matrix.

## Regeneration and checks

The [input lock](../scripts/openpdk/upstream.json) identifies the two MIT
source revisions and the SHA-256 digest of each input file. Text inputs use
LF. The generator normally reads the shipped files under frontend/models/spectre
and stdcells/native. To rebuild those inputs as well, pass paths to matching
[OpenPDK](https://github.com/ted-team/openpdk/tree/e1d7db8d3f71ae3455d45586e168eb943d18f28f)
and [OpenSTD](https://github.com/ted-team/OpenSTD/tree/8a67aa54d3de15eaacd08193fe5b77bceecad835)
checkouts. The older standard cells bundled inside OpenPDK are not used.

~~~sh
python -B scripts/generate_openpdk_mocks.py --openpdk ../openpdk --openstd ../OpenSTD
python -B pdk.py check --tools --hashes --json
python -B scripts/test_callbacks.py
python -B scripts/verify_logic.py mock180 mock130 mock90 mock65 mock40 mock28
python -B scripts/test_openstd.py
python -B scripts/test_pex.py
~~~

The native tests exercise all 82 layouts per node and use an adjacent
TAPCELL for LVS. The portable transistor smoke test covers the 19 functions
at the three Liberty conditions. It does not characterize all 82 masters.
Each pack's frontend/models/verify.py runs OTA operating point, gain,
integrated noise, transient, threshold and passive checks across all five
ngspice corners. Additional details are in the individual verification guides.
