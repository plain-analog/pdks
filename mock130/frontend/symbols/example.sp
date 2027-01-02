* All eight device models
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="pdk-mock130", version="0.1", path="symbols.rnl"); }
M1 d0 g0 s0 b0 nch w=1u l=1u
M2 d1 g1 s1 b1 pch w=1u l=1u
M3 d2 g2 s2 b2 nch_lvt w=1u l=1u
M4 d3 g3 s3 b3 pch_lvt w=1u l=1u
M5 d4 g4 s4 b4 nch_hvt w=1u l=1u
M6 d5 g5 s5 b5 pch_hvt w=1u l=1u
R7 a6 b6 rpoly w=1u l=1u
C8 a7 b7 mom w=1u l=1u
* @RNL {
*   #M1 @PLACE(0, 0);
*   #M2 @PLACE(14, 0);
*   #M3 @PLACE(28, 0);
*   #M4 @PLACE(42, 0);
*   #M5 @PLACE(0, -14);
*   #M6 @PLACE(14, -14);
*   #R7 @SET-SYMBOL $RESISTOR;
*   #R7 @PLACE(28, -14);
*   #C8 @SET-SYMBOL $CAPACITOR;
*   #C8 @PLACE(42, -14);
* }
.end
