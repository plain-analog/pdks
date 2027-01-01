* IHP SG13G2 symbol smoke netlist
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="pdk-ihp-sg13g2",version="0.2",path="symbols.rnl"); }
VDD vdd 0 1.2
VIN in 0 0
X1 out in 0 0 sg13_lv_nmos w=0.64u l=0.13u
X2 out in vdd vdd sg13_lv_pmos w=1.28u l=0.13u
* @RNL { #X1 @PLACE(0, 0); #X2 @PLACE(10, 0); }
.end
