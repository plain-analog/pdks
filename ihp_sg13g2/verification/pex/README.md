# Nominal interconnect extraction

Metal1 through TopMetal2 use drawing datatype 0 and label datatype 25.
Datatype 2 contains pin polygons. Cont contributes the nominal one-sided
contact resistance on Metal1. The stack does not infer gate or diffusion
connectivity below this terminal. Use LVS for device connectivity.
Sheet, area and edge terms derive from the local technology LEF. Lateral
coupling is an estimate. No independent FEOL or calibrated overlap model
is supplied. Run tests/physical.py to check named RC annotation including
nonempty R and C counts and omitted-net diagnostics.
