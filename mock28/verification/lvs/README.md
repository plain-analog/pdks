# LVS scope

The headless runner flattens GDS in memory, builds conductor islands, attaches
metal, gate poly, well and substrate text ports, connects physical cuts and
well taps, and verifies a bijection of extracted and reference nets.
MOS source and drain may exchange. Gate and body remain distinct.
Use GDS texttype 0, 1 or 2 on metals, 2 (PO), 5 (NW) or 250 (PSUB).
Place text inside the intended conductor. A substrate label identifies the
local implicit P region. It does not create a physical tap. Explicit top
labels take precedence over instance-local labels. On flat portable cells
the public texttype 0 alias takes precedence at the same location.

## Supported cards

Use small flat SPICE subcircuits with one device per line and literal
w/l dimensions in metres or with m, u or n suffixes. The runner extracts
each vertical gate crossing OD as one four-terminal unit. Use the
[shared-diffusion example](../../backend/laylark/app/mf.lyk) as a wiring
reference. Every intended parallel connection must exist in the layout.

For MOS only, m and nf are optional positive integer literals. Both
default to 1. Each card represents m times nf units with width w/nf and
length l. Supply grid-aligned values from the callback. Division must
give an exact integer number of 1 nm database units. The runner does
not round a fractional finger width to make the comparison pass.

Each line below is a separate alternative for the [same GDS](../../backend/samples/mf.gds).

~~~spice
M1 d g s vss nch w=20u l=0.5u nf=4
M1 d g s vss nch w=5u  l=0.5u m=4
M1 d g s vss nch w=10u l=0.5u nf=2 m=2
~~~

The checker groups units only when model, per-finger dimensions and
connected nets agree up to allowed terminal swaps. It compares the
exact counts. A single 20 um channel or two 10 um channels will fail
against four 5 um channels. Four separate parallel 5 um channels can pass.
LVS does not prove shared diffusion, mismatch equivalence or parasitics.
The result includes the original card count in `schematic_devices`, the
unit count in `schematic_units` and the GDS count in `extracted_devices`.

Horizontal rpoly resistors and rectangular MOM combs accept only w and l.
Their two terminals are interchangeable, including for repeated identical
parallel elements. See [rc.spi](../../backend/laylark/app/rc.spi) for MOM
equivalent dimensions. The layout MOM argument m counts comb fingers.
Do not copy it to the SPICE capacitor card.

No general SPICE elaboration, hierarchical subcircuit expansion, parameter
expressions or tolerance-based device matching is provided.
