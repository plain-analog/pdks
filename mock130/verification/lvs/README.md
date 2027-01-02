# LVS scope

The headless runner flattens GDS in memory, builds conductor islands, attaches
metal, gate poly, well and substrate text ports, connects physical cuts and
well taps, and compares a
bijection of extracted and reference nets. MOS source and drain may exchange.
Use GDS texttype 0, 1 or 2 on metals, 2 (PO), 5 (NW) or 250 (PSUB).
Place text inside the intended conductor. A substrate label identifies the
local implicit P region. It does not create a physical tap. Explicit top
labels take precedence over instance-local labels. On flat portable cells
the public texttype 0 alias takes precedence at the same location.
Supported inputs are small flat subcircuits with one device per line,
literal w/l, vertical single-finger MOS (four terminals), horizontal rpoly
and regular rectangular MOM combs. See the rc example for the equivalent
width and length of a comb. No general SPICE elaboration, parasitics,
finger reduction or device matching by tolerance is provided.
