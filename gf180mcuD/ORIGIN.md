# Origin and Licensing — `gf180mcuD`

## Upstream Sources

- **GlobalFoundries GF180MCU D Open PDK** (`gf180mcuD`, 180 nm MCU CMOS, 5-metal stack +
  1.1 um thick top metal + 2 fF/um^2 MIM capacitors + 1 kohm/sq high-sheet-rho poly):
  - Upstream foundry PDK: <https://github.com/google/gf180mcu-pdk>
  - Packaged via `open_pdks` `1.0.620` (commit `2fdf40d5736413bb321c31418462aefc17b919b8`,
    <https://github.com/RTimothyEdwards/open_pdks>)
  - `gf180mcu_pdk` commit: `a897aa30369d3bcec87d9d50ce9b01f320f854ef`
  - `gf180mcu_fd_pr` commit: `ad8d90a375cc3d2d55e3d7b78f42e96964654e75`
  - `gf180mcu_fd_pv` commit: `0df548b2ba5a255b6a914b107d89bd7ed1063a39`
- **RNL 0.4 Symbol Library** (`frontend/symbols/`):
  - Terminal order and local exceptions converted from `open_pdks` / `gf180mcu_fd_pr` Xschem device symbols (`73` cells,
    `213` logical pins), preserving visible port names and ordering.
- **Laylark 0.2 Process Generators & Evaluation Suites** (`backend/laylark/`):
  - Derived from Laylark 0.2 open-PDK GF180MCU reference generators adapted to the
    5-metal `gf180mcuD` stack (`Gf180McuD`, `OpenCmos`, `Cmos5M`, 5T-OTA + MIM case,
    tap and passive fixtures).
- **Parameter routines** use defaults, checks, recalc procedures and unit helpers
  adapted from the pinned open_pdks distribution. The bundled Tcl subset
  leaves out interactive drawing and runs in a display-free interpreter.
- **KLayout runsets** come from this open process distribution. The portable
  entry points keep the original Ruby checks and extraction intact. They
  normalize Windows paths and obtain log memory usage from KLayout.
- **Interconnect** uses [published nominal data and conversions](verification/pex/README.md).
- **Standard cells** come from [the pinned library](https://github.com/google/globalfoundries-pdk-libs-gf180mcu_fd_sc_mcu7t5v0/tree/43beb45e4d323a76239de436db2df6732e9a689b)
  under [Apache-2.0](stdcells/LICENSE). [Source hashes](stdcells/sources.json)
  identify original GDS, CDL and LEF files. The importer converts MOS calls
  to device subcircuits, normalizes dimensions, expands multiplicity and
  represents a CDL short by 1 milliohm. Wrappers map pins and supply ties.
  Portable Verilog, symbols and placement metadata are generated here.

## Licenses

- GlobalFoundries GF180MCU PDK, `open_pdks`, `gf180mcu_fd_pr`, `gf180mcu_fd_pv`,
  and KLayout DRC/LVS decks: **Apache License 2.0** (full text in
  [`LICENSE-PDK-APACHE-2.0`](LICENSE-PDK-APACHE-2.0)).
- PlainAnalog packaging scripts and manifests: **MIT License** (see repository root `LICENSE`).

## Simulation models

The upstream model tree is excluded from Git. Complete release archives
include the Apache-2.0 model subset selected from the Volare tag in
`upstream.json`. Its model revision is separate from the adapter source
snapshot above. The model files retain their original notices. The
archive pins and the relative file manifest digest identify the exact subset.
See [upstream.json](upstream.json) for model directories and the full cell library.
