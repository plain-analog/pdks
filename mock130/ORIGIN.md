# mock130 provenance

The public [OpenPDK snapshot](https://github.com/ted-team/openpdk/tree/e1d7db8d3f71ae3455d45586e168eb943d18f28f/pdks/mock130)
and its MIT SDK supply the layer pairs, display packets, rule table, nominal supply, dimensions and device geometry. See LICENSE.openpdk.
The shared implementation ports the layout equations into Laylark and adds
explicit body access, tap generation, routing and connectivity.

The upstream Spectre files in frontend/models/spectre are preserved with LF line endings.
The ngspice library embeds the five BSIM4.8.1 corners and translates the passive
equations to geometric R/C primitives. The metal stack follows the OpenPDK SDK.

[OpenSTD](https://github.com/ted-team/OpenSTD/tree/8a67aa54d3de15eaacd08193fe5b77bceecad835/stdcells/mock130)
supplies the BWP12T masters, LEF, Verilog, expanded CDL and Liberty files under
the same MIT notice (LICENSE.openpdk). The native CDL is named cells.sp.
PlainAnalog supplies the portable aliases, symbols, layout wrappers, callbacks,
poly RC estimates and limited checks under LICENSE.
No measurements or manufacturing qualification are implied.
