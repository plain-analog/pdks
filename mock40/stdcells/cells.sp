* OpenSTD BWP12T, portable pin aliases. See LICENSE.openpdk.
.subckt INV_X1 A Y VDD VSS
MN0 Y A VSS VSS nch W=0.565u L=0.04u
MP0 Y A VDD VDD pch W=0.685u L=0.04u
.ends INV_X1
.subckt INV_X2 A Y VDD VSS
MN0_m0 Y A VSS VSS nch W=0.565u L=0.04u
MN0_m1 Y A VSS VSS nch W=0.565u L=0.04u
MP0_m0 Y A VDD VDD pch W=0.685u L=0.04u
MP0_m1 Y A VDD VDD pch W=0.685u L=0.04u
.ends INV_X2
.subckt INV_X4 A Y VDD VSS
MN0_m0 Y A VSS VSS nch W=0.565u L=0.04u
MN0_m1 Y A VSS VSS nch W=0.565u L=0.04u
MN0_m2 Y A VSS VSS nch W=0.565u L=0.04u
MN0_m3 Y A VSS VSS nch W=0.565u L=0.04u
MP0_m0 Y A VDD VDD pch W=0.685u L=0.04u
MP0_m1 Y A VDD VDD pch W=0.685u L=0.04u
MP0_m2 Y A VDD VDD pch W=0.685u L=0.04u
MP0_m3 Y A VDD VDD pch W=0.685u L=0.04u
.ends INV_X4
.subckt BUF_X1 A Y VDD VSS
MN0 n1 A VSS VSS nch W=0.32u L=0.04u
MP0 n1 A VDD VDD pch W=0.415u L=0.04u
MN1 Y n1 VSS VSS nch W=0.565u L=0.04u
MP1 Y n1 VDD VDD pch W=0.685u L=0.04u
.ends BUF_X1
.subckt BUF_X2 A Y VDD VSS
MN0 n1 A VSS VSS nch W=0.565u L=0.04u
MP0 n1 A VDD VDD pch W=0.685u L=0.04u
MN1_m0 Y n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Y n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Y n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Y n1 VDD VDD pch W=0.685u L=0.04u
.ends BUF_X2
.subckt NAND2 A B Y VDD VSS
MN0 nn1 B VSS VSS nch W=0.645u L=0.04u
MN1 Y A nn1 VSS nch W=0.645u L=0.04u
MP0 Y B VDD VDD pch W=0.685u L=0.04u
MP1 Y A VDD VDD pch W=0.685u L=0.04u
.ends NAND2
.subckt NAND3 A B C Y VDD VSS
MN0 nn1 C VSS VSS nch W=0.715u L=0.04u
MN1 nn2 B nn1 VSS nch W=0.715u L=0.04u
MN2 Y A nn2 VSS nch W=0.715u L=0.04u
MP0 Y C VDD VDD pch W=0.685u L=0.04u
MP1 Y B VDD VDD pch W=0.685u L=0.04u
MP2 Y A VDD VDD pch W=0.685u L=0.04u
.ends NAND3
.subckt NOR2 A B Y VDD VSS
MN0 Y A VSS VSS nch W=0.565u L=0.04u
MN1 Y B VSS VSS nch W=0.565u L=0.04u
MP0 np1 B VDD VDD pch W=0.74u L=0.04u
MP1 Y A np1 VDD pch W=0.74u L=0.04u
.ends NOR2
.subckt NOR3 A B C Y VDD VSS
MN0 Y A VSS VSS nch W=0.565u L=0.04u
MN1 Y B VSS VSS nch W=0.565u L=0.04u
MN2 Y C VSS VSS nch W=0.565u L=0.04u
MP0 np1 C VDD VDD pch W=0.82u L=0.04u
MP1 np2 B np1 VDD pch W=0.82u L=0.04u
MP2 Y A np2 VDD pch W=0.82u L=0.04u
.ends NOR3
.subckt AND2 A B Y VDD VSS
MN0 nn1 B VSS VSS nch W=0.435u L=0.04u
MN1 n_int A nn1 VSS nch W=0.435u L=0.04u
MP0 n_int B VDD VDD pch W=0.415u L=0.04u
MP1 n_int A VDD VDD pch W=0.415u L=0.04u
MN_out Y n_int VSS VSS nch W=0.565u L=0.04u
MP_out Y n_int VDD VDD pch W=0.685u L=0.04u
.ends AND2
.subckt OR2 A B Y VDD VSS
MN0 n_int A VSS VSS nch W=0.32u L=0.04u
MN1 n_int B VSS VSS nch W=0.32u L=0.04u
MP0 np1 B VDD VDD pch W=0.565u L=0.04u
MP1 n_int A np1 VDD pch W=0.565u L=0.04u
MN_out Y n_int VSS VSS nch W=0.565u L=0.04u
MP_out Y n_int VDD VDD pch W=0.685u L=0.04u
.ends OR2
.subckt XOR2 A B Y VDD VSS
MN_a1 a1n A VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n B VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n B VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_x a1n a2n VSS nch W=0.435u L=0.04u
MP_tg0 n_x A a2n VDD pch W=0.565u L=0.04u
MN_tg1 n_x A a2b VSS nch W=0.435u L=0.04u
MP_tg1 n_x a1n a2b VDD pch W=0.565u L=0.04u
MN_out Y n_x VSS VSS nch W=0.565u L=0.04u
MP_out Y n_x VDD VDD pch W=0.685u L=0.04u
.ends XOR2
.subckt XNOR2 A B Y VDD VSS
MN_a1 a1n A VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n B VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n B VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_x a1n a2b VSS nch W=0.435u L=0.04u
MP_tg0 n_x A a2b VDD pch W=0.565u L=0.04u
MN_tg1 n_x A a2n VSS nch W=0.435u L=0.04u
MP_tg1 n_x a1n a2n VDD pch W=0.565u L=0.04u
MN_out Y n_x VSS VSS nch W=0.565u L=0.04u
MP_out Y n_x VDD VDD pch W=0.685u L=0.04u
.ends XNOR2
.subckt MUX2 A B S Y VDD VSS
MN_s sn S VSS VSS nch W=0.32u L=0.04u
MP_s sn S VDD VDD pch W=0.415u L=0.04u
MN_i0 i0n A VSS VSS nch W=0.32u L=0.04u
MP_i0 i0n A VDD VDD pch W=0.415u L=0.04u
MN_i1 i1n B VSS VSS nch W=0.32u L=0.04u
MP_i1 i1n B VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_m sn i0n VSS nch W=0.435u L=0.04u
MP_tg0 n_m S i0n VDD pch W=0.565u L=0.04u
MN_tg1 n_m S i1n VSS nch W=0.435u L=0.04u
MP_tg1 n_m sn i1n VDD pch W=0.565u L=0.04u
MN_out Y n_m VSS VSS nch W=0.565u L=0.04u
MP_out Y n_m VDD VDD pch W=0.685u L=0.04u
.ends MUX2
.subckt DFF D CLK Q VDD VSS
MN_c1 INCPB CLK VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CLK VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MN_m1 nm1 INCPB VSS VSS nch W=0.435u L=0.04u
MN_m2 d0 D nm1 VSS nch W=0.435u L=0.04u
MN_mi d1 d0 VSS VSS nch W=0.32u L=0.04u
MP_mi d1 d0 VDD VDD pch W=0.415u L=0.04u
MP_mf1 pmf d1 VDD VDD pch W=0.28u L=0.04u
MP_mf2 d0 INCPB pmf VDD pch W=0.28u L=0.04u
MN_mf1 nmf d1 VSS VSS nch W=0.245u L=0.04u
MN_mf2 d0 INCP nmf VSS nch W=0.245u L=0.04u
MP_tg d2 INCPB d1 VDD pch W=0.565u L=0.04u
MN_tg d2 INCP d1 VSS nch W=0.435u L=0.04u
MN_si n_slv d2 VSS VSS nch W=0.435u L=0.04u
MP_si n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ends DFF
.subckt DFFR D CLK RESET_B Q VDD VSS
MN_c1 INCPB CLK VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CLK VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 RESET_B VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 RESET_B VSS VSS nch W=0.435u L=0.04u
MN_m1 nm1 INCPB nm0 VSS nch W=0.435u L=0.04u
MN_m2 d0 D nm1 VSS nch W=0.435u L=0.04u
MN_mi d1 d0 VSS VSS nch W=0.32u L=0.04u
MP_mi d1 d0 VDD VDD pch W=0.415u L=0.04u
MP_mf1 pmf d1 VDD VDD pch W=0.28u L=0.04u
MP_mf2 d0 INCPB pmf VDD pch W=0.28u L=0.04u
MN_mf1 nmf d1 nm0 VSS nch W=0.245u L=0.04u
MN_mf2 d0 INCP nmf VSS nch W=0.245u L=0.04u
MP_tg d2 INCPB d1 VDD pch W=0.565u L=0.04u
MN_tg d2 INCP d1 VSS nch W=0.435u L=0.04u
MN_si0 nsi RESET_B VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv RESET_B VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ends DFFR
.subckt DLATCH D GATE Q VDD VSS
MN_e1 ENB GATE VSS VSS nch W=0.32u L=0.04u
MP_e1 ENB GATE VDD VDD pch W=0.415u L=0.04u
MN_e2 EN ENB VSS VSS nch W=0.32u L=0.04u
MP_e2 EN ENB VDD VDD pch W=0.415u L=0.04u
MN_tg d0 EN D VSS nch W=0.435u L=0.04u
MP_tg d0 ENB D VDD pch W=0.565u L=0.04u
MN_i1 n_slv d0 VSS VSS nch W=0.435u L=0.04u
MP_i1 n_slv d0 VDD VDD pch W=0.565u L=0.04u
MP_fb1 pfb n_slv VDD VDD pch W=0.28u L=0.04u
MP_fb2 d0 EN pfb VDD pch W=0.28u L=0.04u
MN_fb1 nfb n_slv VSS VSS nch W=0.245u L=0.04u
MN_fb2 d0 ENB nfb VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ends DLATCH
.subckt TIEHI Y VDD VSS
MN0 net_g net_g VSS VSS nch W=0.565u L=0.04u
MP0 Y net_g VDD VDD pch W=0.685u L=0.04u
.ends TIEHI
.subckt TIELO Y VDD VSS
MN0 Y net_g VSS VSS nch W=0.565u L=0.04u
MP0 net_g net_g VDD VDD pch W=0.685u L=0.04u
.ends TIELO
.subckt TAP VDD VSS
.ends TAP
.subckt FILL VDD VSS
.ends FILL
