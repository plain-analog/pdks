# RNL interface

Load `pdk-ihp-sg13g2` version `0.2` from symbols.rnl. Explicit model
selectors cover 34 device and 84 cell names, with ordered terminals from
the upstream SPICE headers. See example.sp for ordinary X instances.
Portable logic names use the separate stdcells package.

In [catalog.json](catalog.json), `symbol` is the stable interface ID.
`resolved_symbol` and `symbol_package` identify the actual drawing.
`symbol_terminals` maps positions in the host netlist to drawing pins.
Keep old packages with existing drawings if they reference old symbol names
or fixed pin coordinates. Shared shapes require the RNL 0.4 standard library
at 60763272 or later. With Core 0.7.0 or 0.7.1 use `--path` pointing to the
checkout's `rnl-compat/0.4` directory or an equivalent upstream snapshot.
