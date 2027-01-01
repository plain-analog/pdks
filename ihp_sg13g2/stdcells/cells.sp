* IHP SG13G2 official standard-cell CDL views.
* Logical cell INV_X1; official master sg13g2_inv_1
.SUBCKT sg13g2_inv_1 Y A VDD VSS
*.PININFO A:I Y:O VDD:B VSS:B
XN0 Y A VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XP0 Y A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
.ENDS

.subckt INV_X1 A Y VDD VSS
Xcore Y A VDD VSS sg13g2_inv_1
.ends INV_X1

* Logical cell INV_X2; official master sg13g2_inv_2
.SUBCKT sg13g2_inv_2 Y A VDD VSS
*.PININFO A:I Y:O VDD:B VSS:B
XN0 Y A VSS VSS sg13_lv_nmos m=1 w=1.48u l=130.00n ng=2
XP0 Y A VDD VDD sg13_lv_pmos m=1 w=2.24u l=130.00n ng=2
.ENDS

.subckt INV_X2 A Y VDD VSS
Xcore Y A VDD VSS sg13g2_inv_2
.ends INV_X2

* Logical cell INV_X4; official master sg13g2_inv_4
.SUBCKT sg13g2_inv_4 Y A VDD VSS
*.PININFO A:I Y:O VDD:B VSS:B
XP0 Y A VDD VDD sg13_lv_pmos m=1 w=4.48u l=130.00n ng=4
XN0 Y A VSS VSS sg13_lv_nmos m=1 w=2.96u l=130.00n ng=4
.ENDS

.subckt INV_X4 A Y VDD VSS
Xcore Y A VDD VSS sg13g2_inv_4
.ends INV_X4

* Logical cell BUF_X1; official master sg13g2_buf_1
.SUBCKT sg13g2_buf_1 X A VDD VSS
*.PININFO A:I X:O VDD:B VSS:B
XN0 net1 A VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XN1 X net1 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XP1 X net1 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP0 net1 A VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
.ENDS

.subckt BUF_X1 A Y VDD VSS
Xcore Y A VDD VSS sg13g2_buf_1
.ends BUF_X1

* Logical cell BUF_X2; official master sg13g2_buf_2
.SUBCKT sg13g2_buf_2 X A VDD VSS
*.PININFO A:I X:O VDD:B VSS:B
XN0 net1 A VSS VSS sg13_lv_nmos m=1 w=640.00n l=130.00n ng=1
XN1 X net1 VSS VSS sg13_lv_nmos m=1 w=1.48u l=130.00n ng=2
XP1 X net1 VDD VDD sg13_lv_pmos m=1 w=2.24u l=130.00n ng=2
XP0 net1 A VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
.ENDS

.subckt BUF_X2 A Y VDD VSS
Xcore Y A VDD VSS sg13g2_buf_2
.ends BUF_X2

* Logical cell NAND2; official master sg13g2_nand2_1
.SUBCKT sg13g2_nand2_1 Y A B VDD VSS
*.PININFO A:I B:I Y:O VDD:B VSS:B
XP1 Y B VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP0 Y A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XN1 net1 B VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN0 Y A net1 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
.ENDS

.subckt NAND2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_nand2_1
.ends NAND2

* Logical cell NAND3; official master sg13g2_nand3_1
.SUBCKT sg13g2_nand3_1 Y A B C VDD VSS
*.PININFO A:I B:I C:I Y:O VDD:B VSS:B
XP0 Y A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP1 Y B VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP2 Y C VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XN1 net2 B net3 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 net3 C VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN0 Y A net2 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
.ENDS

.subckt NAND3 A B C Y VDD VSS
Xcore Y A B C VDD VSS sg13g2_nand3_1
.ends NAND3

* Logical cell NOR2; official master sg13g2_nor2_1
.SUBCKT sg13g2_nor2_1 Y A B VDD VSS
*.PININFO A:I B:I Y:O VDD:B VSS:B
XN0 Y A VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 Y B VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XP0 net1 A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP1 Y B net1 VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
.ENDS

.subckt NOR2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_nor2_1
.ends NOR2

* Logical cell NOR3; official master sg13g2_nor3_1
.SUBCKT sg13g2_nor3_1 Y A B C VDD VSS
*.PININFO A:I B:I C:I Y:O VDD:B VSS:B
XP2 Y C net2 VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP1 net2 B net3 VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP0 net3 A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XN0 Y A VSS VSS sg13_lv_nmos m=1 w=770.00n l=130.00n ng=1
XN1 Y B VSS VSS sg13_lv_nmos m=1 w=770.00n l=130.00n ng=1
XN2 Y C VSS VSS sg13_lv_nmos m=1 w=770.00n l=130.00n ng=1
.ENDS

