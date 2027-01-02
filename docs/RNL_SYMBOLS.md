# Choosing an RNL symbol

Import the PDK package in the netlist header. The PDK assigns a drawing to
each model and orders its drawing pins in the same order as the host nodes.
For example, from the root of this repository:

```spice
* Common-source example
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="pdk-mock180", version="0.1", path="mock180/frontend/symbols/symbols.rnl"); }
M1 out in vss vss nch w=2u l=1u
* @RNL { #M1 @PLACE(0,0); }
.end
```

Use just one process binding for a model. For digital logic choose
`stdcells/symbols.rnl` for the 21 portable cell names, or
`stdcells/native/symbols.rnl` for original OpenSTD masters. The two TAP
and FILL physical cells retain their local representations. The other
19 portable names use the RNL logic library with explicit supply pins.
The resettable flip-flop has only Q and an asynchronous, active-low clear.
The latch is high-transparent.

## MOS bulk display

For a standard four-terminal MOS in D, G, S, B order, the fourth node
controls the drawing. The electrical instance always retains all four
nodes in the original order.

| Family | Show only D, G and S when B is on |
| --- | --- |
| NMOS, depletion NMOS, NDMOS | `0`, `vss`, `VSS` or a member of `$GROUND_NET_SET` |
| PMOS, PDMOS | `vdd`, `VDD` or a member of `$SUPPLY_NET_SET` |

A separate body bias or an opposite rail keeps the fourth pin visible.
The source may be on any net. A source-to-body tie alone is insufficient.
For other rail names, declare the nets in the circuit's RNL block:

```spice
* @RNL {
*   &avss @ADD-TO $GROUND_NET_SET;
*   &avdd @ADD-TO $SUPPLY_NET_SET;
* }
```

If a drawing wires or labels B explicitly, keep its four-pin symbol with
a direct assignment, as in the [inverter example](../ihp_sg13g2/frontend/symbols/example.sp).
Use the matching four-pin symbol from the catalog for other families.

```spice
* @RNL {
*   #M1 @SET-SYMBOL(terminals=["d", "g", "s", "b"]) $NMOS_4TERM;
* }
```

## Reading the catalog

In `catalog.json`, `resolved_symbol` is the default drawing without the dollar
prefix. `symbol_package` identifies its provider. The ith name in
`symbol_terminals` is the graphic pin bound to the ith node in the original
SPICE or Spectre call. Existing `symbol` and `devices.csv` identifiers are
stable catalog keys. They need not refer to a locally defined drawing.

For example, an inverter with host pins `Y A VDD VSS` binds to
`INVERTER_SUPPLY` using `y a vp vn`. An inverter with host pins
`I ZN VDD VSS` binds to the same symbol using `a y vp vn`.
Preserve the netlist order in both cases. Three-terminal resistors and
capacitors retain a body pin. A four-terminal BJT uses `c b e s`.
Thermal, guard, isolation, scan and other special terminals stay on local
drawings when a standard symbol cannot represent the full device.

## Existing schematics

Keep an earlier PDK artifact for exact reproduction of designs using
old drawing IDs or coordinates. When migrating:

1. Keep the electrical netlist and the model selectors. Replace explicit
   old `@SET-SYMBOL` names using the catalog and the actual host pin order.
   For primitive R and C instances without a model, see
   [rc.spi](../mock180/backend/laylark/app/rc.spi).
2. Distinguish a host terminal such as `#M3:B` from a named drawing pin
   such as `#M3::b`. Pin IDs are case-sensitive. Check wire corners, anchors,
   rotations and label positions after changing the drawing.
3. Compare `rnl snapshot` before and after. Inspect `rnl dump` for the
   expected symbol and pins and render the migrated drawing. A successful
   parse alone does not guarantee that an instance found its intended shape.

## Runtime

Use RNL standard series 0.4 containing the [14 additions](https://github.com/rich-netlist/rnl/commit/607632724eb92a000b1c55958ce9b20e88e5fb2e).
For Core 0.7.0 or 0.7.1 add `--path rnl-compat/0.4` from this checkout.
See [offline instructions](../rnl-compat/README.md) for standalone packs.
The compatibility modules are unmodified upstream data shared across
processes. Standard package version 0.4 alone does not identify the
library snapshot.
