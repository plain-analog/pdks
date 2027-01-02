# Origin and Licensing — `sky130A`

## Upstream Sources

- **SkyWater SKY130 Open PDK** (`sky130A`, 130 nm CMOS, local interconnect + high-resistance
  poly + 5-metal stack + MIM capacitors):
  - Upstream foundry PDK: <https://github.com/google/skywater-pdk>
  - Packaged via `open_pdks` `1.0.620` (commit `2fdf40d5736413bb321c31418462aefc17b919b8`,
    <https://github.com/RTimothyEdwards/open_pdks>)
  - `sky130_fd_pr` commit: `29b55153fd9f4badef05a02667184b81789d1f61`
  - `xschem_sky130` commit: `2bfd7d654e12492d47986b78e68bb770e633b5da`
  - `klayout_sky130` commit: `4ea0975391feacbdac697bf07029d8908d292613`
- **RNL 0.4 Symbol Library** (`frontend/symbols/`):
  - Terminal order and local exceptions converted from `open_pdks` / `xschem_sky130` primitive device symbols (`76` cells,
    `249` logical pins), preserving visible port names and ordering.
- **Laylark 0.2 Process Generators & Evaluation Suites** (`backend/laylark/`):
  - Derived from Laylark 0.2 open-PDK SKY130 reference generators (`Sky130A`, `OpenCmos`,
    `Cmos5M`, 5T-OTA + MIM case, tap and passive fixtures), encoding open SKY130A
    layer numbers and public design rules.
- **Parameter routines** use defaults, checks, recalc procedures and unit helpers
  adapted from the pinned open_pdks distribution. The bundled Tcl subset
  leaves out interactive drawing and runs in a display-free interpreter.
- **KLayout runsets** come from this open process distribution. The original MR and LVS decks are the entry points.
- **Interconnect** uses [published nominal data and conversions](verification/pex/README.md).
- **Standard cells** come from [the pinned library](https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd/tree/ac7fb61f06e6470b94e8afdf7c25268f62fbd7b1)
  under [Apache-2.0](stdcells/LICENSE). [Source hashes](stdcells/sources.json)
  identify original GDS, CDL and LEF files. The importer converts MOS calls
  to device subcircuits, normalizes dimensions, expands multiplicity and
  represents a CDL short by 1 milliohm. Wrappers map pins and supply ties.
  Portable Verilog, symbols and placement metadata are generated here.

## Licenses

- SkyWater SKY130 PDK, `open_pdks`, `xschem_sky130`, and KLayout LVS decks:
  **Apache License 2.0** (full text in [`LICENSE-PDK-APACHE-2.0`](LICENSE-PDK-APACHE-2.0)).
- KLayout SKY130 MR DRC deck (`verification/drc/klayout/sky130A_mr.drc`):
  **GNU General Public License v3.0** as distributed by its upstream authors (full text in
  [`LICENSE-GPL-3.0`](LICENSE-GPL-3.0)).
- PlainAnalog packaging scripts and manifests: **MIT License** (see repository root `LICENSE`).

## Simulation models

The upstream model tree is excluded from Git. Complete release archives
include the Apache-2.0 model subset selected from the Volare tag in
`upstream.json`. Its model revision is separate from the adapter source
snapshot above. The model files retain their original notices. The
archive pins and the relative file manifest digest identify the exact subset.
The combined model test directory is omitted.
See [upstream.json](upstream.json) for model directories and the full cell library.
