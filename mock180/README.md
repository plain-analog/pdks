# mock180 | 1P4M teaching CMOS

**Placeholder only. Never use for tapeout.** Nominal supply 1.8 V. See
[provenance](ORIGIN.md), [manifest](pdk.json), [device map](devices.csv)
and [process data](process.json). This directory works without the generator.

## Quick start

Run from this directory. The output directory should be new.

~~~sh
python frontend/models/verify.py
python frontend/callbacks/callback.py solve --cell nch --set w=2 --set nf=2
rnl check frontend/symbols/example.sp
rnl check backend/laylark/app/ota.spi
laylark build --config backend/laylark/ota.json --out-dir ../mock180-ota --check --check-level full --fail-on violation,unchecked
python verification/run_klayout.py drc --gds backend/samples/ota.gds --top ota --json
python verification/run_klayout.py lvs --gds backend/samples/ota.gds --top ota --schematic backend/laylark/app/ota.spi --subckt ota --json
python verification/run_klayout.py --self-test
~~~

Set NGSPICE_CLI to use another ngspice executable. The verifier checks DC, AC, transient response, integrated input and output
noise (1 kHz to 10 MHz) and passive values. It uses a temporary
directory for simulator logs. For one corner, run `ngspice -n -b smoke.cir` from
a writable copy of frontend/models retaining the relative OTA include.
The ngspice library is `frontend/models/models.lib`, sections tt, ss, ff, sf, fs.
All six MOS models use OpenPDK BSIM4.8.1 with noise parameters. Recheck
bias, gain, transient response and noise when migrating older designs.
The bundled [Spectre library](frontend/models/spectre/toplevel.scs)
also supplies the upstream mc section for process variation and mismatch.
The Monte Carlo section uses Spectre statistics and is not an ngspice corner.
Use the Spectre MOM parameters l_um, nfinger and nlayer from the callback.
Load only one pack's cards at once. SPICE lengths are in metres with suffixes.
RNL package `pdk-mock180` version 0.1 uses the same model names. SPICE R/C primitives use positional pins. Bind their symbols explicitly
with @SET-SYMBOL as in [rc.spi](backend/laylark/app/rc.spi). The OTA input
order is `inp inn out vbias vdd vss`.

## Layout and parameter mapping

Mount backend/laylark/tech as a placeholder root with alias pdk as shown
in [ota.json](backend/laylark/ota.json). Load `@pdk/tech.lyk` and bind
`Tech`. The samples are main (device gallery), ota (five transistors with
explicit substrate and well ties), rc (a resistor and comb capacitor) and
[mf](backend/laylark/app/mf.lyk) (a routed four-finger transistor).
Use the included viewer styles. Production mode deliberately rejects these roots.

- nch, pch, nch_lvt, pch_lvt, nch_hvt and pch_hvt take total w, l in um
  and integer nf. Width snaps first, then each finger snaps. Use total
  width and nf for a physical multi-finger MOS. NMOS and PMOS accept
  width per finger instead.
  D/S accesses are on M1 and G on PO. B is a well or substrate access.
  The caller must route multiple fingers. tap(well) provides a body tie.
- rpoly(w, l) uses um and 100 ohm/square at tt, sf and fs, 110 at ss and 90 at ff. mom(l, m, botLayer, topLayer)
  uses finger length in um, number of fingers and inclusive 1-based metals.
  The geometric SPICE C card uses effective width (m-1) times layer count
  in um and length l minus finger width in um, at 0.2 fF per square um at all five corners.
  MOM m is not SPICE multiplicity. The callback returns spice_um for both.
- via(i, cols, rows) uses 0 for M1-M2, 1 for M2-M3 and 2 for M3-M4.
  The callback bounds w/l at 10000 um and nf/m at 256 as teaching limits.
  Large designs remain subject to tool budgets.

## Multi-finger design

Run these from the extracted pack. Pass the candidate directory explicitly
to verification tools when another installation also uses the ID `mock180`.

~~~sh
python -B frontend/callbacks/callback.py solve --cell nch --set w=20 --set l=0.5 --set nf=4
rnl check backend/laylark/app/mf.spi
laylark build --config backend/laylark/mf.json --out-dir ../mock180-mf --check --check-level full --fail-on violation,unchecked
laylark assert ../mock180-mf/layout.gds ../mock180-mf/check-evidence.json --check-level full --fail-on violation,unchecked --out ../mock180-mf/replay.json
pa-verify drc --pdk . --gds ../mock180-mf/layout.gds --top mf --json
pa-verify lvs --pdk . --gds ../mock180-mf/layout.gds --top mf --schematic backend/laylark/app/mf.spi --subckt mf --json
pa-verify pex --pdk . --gds ../mock180-mf/layout.gds --top mf --schematic backend/laylark/app/mf.spi --mode rc --out ../mock180-mf/post.sp --json
~~~

The [schematic](backend/laylark/app/mf.spi) uses one physical MOS with
`w=20u l=0.5u nf=4`. In Laylark, `t.nch(w=20, l=0.5, nf=4)` and
`t.NMOS(w=5, l=0.5, nf=4)` produce the same four 5 um fingers.
Use a single `device` annotation with total w, l and nf for the first
form of netlist. Follow the [routed example](backend/laylark/app/mf.lyk)
to strap all G pins, every D and S stripe, and the substrate tap. For
PMOS, join the N well to its well tap. Place top labels on connected
conductors. The [sample GDS](backend/samples/mf.gds) is ready for comparison.

| Callback result | Example instance parameters | Use |
| --- | --- | --- |
| `result.spice_nf_um` | `w=20u l=0.5u nf=4` | One physical MOS, preferred for BSIM4 and Spectre MC |
| `result.spice_um` | `w=5u l=0.5u m=4` | Legacy parallel multiplier |

Append `u` to both dimensions, never to counts. Choose one form. Setting
both m and nf to 4 creates 16 channels. The Spectre mismatch wrapper uses
the instance area w times l. A multiplier on one wrapper does not give
four independent mismatch draws. For independently varying copies use
separate instances.

Use `W_f/L <= 20` as a sizing guideline. The callback reports the solved
ratio in `result.derived.w_finger_over_l` and a count in
`result.derived.recommended_nf`. It honors the specified nf. When the
ratio exceeds 20 or the split changes total width, it suggests the
smallest count from 1 through 256 that preserves the grid-snapped target
width, meets the minimum width and satisfies the ratio. A null suggestion
means no such split exists. Check matching and symmetry before accepting
a suggestion. Re-run the callback with the original target width and the
chosen nf. For example, w=20 and l=0.36 at nf=3 gives 19.995 um after
snapping on a 5 nm grid. Choosing nf=4 preserves 20 um. Use the returned
physical total for both schematic and layout.

The 2.5D RC model covers interconnect. It excludes diffusion sheet
resistance, diffusion contacts, junction capacitance and substrate
networks. Check the PEX omitted nets before interpreting a post-layout
simulation.

## Verification resources

[DRC scope](verification/drc/README.md) and [LVS scope](verification/lvs/README.md)
describe the checked geometries. See the [nominal RC stack](verification/pex/README.md)
and [21 portable aliases and 82 native OpenSTD cells](stdcells/README.md) for mixed-signal examples.

~~~sh
python stdcells/test_logic.py
rnl check stdcells/example.sp
pa-verify pex --pdk . --gds backend/samples/ota.gds --top ota --mode rc --out ../mock180-post.sp --json
~~~
