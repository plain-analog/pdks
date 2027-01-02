# RNL 0.4 standard library snapshot

This directory provides the three unmodified upstream data files used by
the PDKs for command-line checks on RNL Core 0.7.0 and 0.7.1. Source:
[rich-netlist/rnl at 60763272](https://github.com/rich-netlist/rnl/tree/607632724eb92a000b1c55958ce9b20e88e5fb2e/libraries/standard/0.4).
Copyright 2026 many-question, [CC0-1.0](CC0-1.0.txt) per upstream REUSE.toml.
The remaining standard modules come from Core.

`pdk.py check --tools` and the repository verification scripts add this
directory to the RNL search path. Set `RNL_STD_PATH` to use another
compatible standard-library directory. The PDKs themselves import standard
packages by name and version. This compatibility directory is shared across
packs and is not a dependency on another process.

From the repository root, on an older runtime:

```sh
rnl check sky130A/frontend/symbols/example.sp --path rnl-compat/0.4
rnl render mock180/stdcells/example.sp -o render --path rnl-compat/0.4
```

An extracted pack needs an up-to-date RNL runtime or a separate copy of
`0.4/` on the search path. For a Viewer or a host that embeds RNL, use a
build that includes these symbols or load these files in its package pool.
The CLI option only affects that CLI invocation. A missing symbol diagnostic
such as RNL3221 for MUX_2TO1_SUPPLY usually means an older embedded library.
All three upstream packages keep their version number 0.4.

| File | SHA-256 |
| --- | --- |
| rnl-std-basic.rnl | f83ffb6f745226adef622d080d511154827602c5a22a4e3a4cf2b8e6af1a868e |
| rnl-std-logic.rnl | 9e748dbbbfc448e6e3091f661ec2abe109e1dce36da529c26a16a1f28c8df72d |
| rnl-std-semiconductors.rnl | 2e53eae9a844c44a0f4bb8bb7fb76fefe0c59f6996bd02b8fa2ecf2ee4a7c17c |