.subckt NOR3 A B C Y VDD VSS
Xcore Y A B C VDD VSS sg13g2_nor3_1
.ends NOR3

* Logical cell AND2; official master sg13g2_and2_1
.SUBCKT sg13g2_and2_1 X A B VDD VSS
*.PININFO A:I B:I X:O VDD:B VSS:B
XN0 net4 A net2 VSS sg13_lv_nmos m=1 w=640.00n l=130.00n ng=1
XN2 X net4 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 net2 B VSS VSS sg13_lv_nmos m=1 w=640.00n l=130.00n ng=1
XP0 net4 B VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP2 X net4 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP1 net4 A VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
.ENDS

.subckt AND2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_and2_1
.ends AND2

* Logical cell OR2; official master sg13g2_or2_1
.SUBCKT sg13g2_or2_1 X A B VDD VSS
*.PININFO A:I B:I X:O VDD:B VSS:B
XP1 net2 B net3 VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP0 net3 A VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP2 X net2 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XN1 net2 A VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XN0 net2 B VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XN2 X net2 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
.ENDS

.subckt OR2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_or2_1
.ends OR2

* Logical cell XOR2; official master sg13g2_xor2_1
.SUBCKT sg13g2_xor2_1 X A B VDD VSS
*.PININFO A:I B:I X:O VDD:B VSS:B
XN0 net1 A VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XN3 X B net3 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 X net1 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN4 net3 A VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 net1 B VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XP0 net6 A VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP1 net1 B net6 VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP2 net5 A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP4 net5 B VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP3 X net1 net5 VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
.ENDS

.subckt XOR2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_xor2_1
.ends XOR2

* Logical cell XNOR2; official master sg13g2_xnor2_1
.SUBCKT sg13g2_xnor2_1 Y A B VDD VSS
*.PININFO A:I B:I Y:O VDD:B VSS:B
XP4 Y net1 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP3 Y B net4 VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP2 net4 A VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP1 net1 B VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP0 net1 A VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XN3 Y net1 net3 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 net2 A VSS VSS sg13_lv_nmos m=1 w=640.00n l=130.00n ng=1
XN0 net1 B net2 VSS sg13_lv_nmos m=1 w=640.00n l=130.00n ng=1
XN4 net3 B VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 net3 A VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
.ENDS

.subckt XNOR2 A B Y VDD VSS
Xcore Y A B VDD VSS sg13g2_xnor2_1
.ends XNOR2

* Logical cell MUX2; official master sg13g2_mux2_1
.SUBCKT sg13g2_mux2_1 X A0 A1 S VDD VSS
*.PININFO A0:I A1:I S:I X:O VDD:B VSS:B
XP1 net4 S VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP5 X net6 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP4 net6 A1 net5 VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP0 Sb S VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP3 net5 Sb VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP2 net6 A0 net4 VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XN4 net3 S VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 net1 Sb VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN5 X net6 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN0 Sb S VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
XN3 net6 A1 net3 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 net6 A0 net1 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
.ENDS

.subckt MUX2 A B S Y VDD VSS
Xcore Y A B S VDD VSS sg13g2_mux2_1
.ends MUX2

* Logical cell DFF; official master sg13g2_dfrbp_1
.SUBCKT sg13g2_dfrbp_1 Q Q_N CLK D RESET_B VDD VSS
*.PININFO CLK:I D:I RESET_B:I Q:O Q_N:O VDD:B VSS:B
XN11 net12 net2 VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN10 net5 clkneg net12 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN12 net2 net5 net11 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN13 net11 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN14 Q_N net5 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN0 Db D net10 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN1 net10 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN4 Db clkneg net6 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN5 net6 clkpos net9 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN6 net9 net4 net8 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN7 net8 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN8 net4 net6 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 clkneg CLK VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN9 net4 clkpos net5 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN3 clkpos clkneg VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN16 Q net1 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN15 net1 net5 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XP11 net5 clkpos net3 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP12 net2 net5 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP13 net2 RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP14 Q_N net5 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP4 Db clkpos net6 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP0 Db RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP1 Db D VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP5 net7 net4 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP6 net6 clkneg net7 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP7 net6 RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP2 clkneg CLK VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP3 clkpos clkneg VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP8 net4 net6 VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP9 net4 clkneg net5 VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP16 Q net1 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP10 net3 net2 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP15 net1 net5 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
.ENDS

.subckt DFF D CLK Q VDD VSS
Xcore Q unused_qn CLK D VDD VDD VSS sg13g2_dfrbp_1
.ends DFF

