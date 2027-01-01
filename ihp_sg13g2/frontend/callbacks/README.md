# Parameter interface

Use `callback.py info --cell NAME`, `solve --cell NAME --set key=value` or
`verify`. The interface reads all 118 catalog rows. Fixed cells and the
two clamp subcircuits take no MOS edits. Passive and bipolar defaults are
interface checks only. Positive numeric values are required. Counts must
be integers.

For the four MOS devices, w is total width per copy and l is length in
micrometres. Pass nf as ng to the model. The pinned sg13g2_tech.json
defines minimum finger width and length (LV 0.15 and 0.13, HV N 0.30 and
0.45, HV P 0.30 and 0.40). The adapter accepts up to 10 um total width,
10 um length and 100 fingers. Contacted generators require at least 0.30
um per finger and length and finger width on the 5 nm grid. HV wrappers
also require w >= 0.86 and l >= 0.50. Read derived.layout_supported before
placing. Model-only requests carry a warning and keep the requested values.
