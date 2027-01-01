# Origin and redistribution

The base source is the [IHP Open PDK](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/84374023ee8b4b126bebbba67fcbada0a9c0ff0b/ihp-sg13g2)
at commit `84374023ee8b4b126bebbba67fcbada0a9c0ff0b`.
Copyright IHP PDK Authors. Distributed under the [Apache License 2.0](LICENSE).
The 88 runtime files in `verification/klayout` are unchanged upstream
DRC/LVS entry points and rule modules plus the technology override JSON.
They retain the upstream directory layout below `libs.tech/klayout`.
The complete pack also contains an unmodified model subset. Two HBT
libraries retain legacy-encoded comments to preserve the pinned bytes.

The [source record](stdcells/sources.json) identifies original cell views.
The adapter splits and remaps views, converts MOS calls to subcircuit calls,
adds portable wrappers and a reset-high DFF layout, and supplies Python
callbacks, RNL symbols, Laylark cells and fixtures. Three resistor GDS
references are from the upstream public QA data. The nominal interconnect
tables derive from the IHP-authored [OpenROAD platform LEF](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/master/flow/platforms/ihp-sg13g2/lef/sg13g2_tech.lef).
The local LEF has normalized whitespace and its digest is recorded in
`verification/pex/stack.json`.

Initial adapter by lmm2024. PlainAnalog maintainers integrated the package
and added wiring, verification, packaging and portability changes.
