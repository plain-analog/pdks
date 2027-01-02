# gf180mcuD — RNL 0.4 Symbol Library

73 device interfaces with 213 logical pins. RNL 0.4 standard drawings and local exceptions preserve upstream terminal order.

## Verification

Run from this directory:

```sh
rnl check symbols.rnl --path ../../../rnl-compat/0.4
rnl check example.sp --path ../../../rnl-compat/0.4
```

## Usage in SPICE Netlists

Place the header record immediately after the SPICE title line (adjust `path` relative
to your netlist):

```spice
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="pdk-gf180mcud", version="0.1", path="symbols.rnl"); }
```

In [catalog.json](catalog.json), `symbol` is the stable interface ID.
`resolved_symbol` and `symbol_package` identify the actual drawing.
`symbol_terminals` maps positions in the host netlist to drawing pins.
Keep old packages with existing drawings if they reference old symbol names
or fixed pin coordinates. Shared shapes require the RNL 0.4 standard library
at 60763272 or later. With Core 0.7.0 or 0.7.1 use `--path` pointing to the
checkout's `rnl-compat/0.4` directory or an equivalent upstream snapshot.