* Logical cell DFFR; official master sg13g2_dfrbpq_1
.SUBCKT sg13g2_dfrbpq_1 Q CLK D RESET_B VDD VSS
*.PININFO CLK:I D:I RESET_B:I Q:O VDD:B VSS:B
XN11 net12 net2 VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN10 net5 clkneg net12 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN12 net2 net5 net11 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN13 net11 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN0 Db D net10 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN1 net10 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN4 Db clkneg net6 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN5 net6 clkpos net9 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN6 net9 net4 net8 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN7 net8 RESET_B VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN8 net4 net6 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 clkneg CLK VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN9 net4 clkpos net5 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN3 clkpos clkneg VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN15 Q net1 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN14 net1 net5 VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XP11 net5 clkpos net3 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP12 net2 net5 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP13 net2 RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP4 Db clkpos net6 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP0 Db RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP1 Db D VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP5 net7 net4 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP6 net6 clkneg net7 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP7 net6 RESET_B VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP2 clkneg CLK VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP3 clkpos clkneg VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP8 net4 net6 VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP9 net4 clkneg net5 VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP15 Q net1 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP10 net3 net2 VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP14 net1 net5 VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
.ENDS

.subckt DFFR D CLK RESET_B Q VDD VSS
Xcore Q CLK D RESET_B VDD VSS sg13g2_dfrbpq_1
.ends DFFR

* Logical cell DLATCH; official master sg13g2_dlhq_1
.SUBCKT sg13g2_dlhq_1 Q D GATE VDD VSS
*.PININFO D:I GATE:I Q:O VDD:B VSS:B
XP8 Q qint_b VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP6 qint GATE_BB net8 VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP7 qint_b qint VDD VDD sg13_lv_pmos m=1 w=1.12u l=130.00n ng=1
XP2 Db D VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP0 GATE_B GATE VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP1 GATE_BB GATE_B VDD VDD sg13_lv_pmos m=1 w=840.00n l=130.00n ng=1
XP5 net8 qint_b VDD VDD sg13_lv_pmos m=1 w=420.00n l=130.00n ng=1
XP4 net4 GATE_B qint VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XP3 net4 Db VDD VDD sg13_lv_pmos m=1 w=1.000u l=130.00n ng=1
XN0 GATE_B GATE VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN1 GATE_BB GATE_B VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN5 qint GATE_B net9 VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN8 Q qint_b VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN4 net7 Db VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN6 net9 qint_b VSS VSS sg13_lv_nmos m=1 w=420.00n l=130.00n ng=1
XN7 qint_b qint VSS VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN3 qint GATE_BB net7 VSS sg13_lv_nmos m=1 w=740.00n l=130.00n ng=1
XN2 Db D VSS VSS sg13_lv_nmos m=1 w=550.00n l=130.00n ng=1
.ENDS

.subckt DLATCH D GATE Q VDD VSS
Xcore Q D GATE VDD VSS sg13g2_dlhq_1
.ends DLATCH

* Logical cell TIEHI; official master sg13g2_tiehi
.SUBCKT sg13g2_tiehi L_HI VDD VSS
*.PININFO L_HI:O VDD:B VSS:B
XN1 net3 net2 VSS VSS sg13_lv_nmos m=1 w=795.00n l=130.00n ng=1
XN0 net1 net1 VSS VSS sg13_lv_nmos m=1 w=300n l=130.00n ng=1
XP1 L_HI net3 VDD VDD sg13_lv_pmos m=1 w=1.155u l=130.00n ng=1
XP0 net2 net1 VDD VDD sg13_lv_pmos m=1 w=660.0n l=130.00n ng=1
.ENDS

.subckt TIEHI Y VDD VSS
Xcore Y VDD VSS sg13g2_tiehi
.ends TIEHI

* Logical cell TIELO; official master sg13g2_tielo
.SUBCKT sg13g2_tielo L_LO VDD VSS
*.PININFO L_LO:O VDD:B VSS:B
XN0 net3 net2 VSS VSS sg13_lv_nmos m=1 w=385.00n l=130.00n ng=1
XN1 L_LO net1 VSS VSS sg13_lv_nmos m=1 w=880.0n l=130.00n ng=1
XP0 net2 net2 VDD VDD sg13_lv_pmos m=1 w=300n l=130.00n ng=1
XP1 net1 net3 VDD VDD sg13_lv_pmos m=1 w=1.045u l=130.00n ng=1
.ENDS

.subckt TIELO Y VDD VSS
Xcore Y VDD VSS sg13g2_tielo
.ends TIELO

* Logical cell TAP; official master sg13g2_fill_1
.SUBCKT sg13g2_fill_1 VDD VSS
*.PININFO VDD:B VSS:B
.ENDS

.subckt TAP VDD VSS
Xcore VDD VSS sg13g2_fill_1
.ends TAP

* Logical cell FILL; official master sg13g2_fill_2
.SUBCKT sg13g2_fill_2 VDD VSS
*.PININFO VDD:B VSS:B
.ENDS

.subckt FILL VDD VSS
Xcore VDD VSS sg13g2_fill_2
.ends FILL
