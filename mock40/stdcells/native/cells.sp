.SUBCKT FILL1 VDD VSS
.ENDS FILL1

.SUBCKT FILL2 VDD VSS
.ENDS FILL2

.SUBCKT FILL4 VDD VSS
.ENDS FILL4

.SUBCKT FILL8 VDD VSS
.ENDS FILL8

.SUBCKT FILL16 VDD VSS
.ENDS FILL16

.SUBCKT DCAP4 VDD VSS
MN0_m0 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m1 VSS VDD VSS VSS nch W=0.435u L=0.06u
MP0_m0 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m1 VDD VSS VDD VDD pch W=0.565u L=0.06u
.ENDS DCAP4

.SUBCKT DCAP8 VDD VSS
MN0_m0 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m1 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m2 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m3 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m4 VSS VDD VSS VSS nch W=0.435u L=0.06u
MN0_m5 VSS VDD VSS VSS nch W=0.435u L=0.06u
MP0_m0 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m1 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m2 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m3 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m4 VDD VSS VDD VDD pch W=0.565u L=0.06u
MP0_m5 VDD VSS VDD VDD pch W=0.565u L=0.06u
.ENDS DCAP8

.SUBCKT TAPCELL VDD VSS
.ENDS TAPCELL

.SUBCKT TIEH Z VDD VSS
MN0 net_g net_g VSS VSS nch W=0.565u L=0.04u
MP0 Z net_g VDD VDD pch W=0.685u L=0.04u
.ENDS TIEH

.SUBCKT TIEL ZN VDD VSS
MN0 ZN net_g VSS VSS nch W=0.565u L=0.04u
MP0 net_g net_g VDD VDD pch W=0.685u L=0.04u
.ENDS TIEL

.SUBCKT INVD1 I ZN VDD VSS
MN0 ZN I VSS VSS nch W=0.565u L=0.04u
MP0 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS INVD1

.SUBCKT INVD2 I ZN VDD VSS
MN0_m0 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN I VSS VSS nch W=0.565u L=0.04u
MP0_m0 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS INVD2

.SUBCKT INVD4 I ZN VDD VSS
MN0_m0 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m2 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m3 ZN I VSS VSS nch W=0.565u L=0.04u
MP0_m0 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m2 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m3 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS INVD4

.SUBCKT INVD8 I ZN VDD VSS
MN0_m0 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m2 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m3 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m4 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m5 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m6 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m7 ZN I VSS VSS nch W=0.565u L=0.04u
MP0_m0 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m2 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m3 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m4 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m5 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m6 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m7 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS INVD8

.SUBCKT CKND1 I ZN VDD VSS
MN0 ZN I VSS VSS nch W=0.565u L=0.04u
MP0 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS CKND1

.SUBCKT CKND2 I ZN VDD VSS
MN0_m0 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN I VSS VSS nch W=0.565u L=0.04u
MP0_m0 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS CKND2

.SUBCKT CKND4 I ZN VDD VSS
MN0_m0 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m2 ZN I VSS VSS nch W=0.565u L=0.04u
MN0_m3 ZN I VSS VSS nch W=0.565u L=0.04u
MP0_m0 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m2 ZN I VDD VDD pch W=0.685u L=0.04u
MP0_m3 ZN I VDD VDD pch W=0.685u L=0.04u
.ENDS CKND4

.SUBCKT BUFFD1 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.32u L=0.04u
MP0 n1 I VDD VDD pch W=0.415u L=0.04u
MN1 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS BUFFD1

.SUBCKT BUFFD2 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.565u L=0.04u
MP0 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS BUFFD2

.SUBCKT BUFFD4 I Z VDD VSS
MN0_m0 n1 I VSS VSS nch W=0.565u L=0.04u
MN0_m1 n1 I VSS VSS nch W=0.565u L=0.04u
MP0_m0 n1 I VDD VDD pch W=0.685u L=0.04u
MP0_m1 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m2 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m3 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m2 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m3 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS BUFFD4

.SUBCKT BUFFD8 I Z VDD VSS
MN0_m0 n1 I VSS VSS nch W=0.565u L=0.04u
MN0_m1 n1 I VSS VSS nch W=0.565u L=0.04u
MP0_m0 n1 I VDD VDD pch W=0.685u L=0.04u
MP0_m1 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m2 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m3 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m4 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m5 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m6 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m7 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m2 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m3 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m4 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m5 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m6 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m7 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS BUFFD8

.SUBCKT CKBD2 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.565u L=0.04u
MP0 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS CKBD2

.SUBCKT CKBD4 I Z VDD VSS
MN0_m0 n1 I VSS VSS nch W=0.565u L=0.04u
MN0_m1 n1 I VSS VSS nch W=0.565u L=0.04u
MP0_m0 n1 I VDD VDD pch W=0.685u L=0.04u
MP0_m1 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m2 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m3 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m2 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m3 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS CKBD4

.SUBCKT CKBD8 I Z VDD VSS
MN0_m0 n1 I VSS VSS nch W=0.565u L=0.04u
MN0_m1 n1 I VSS VSS nch W=0.565u L=0.04u
MP0_m0 n1 I VDD VDD pch W=0.685u L=0.04u
MP0_m1 n1 I VDD VDD pch W=0.685u L=0.04u
MN1_m0 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m1 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m2 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m3 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m4 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m5 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m6 Z n1 VSS VSS nch W=0.565u L=0.04u
MN1_m7 Z n1 VSS VSS nch W=0.565u L=0.04u
MP1_m0 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m2 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m3 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m4 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m5 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m6 Z n1 VDD VDD pch W=0.685u L=0.04u
MP1_m7 Z n1 VDD VDD pch W=0.685u L=0.04u
.ENDS CKBD8

.SUBCKT CKLNQD1 TE E CP Q VDD VSS
MN_c1 cpn CP VSS VSS nch W=0.32u L=0.04u
MP_c1 cpn CP VDD VDD pch W=0.415u L=0.04u
MN_c2 cpb cpn VSS VSS nch W=0.32u L=0.04u
MP_c2 cpb cpn VDD VDD pch W=0.415u L=0.04u
MN_e0 en_n E VSS VSS nch W=0.32u L=0.04u
MN_e1 en_n TE VSS VSS nch W=0.32u L=0.04u
MP_e0 nep E VDD VDD pch W=0.74u L=0.04u
MP_e1 en_n TE nep VDD pch W=0.74u L=0.04u
MN_tg lat_n cpn en_n VSS nch W=0.435u L=0.04u
MP_tg lat_n cpb en_n VDD pch W=0.565u L=0.04u
MN_li lat_q lat_n VSS VSS nch W=0.435u L=0.04u
MP_li lat_q lat_n VDD VDD pch W=0.565u L=0.04u
MP_fb1 pfb lat_q VDD VDD pch W=0.28u L=0.04u
MP_fb2 lat_n cpn pfb VDD pch W=0.28u L=0.04u
MN_fb1 nfb lat_q VSS VSS nch W=0.245u L=0.04u
MN_fb2 lat_n cpb nfb VSS nch W=0.245u L=0.04u
MN_g0 ng0 lat_q VSS VSS nch W=0.645u L=0.04u
MN_g1 gn CP ng0 VSS nch W=0.645u L=0.04u
MP_g0 gn CP VDD VDD pch W=0.565u L=0.04u
MP_g1 gn lat_q VDD VDD pch W=0.565u L=0.04u
MN_out Q gn VSS VSS nch W=0.565u L=0.04u
MP_out Q gn VDD VDD pch W=0.685u L=0.04u
.ENDS CKLNQD1

.SUBCKT CKLNQD2 TE E CP Q VDD VSS
MN_c1 cpn CP VSS VSS nch W=0.32u L=0.04u
MP_c1 cpn CP VDD VDD pch W=0.415u L=0.04u
MN_c2 cpb cpn VSS VSS nch W=0.32u L=0.04u
MP_c2 cpb cpn VDD VDD pch W=0.415u L=0.04u
MN_e0 en_n E VSS VSS nch W=0.32u L=0.04u
MN_e1 en_n TE VSS VSS nch W=0.32u L=0.04u
MP_e0 nep E VDD VDD pch W=0.74u L=0.04u
MP_e1 en_n TE nep VDD pch W=0.74u L=0.04u
MN_tg lat_n cpn en_n VSS nch W=0.435u L=0.04u
MP_tg lat_n cpb en_n VDD pch W=0.565u L=0.04u
MN_li lat_q lat_n VSS VSS nch W=0.435u L=0.04u
MP_li lat_q lat_n VDD VDD pch W=0.565u L=0.04u
MP_fb1 pfb lat_q VDD VDD pch W=0.28u L=0.04u
MP_fb2 lat_n cpn pfb VDD pch W=0.28u L=0.04u
MN_fb1 nfb lat_q VSS VSS nch W=0.245u L=0.04u
MN_fb2 lat_n cpb nfb VSS nch W=0.245u L=0.04u
MN_g0 ng0 lat_q VSS VSS nch W=0.645u L=0.04u
MN_g1 gn CP ng0 VSS nch W=0.645u L=0.04u
MP_g0 gn CP VDD VDD pch W=0.565u L=0.04u
MP_g1 gn lat_q VDD VDD pch W=0.565u L=0.04u
MN_out_m0 Q gn VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Q gn VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Q gn VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Q gn VDD VDD pch W=0.685u L=0.04u
.ENDS CKLNQD2

.SUBCKT DLY1D1 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.32u L=0.04u
MP0 n1 I VDD VDD pch W=0.415u L=0.04u
MN1 n2 n1 VSS VSS nch W=0.19u L=0.06u
MP1 n2 n1 VDD VDD pch W=0.22u L=0.06u
MN2 n3 n2 VSS VSS nch W=0.19u L=0.06u
MP2 n3 n2 VDD VDD pch W=0.22u L=0.06u
MN3 Z n3 VSS VSS nch W=0.565u L=0.04u
MP3 Z n3 VDD VDD pch W=0.685u L=0.04u
.ENDS DLY1D1

.SUBCKT DLY2D1 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.32u L=0.04u
MP0 n1 I VDD VDD pch W=0.415u L=0.04u
MN1 n2 n1 VSS VSS nch W=0.19u L=0.06u
MP1 n2 n1 VDD VDD pch W=0.22u L=0.06u
MN2 n3 n2 VSS VSS nch W=0.19u L=0.06u
MP2 n3 n2 VDD VDD pch W=0.22u L=0.06u
MN3 n4 n3 VSS VSS nch W=0.19u L=0.06u
MP3 n4 n3 VDD VDD pch W=0.22u L=0.06u
MN4 n5 n4 VSS VSS nch W=0.19u L=0.06u
MP4 n5 n4 VDD VDD pch W=0.22u L=0.06u
MN5 Z n5 VSS VSS nch W=0.565u L=0.04u
MP5 Z n5 VDD VDD pch W=0.685u L=0.04u
.ENDS DLY2D1

.SUBCKT DLY4D1 I Z VDD VSS
MN0 n1 I VSS VSS nch W=0.32u L=0.04u
MP0 n1 I VDD VDD pch W=0.415u L=0.04u
MN1 n2 n1 VSS VSS nch W=0.19u L=0.06u
MP1 n2 n1 VDD VDD pch W=0.22u L=0.06u
MN2 n3 n2 VSS VSS nch W=0.19u L=0.06u
MP2 n3 n2 VDD VDD pch W=0.22u L=0.06u
MN3 n4 n3 VSS VSS nch W=0.19u L=0.06u
MP3 n4 n3 VDD VDD pch W=0.22u L=0.06u
MN4 n5 n4 VSS VSS nch W=0.19u L=0.06u
MP4 n5 n4 VDD VDD pch W=0.22u L=0.06u
MN5 n6 n5 VSS VSS nch W=0.19u L=0.06u
MP5 n6 n5 VDD VDD pch W=0.22u L=0.06u
MN6 n7 n6 VSS VSS nch W=0.19u L=0.06u
MP6 n7 n6 VDD VDD pch W=0.22u L=0.06u
MN7 Z n7 VSS VSS nch W=0.565u L=0.04u
MP7 Z n7 VDD VDD pch W=0.685u L=0.04u
.ENDS DLY4D1

.SUBCKT ND2D1 A1 A2 ZN VDD VSS
MN0 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN1 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MP0 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP1 ZN A1 VDD VDD pch W=0.685u L=0.04u
.ENDS ND2D1

.SUBCKT ND2D2 A1 A2 ZN VDD VSS
MN0_m0 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN0_m1 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN1_m0 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MN1_m1 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MP0_m0 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP1_m0 ZN A1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 ZN A1 VDD VDD pch W=0.685u L=0.04u
.ENDS ND2D2

.SUBCKT ND2D4 A1 A2 ZN VDD VSS
MN0_m0 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN0_m1 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN0_m2 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN0_m3 nn1 A2 VSS VSS nch W=0.645u L=0.04u
MN1_m0 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MN1_m1 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MN1_m2 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MN1_m3 ZN A1 nn1 VSS nch W=0.645u L=0.04u
MP0_m0 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP0_m1 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP0_m2 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP0_m3 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP1_m0 ZN A1 VDD VDD pch W=0.685u L=0.04u
MP1_m1 ZN A1 VDD VDD pch W=0.685u L=0.04u
MP1_m2 ZN A1 VDD VDD pch W=0.685u L=0.04u
MP1_m3 ZN A1 VDD VDD pch W=0.685u L=0.04u
.ENDS ND2D4

.SUBCKT ND3D1 A1 A2 A3 ZN VDD VSS
MN0 nn1 A3 VSS VSS nch W=0.715u L=0.04u
MN1 nn2 A2 nn1 VSS nch W=0.715u L=0.04u
MN2 ZN A1 nn2 VSS nch W=0.715u L=0.04u
MP0 ZN A3 VDD VDD pch W=0.685u L=0.04u
MP1 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP2 ZN A1 VDD VDD pch W=0.685u L=0.04u
.ENDS ND3D1

.SUBCKT ND4D1 A1 A2 A3 A4 ZN VDD VSS
MN0 nn1 A4 VSS VSS nch W=0.785u L=0.04u
MN1 nn2 A3 nn1 VSS nch W=0.785u L=0.04u
MN2 nn3 A2 nn2 VSS nch W=0.785u L=0.04u
MN3 ZN A1 nn3 VSS nch W=0.785u L=0.04u
MP0 ZN A4 VDD VDD pch W=0.685u L=0.04u
MP1 ZN A3 VDD VDD pch W=0.685u L=0.04u
MP2 ZN A2 VDD VDD pch W=0.685u L=0.04u
MP3 ZN A1 VDD VDD pch W=0.685u L=0.04u
.ENDS ND4D1

.SUBCKT NR2D1 A1 A2 ZN VDD VSS
MN0 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN1 ZN A2 VSS VSS nch W=0.565u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP1 ZN A1 np1 VDD pch W=0.74u L=0.04u
.ENDS NR2D1

.SUBCKT NR2D2 A1 A2 ZN VDD VSS
MN0_m0 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN1_m0 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN1_m1 ZN A2 VSS VSS nch W=0.565u L=0.04u
MP0_m0 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP0_m1 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP1_m0 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP1_m1 ZN A1 np1 VDD pch W=0.74u L=0.04u
.ENDS NR2D2

.SUBCKT NR2D4 A1 A2 ZN VDD VSS
MN0_m0 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN0_m1 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN0_m2 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN0_m3 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN1_m0 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN1_m1 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN1_m2 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN1_m3 ZN A2 VSS VSS nch W=0.565u L=0.04u
MP0_m0 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP0_m1 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP0_m2 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP0_m3 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP1_m0 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP1_m1 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP1_m2 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP1_m3 ZN A1 np1 VDD pch W=0.74u L=0.04u
.ENDS NR2D4

.SUBCKT NR3D1 A1 A2 A3 ZN VDD VSS
MN0 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN1 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN2 ZN A3 VSS VSS nch W=0.565u L=0.04u
MP0 np1 A3 VDD VDD pch W=0.82u L=0.04u
MP1 np2 A2 np1 VDD pch W=0.82u L=0.04u
MP2 ZN A1 np2 VDD pch W=0.82u L=0.04u
.ENDS NR3D1

.SUBCKT NR4D1 A1 A2 A3 A4 ZN VDD VSS
MN0 ZN A1 VSS VSS nch W=0.565u L=0.04u
MN1 ZN A2 VSS VSS nch W=0.565u L=0.04u
MN2 ZN A3 VSS VSS nch W=0.565u L=0.04u
MN3 ZN A4 VSS VSS nch W=0.565u L=0.04u
MP0 np1 A4 VDD VDD pch W=0.9u L=0.04u
MP1 np2 A3 np1 VDD pch W=0.9u L=0.04u
MP2 np3 A2 np2 VDD pch W=0.9u L=0.04u
MP3 ZN A1 np3 VDD pch W=0.9u L=0.04u
.ENDS NR4D1

.SUBCKT AN2D1 A1 A2 Z VDD VSS
MN0 nn1 A2 VSS VSS nch W=0.435u L=0.04u
MN1 n_int A1 nn1 VSS nch W=0.435u L=0.04u
MP0 n_int A2 VDD VDD pch W=0.415u L=0.04u
MP1 n_int A1 VDD VDD pch W=0.415u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS AN2D1

.SUBCKT AN2D2 A1 A2 Z VDD VSS
MN0 nn1 A2 VSS VSS nch W=0.565u L=0.04u
MN1 n_int A1 nn1 VSS nch W=0.565u L=0.04u
MP0 n_int A2 VDD VDD pch W=0.565u L=0.04u
MP1 n_int A1 VDD VDD pch W=0.565u L=0.04u
MN_out_m0 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS AN2D2

.SUBCKT AN2D4 A1 A2 Z VDD VSS
MN0 nn1 A2 VSS VSS nch W=0.565u L=0.04u
MN1 n_int A1 nn1 VSS nch W=0.565u L=0.04u
MP0 n_int A2 VDD VDD pch W=0.565u L=0.04u
MP1 n_int A1 VDD VDD pch W=0.565u L=0.04u
MN_out_m0 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m2 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m3 Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m2 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m3 Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS AN2D4

.SUBCKT AN3D1 A1 A2 A3 Z VDD VSS
MN0 nn1 A3 VSS VSS nch W=0.435u L=0.04u
MN1 nn2 A2 nn1 VSS nch W=0.435u L=0.04u
MN2 n_int A1 nn2 VSS nch W=0.435u L=0.04u
MP0 n_int A3 VDD VDD pch W=0.415u L=0.04u
MP1 n_int A2 VDD VDD pch W=0.415u L=0.04u
MP2 n_int A1 VDD VDD pch W=0.415u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS AN3D1

.SUBCKT AN4D1 A1 A2 A3 A4 Z VDD VSS
MN0 nn1 A4 VSS VSS nch W=0.435u L=0.04u
MN1 nn2 A3 nn1 VSS nch W=0.435u L=0.04u
MN2 nn3 A2 nn2 VSS nch W=0.435u L=0.04u
MN3 n_int A1 nn3 VSS nch W=0.435u L=0.04u
MP0 n_int A4 VDD VDD pch W=0.415u L=0.04u
MP1 n_int A3 VDD VDD pch W=0.415u L=0.04u
MP2 n_int A2 VDD VDD pch W=0.415u L=0.04u
MP3 n_int A1 VDD VDD pch W=0.415u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS AN4D1

.SUBCKT OR2D1 A1 A2 Z VDD VSS
MN0 n_int A1 VSS VSS nch W=0.32u L=0.04u
MN1 n_int A2 VSS VSS nch W=0.32u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.565u L=0.04u
MP1 n_int A1 np1 VDD pch W=0.565u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS OR2D1

.SUBCKT OR2D2 A1 A2 Z VDD VSS
MN0 n_int A1 VSS VSS nch W=0.435u L=0.04u
MN1 n_int A2 VSS VSS nch W=0.435u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.685u L=0.04u
MP1 n_int A1 np1 VDD pch W=0.685u L=0.04u
MN_out_m0 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS OR2D2

.SUBCKT OR2D4 A1 A2 Z VDD VSS
MN0 n_int A1 VSS VSS nch W=0.435u L=0.04u
MN1 n_int A2 VSS VSS nch W=0.435u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.685u L=0.04u
MP1 n_int A1 np1 VDD pch W=0.685u L=0.04u
MN_out_m0 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m2 Z n_int VSS VSS nch W=0.565u L=0.04u
MN_out_m3 Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m2 Z n_int VDD VDD pch W=0.685u L=0.04u
MP_out_m3 Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS OR2D4

.SUBCKT OR3D1 A1 A2 A3 Z VDD VSS
MN0 n_int A1 VSS VSS nch W=0.32u L=0.04u
MN1 n_int A2 VSS VSS nch W=0.32u L=0.04u
MN2 n_int A3 VSS VSS nch W=0.32u L=0.04u
MP0 np1 A3 VDD VDD pch W=0.565u L=0.04u
MP1 np2 A2 np1 VDD pch W=0.565u L=0.04u
MP2 n_int A1 np2 VDD pch W=0.565u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS OR3D1

.SUBCKT OR4D1 A1 A2 A3 A4 Z VDD VSS
MN0 n_int A1 VSS VSS nch W=0.32u L=0.04u
MN1 n_int A2 VSS VSS nch W=0.32u L=0.04u
MN2 n_int A3 VSS VSS nch W=0.32u L=0.04u
MN3 n_int A4 VSS VSS nch W=0.32u L=0.04u
MP0 np1 A4 VDD VDD pch W=0.565u L=0.04u
MP1 np2 A3 np1 VDD pch W=0.565u L=0.04u
MP2 np3 A2 np2 VDD pch W=0.565u L=0.04u
MP3 n_int A1 np3 VDD pch W=0.565u L=0.04u
MN_out Z n_int VSS VSS nch W=0.565u L=0.04u
MP_out Z n_int VDD VDD pch W=0.685u L=0.04u
.ENDS OR4D1

.SUBCKT IND2D1 A1 B1 ZN VDD VSS
MN_inv a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_inv a1n A1 VDD VDD pch W=0.415u L=0.04u
MN0 nn1 B1 VSS VSS nch W=0.645u L=0.04u
MN1 ZN a1n nn1 VSS nch W=0.645u L=0.04u
MP0 ZN B1 VDD VDD pch W=0.685u L=0.04u
MP1 ZN a1n VDD VDD pch W=0.685u L=0.04u
.ENDS IND2D1

.SUBCKT INR2D1 A1 B1 ZN VDD VSS
MN_inv a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_inv a1n A1 VDD VDD pch W=0.415u L=0.04u
MN0 ZN a1n VSS VSS nch W=0.565u L=0.04u
MN1 ZN B1 VSS VSS nch W=0.565u L=0.04u
MP0 np1 B1 VDD VDD pch W=0.74u L=0.04u
MP1 ZN a1n np1 VDD pch W=0.74u L=0.04u
.ENDS INR2D1

.SUBCKT AOI21D1 A1 A2 B ZN VDD VSS
MN0 n_a A2 VSS VSS nch W=0.645u L=0.04u
MN1 ZN A1 n_a VSS nch W=0.645u L=0.04u
MN2 ZN B VSS VSS nch W=0.565u L=0.04u
MP0 n_p B VDD VDD pch W=0.74u L=0.04u
MP1 ZN A2 n_p VDD pch W=0.74u L=0.04u
MP2 ZN A1 n_p VDD pch W=0.74u L=0.04u
.ENDS AOI21D1

.SUBCKT AOI22D1 A1 A2 B1 B2 ZN VDD VSS
MN0 n_a A2 VSS VSS nch W=0.645u L=0.04u
MN1 ZN A1 n_a VSS nch W=0.645u L=0.04u
MN2 n_b B2 VSS VSS nch W=0.645u L=0.04u
MN3 ZN B1 n_b VSS nch W=0.645u L=0.04u
MP0 n_p A1 VDD VDD pch W=0.74u L=0.04u
MP1 n_p A2 VDD VDD pch W=0.74u L=0.04u
MP2 ZN B1 n_p VDD pch W=0.74u L=0.04u
MP3 ZN B2 n_p VDD pch W=0.74u L=0.04u
.ENDS AOI22D1

.SUBCKT AOI211D1 A1 A2 B C ZN VDD VSS
MN0 n_a A2 VSS VSS nch W=0.645u L=0.04u
MN1 ZN A1 n_a VSS nch W=0.645u L=0.04u
MN2 ZN B VSS VSS nch W=0.565u L=0.04u
MN3 ZN C VSS VSS nch W=0.565u L=0.04u
MP0 np1 C VDD VDD pch W=0.82u L=0.04u
MP1 np2 B np1 VDD pch W=0.82u L=0.04u
MP2 ZN A1 np2 VDD pch W=0.82u L=0.04u
MP3 ZN A2 np2 VDD pch W=0.82u L=0.04u
.ENDS AOI211D1

.SUBCKT OAI21D1 A1 A2 B ZN VDD VSS
MN0 n_n B VSS VSS nch W=0.645u L=0.04u
MN1 ZN A1 n_n VSS nch W=0.645u L=0.04u
MN2 ZN A2 n_n VSS nch W=0.645u L=0.04u
MP0 ZN B VDD VDD pch W=0.685u L=0.04u
MP1 n_p A2 VDD VDD pch W=0.74u L=0.04u
MP2 ZN A1 n_p VDD pch W=0.74u L=0.04u
.ENDS OAI21D1

.SUBCKT OAI22D1 A1 A2 B1 B2 ZN VDD VSS
MN0 n_n B1 VSS VSS nch W=0.645u L=0.04u
MN1 n_n B2 VSS VSS nch W=0.645u L=0.04u
MN2 ZN A1 n_n VSS nch W=0.645u L=0.04u
MN3 ZN A2 n_n VSS nch W=0.645u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP1 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP2 np2 B2 VDD VDD pch W=0.74u L=0.04u
MP3 ZN B1 np2 VDD pch W=0.74u L=0.04u
.ENDS OAI22D1

.SUBCKT OAI211D1 A1 A2 B C ZN VDD VSS
MN0 nn1 C VSS VSS nch W=0.715u L=0.04u
MN1 nn2 B nn1 VSS nch W=0.715u L=0.04u
MN2 ZN A1 nn2 VSS nch W=0.715u L=0.04u
MN3 ZN A2 nn2 VSS nch W=0.715u L=0.04u
MP0 np1 A2 VDD VDD pch W=0.74u L=0.04u
MP1 ZN A1 np1 VDD pch W=0.74u L=0.04u
MP2 ZN B VDD VDD pch W=0.685u L=0.04u
MP3 ZN C VDD VDD pch W=0.685u L=0.04u
.ENDS OAI211D1

.SUBCKT AO21D1 A1 A2 B Z VDD VSS
MN0 n_a A2 VSS VSS nch W=0.435u L=0.04u
MN1 zn_i A1 n_a VSS nch W=0.435u L=0.04u
MN2 zn_i B VSS VSS nch W=0.32u L=0.04u
MP0 n_p B VDD VDD pch W=0.565u L=0.04u
MP1 zn_i A2 n_p VDD pch W=0.565u L=0.04u
MP2 zn_i A1 n_p VDD pch W=0.565u L=0.04u
MN_out Z zn_i VSS VSS nch W=0.565u L=0.04u
MP_out Z zn_i VDD VDD pch W=0.685u L=0.04u
.ENDS AO21D1

.SUBCKT OA21D1 A1 A2 B Z VDD VSS
MN0 n_n B VSS VSS nch W=0.435u L=0.04u
MN1 zn_i A1 n_n VSS nch W=0.435u L=0.04u
MN2 zn_i A2 n_n VSS nch W=0.435u L=0.04u
MP0 zn_i B VDD VDD pch W=0.415u L=0.04u
MP1 n_p A2 VDD VDD pch W=0.565u L=0.04u
MP2 zn_i A1 n_p VDD pch W=0.565u L=0.04u
MN_out Z zn_i VSS VSS nch W=0.565u L=0.04u
MP_out Z zn_i VDD VDD pch W=0.685u L=0.04u
.ENDS OA21D1

.SUBCKT XOR2D1 A1 A2 Z VDD VSS
MN_a1 a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A1 VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n A2 VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n A2 VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_x a1n a2n VSS nch W=0.435u L=0.04u
MP_tg0 n_x A1 a2n VDD pch W=0.565u L=0.04u
MN_tg1 n_x A1 a2b VSS nch W=0.435u L=0.04u
MP_tg1 n_x a1n a2b VDD pch W=0.565u L=0.04u
MN_out Z n_x VSS VSS nch W=0.565u L=0.04u
MP_out Z n_x VDD VDD pch W=0.685u L=0.04u
.ENDS XOR2D1

.SUBCKT XOR2D2 A1 A2 Z VDD VSS
MN_a1 a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A1 VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n A2 VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n A2 VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_x a1n a2n VSS nch W=0.435u L=0.04u
MP_tg0 n_x A1 a2n VDD pch W=0.565u L=0.04u
MN_tg1 n_x A1 a2b VSS nch W=0.435u L=0.04u
MP_tg1 n_x a1n a2b VDD pch W=0.565u L=0.04u
MN_out_m0 Z n_x VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_x VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_x VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_x VDD VDD pch W=0.685u L=0.04u
.ENDS XOR2D2

.SUBCKT XNOR2D1 A1 A2 ZN VDD VSS
MN_a1 a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A1 VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n A2 VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n A2 VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_x a1n a2b VSS nch W=0.435u L=0.04u
MP_tg0 n_x A1 a2b VDD pch W=0.565u L=0.04u
MN_tg1 n_x A1 a2n VSS nch W=0.435u L=0.04u
MP_tg1 n_x a1n a2n VDD pch W=0.565u L=0.04u
MN_out ZN n_x VSS VSS nch W=0.565u L=0.04u
MP_out ZN n_x VDD VDD pch W=0.685u L=0.04u
.ENDS XNOR2D1

.SUBCKT MUX2D1 I0 I1 S Z VDD VSS
MN_s sn S VSS VSS nch W=0.32u L=0.04u
MP_s sn S VDD VDD pch W=0.415u L=0.04u
MN_i0 i0n I0 VSS VSS nch W=0.32u L=0.04u
MP_i0 i0n I0 VDD VDD pch W=0.415u L=0.04u
MN_i1 i1n I1 VSS VSS nch W=0.32u L=0.04u
MP_i1 i1n I1 VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_m sn i0n VSS nch W=0.435u L=0.04u
MP_tg0 n_m S i0n VDD pch W=0.565u L=0.04u
MN_tg1 n_m S i1n VSS nch W=0.435u L=0.04u
MP_tg1 n_m sn i1n VDD pch W=0.565u L=0.04u
MN_out Z n_m VSS VSS nch W=0.565u L=0.04u
MP_out Z n_m VDD VDD pch W=0.685u L=0.04u
.ENDS MUX2D1

.SUBCKT MUX2D2 I0 I1 S Z VDD VSS
MN_s sn S VSS VSS nch W=0.32u L=0.04u
MP_s sn S VDD VDD pch W=0.415u L=0.04u
MN_i0 i0n I0 VSS VSS nch W=0.32u L=0.04u
MP_i0 i0n I0 VDD VDD pch W=0.415u L=0.04u
MN_i1 i1n I1 VSS VSS nch W=0.32u L=0.04u
MP_i1 i1n I1 VDD VDD pch W=0.415u L=0.04u
MN_tg0 n_m sn i0n VSS nch W=0.435u L=0.04u
MP_tg0 n_m S i0n VDD pch W=0.565u L=0.04u
MN_tg1 n_m S i1n VSS nch W=0.435u L=0.04u
MP_tg1 n_m sn i1n VDD pch W=0.565u L=0.04u
MN_out_m0 Z n_m VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Z n_m VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Z n_m VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Z n_m VDD VDD pch W=0.685u L=0.04u
.ENDS MUX2D2

.SUBCKT MUX2ND1 I0 I1 S ZN VDD VSS
MN_s sn S VSS VSS nch W=0.32u L=0.04u
MP_s sn S VDD VDD pch W=0.415u L=0.04u
MN_0a n0n sn VSS VSS nch W=0.645u L=0.04u
MN_0b ZN I0 n0n VSS nch W=0.645u L=0.04u
MP_0a n0p S VDD VDD pch W=0.74u L=0.04u
MP_0b ZN I0 n0p VDD pch W=0.74u L=0.04u
MN_1a n1n S VSS VSS nch W=0.645u L=0.04u
MN_1b ZN I1 n1n VSS nch W=0.645u L=0.04u
MP_1a n1p sn VDD VDD pch W=0.74u L=0.04u
MP_1b ZN I1 n1p VDD pch W=0.74u L=0.04u
.ENDS MUX2ND1

.SUBCKT XOR3D1 A1 A2 A3 Z VDD VSS
MN_a1 a1n A1 VSS VSS nch W=0.32u L=0.04u
MP_a1 a1n A1 VDD VDD pch W=0.415u L=0.04u
MN_a2 a2n A2 VSS VSS nch W=0.435u L=0.04u
MP_a2 a2n A2 VDD VDD pch W=0.565u L=0.04u
MN_a2b a2b a2n VSS VSS nch W=0.32u L=0.04u
MP_a2b a2b a2n VDD VDD pch W=0.415u L=0.04u
MN_tg0 x12n a1n a2n VSS nch W=0.435u L=0.04u
MP_tg0 x12n A1 a2n VDD pch W=0.565u L=0.04u
MN_tg1 x12n A1 a2b VSS nch W=0.435u L=0.04u
MP_tg1 x12n a1n a2b VDD pch W=0.565u L=0.04u
MN_x12 x12 x12n VSS VSS nch W=0.435u L=0.04u
MP_x12 x12 x12n VDD VDD pch W=0.565u L=0.04u
MN_a3 a3n A3 VSS VSS nch W=0.435u L=0.04u
MP_a3 a3n A3 VDD VDD pch W=0.565u L=0.04u
MN_a3b a3b a3n VSS VSS nch W=0.32u L=0.04u
MP_a3b a3b a3n VDD VDD pch W=0.415u L=0.04u
MN_tg2 zn_i x12n a3n VSS nch W=0.435u L=0.04u
MP_tg2 zn_i x12 a3n VDD pch W=0.565u L=0.04u
MN_tg3 zn_i x12 a3b VSS nch W=0.435u L=0.04u
MP_tg3 zn_i x12n a3b VDD pch W=0.565u L=0.04u
MN_out Z zn_i VSS VSS nch W=0.565u L=0.04u
MP_out Z zn_i VDD VDD pch W=0.685u L=0.04u
.ENDS XOR3D1

.SUBCKT MUX4D1 I0 I1 I2 I3 S0 S1 Z VDD VSS
MN_s0 s0n S0 VSS VSS nch W=0.32u L=0.04u
MP_s0 s0n S0 VDD VDD pch W=0.415u L=0.04u
MN_s1 s1n S1 VSS VSS nch W=0.32u L=0.04u
MP_s1 s1n S1 VDD VDD pch W=0.415u L=0.04u
MN_t0 m01 s0n I0 VSS nch W=0.435u L=0.04u
MP_t0 m01 S0 I0 VDD pch W=0.565u L=0.04u
MN_t1 m01 S0 I1 VSS nch W=0.435u L=0.04u
MP_t1 m01 s0n I1 VDD pch W=0.565u L=0.04u
MN_b0 b01 m01 VSS VSS nch W=0.435u L=0.04u
MP_b0 b01 m01 VDD VDD pch W=0.565u L=0.04u
MN_t2 m23 s0n I2 VSS nch W=0.435u L=0.04u
MP_t2 m23 S0 I2 VDD pch W=0.565u L=0.04u
MN_t3 m23 S0 I3 VSS nch W=0.435u L=0.04u
MP_t3 m23 s0n I3 VDD pch W=0.565u L=0.04u
MN_b1 b23 m23 VSS VSS nch W=0.435u L=0.04u
MP_b1 b23 m23 VDD VDD pch W=0.565u L=0.04u
MN_t4 m_out s1n b01 VSS nch W=0.435u L=0.04u
MP_t4 m_out S1 b01 VDD pch W=0.565u L=0.04u
MN_t5 m_out S1 b23 VSS nch W=0.435u L=0.04u
MP_t5 m_out s1n b23 VDD pch W=0.565u L=0.04u
MN_out Z m_out VSS VSS nch W=0.565u L=0.04u
MP_out Z m_out VDD VDD pch W=0.685u L=0.04u
.ENDS MUX4D1

.SUBCKT HA1D1 A B S CO VDD VSS
MN_c0 nc0 B VSS VSS nch W=0.435u L=0.04u
MN_c1 ab_n A nc0 VSS nch W=0.435u L=0.04u
MP_c0 ab_n B VDD VDD pch W=0.565u L=0.04u
MP_c1 ab_n A VDD VDD pch W=0.565u L=0.04u
MN_co CO ab_n VSS VSS nch W=0.565u L=0.04u
MP_co CO ab_n VDD VDD pch W=0.685u L=0.04u
MN_s0 ns0 ab_n VSS VSS nch W=0.435u L=0.04u
MN_s1 sn A ns0 VSS nch W=0.435u L=0.04u
MN_s2 sn B ns0 VSS nch W=0.435u L=0.04u
MP_s0 sn ab_n VDD VDD pch W=0.565u L=0.04u
MP_s1 nsp B VDD VDD pch W=0.565u L=0.04u
MP_s2 sn A nsp VDD pch W=0.565u L=0.04u
MN_so S sn VSS VSS nch W=0.565u L=0.04u
MP_so S sn VDD VDD pch W=0.685u L=0.04u
.ENDS HA1D1

.SUBCKT FA1D1 A B CI S CO VDD VSS
MN_ca nca B VSS VSS nch W=0.435u L=0.04u
MN_cb con A nca VSS nch W=0.435u L=0.04u
MN_cc ncc A VSS VSS nch W=0.435u L=0.04u
MN_cd ncc B VSS VSS nch W=0.435u L=0.04u
MN_ce con CI ncc VSS nch W=0.435u L=0.04u
MP_ca pca B VDD VDD pch W=0.565u L=0.04u
MP_cb con A pca VDD pch W=0.565u L=0.04u
MP_cc pcc A VDD VDD pch W=0.565u L=0.04u
MP_cd pcc B VDD VDD pch W=0.565u L=0.04u
MP_ce con CI pcc VDD pch W=0.565u L=0.04u
MN_co CO con VSS VSS nch W=0.565u L=0.04u
MP_co CO con VDD VDD pch W=0.685u L=0.04u
MN_sa nsa A VSS VSS nch W=0.435u L=0.04u
MN_sb nsb B nsa VSS nch W=0.435u L=0.04u
MN_sc sn CI nsb VSS nch W=0.435u L=0.04u
MN_sd nsd A VSS VSS nch W=0.435u L=0.04u
MN_se nsd B VSS VSS nch W=0.435u L=0.04u
MN_sf nsd CI VSS VSS nch W=0.435u L=0.04u
MN_sg sn con nsd VSS nch W=0.435u L=0.04u
MP_sa psa A VDD VDD pch W=0.565u L=0.04u
MP_sb psb B psa VDD pch W=0.565u L=0.04u
MP_sc sn CI psb VDD pch W=0.565u L=0.04u
MP_sd psd A VDD VDD pch W=0.565u L=0.04u
MP_se psd B VDD VDD pch W=0.565u L=0.04u
MP_sf psd CI VDD VDD pch W=0.565u L=0.04u
MP_sg sn con psd VDD pch W=0.565u L=0.04u
MN_so S sn VSS VSS nch W=0.565u L=0.04u
MP_so S sn VDD VDD pch W=0.685u L=0.04u
.ENDS FA1D1

.SUBCKT DFQD1 D CP Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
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
.ENDS DFQD1

.SUBCKT DFQD2 D CP Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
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
MN_out_m0 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFQD2

.SUBCKT DFQD4 D CP Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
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
MN_out_m0 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m2 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m3 Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m2 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m3 Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFQD4

.SUBCKT DFCNQD1 D CP CDN Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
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
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFCNQD1

.SUBCKT DFCNQD2 D CP CDN Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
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
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out_m0 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFCNQD2

.SUBCKT DFCNQD4 D CP CDN Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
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
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out_m0 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m1 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m2 Q n_slv VSS VSS nch W=0.565u L=0.04u
MN_out_m3 Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out_m0 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m1 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m2 Q n_slv VDD VDD pch W=0.685u L=0.04u
MP_out_m3 Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFCNQD4

.SUBCKT DFCSNQD1 D CP CDN SDN Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
MN_m1 nm1 INCPB nm0 VSS nch W=0.435u L=0.04u
MN_m2 d0 D nm1 VSS nch W=0.435u L=0.04u
MN_mi0 nmi SDN VSS VSS nch W=0.32u L=0.04u
MN_mi1 d1 d0 nmi VSS nch W=0.32u L=0.04u
MP_mi0 d1 SDN VDD VDD pch W=0.415u L=0.04u
MP_mi1 d1 d0 VDD VDD pch W=0.415u L=0.04u
MP_mf1 pmf d1 VDD VDD pch W=0.28u L=0.04u
MP_mf2 d0 INCPB pmf VDD pch W=0.28u L=0.04u
MN_mf1 nmf d1 nm0 VSS nch W=0.245u L=0.04u
MN_mf2 d0 INCP nmf VSS nch W=0.245u L=0.04u
MP_tg d2 INCPB d1 VDD pch W=0.565u L=0.04u
MN_tg d2 INCP d1 VSS nch W=0.435u L=0.04u
MP_sr d2 SDN VDD VDD pch W=0.565u L=0.04u
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf0 nsf0 SDN VSS VSS nch W=0.245u L=0.04u
MN_sf1 nsf n_slv nsf0 VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFCSNQD1

.SUBCKT DFNCNQD1 D CPN CDN Q VDD VSS
MN_c1 INCP CPN VSS VSS nch W=0.32u L=0.04u
MP_c1 INCP CPN VDD VDD pch W=0.415u L=0.04u
MN_c2 INCPB INCP VSS VSS nch W=0.32u L=0.04u
MP_c2 INCPB INCP VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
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
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFNCNQD1

.SUBCKT EDFCNQD1 D E CP CDN Q VDD VSS
MN_eb en_b E VSS VSS nch W=0.32u L=0.04u
MP_eb en_b E VDD VDD pch W=0.415u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
MN_d0 nd0 E nm0 VSS nch W=0.435u L=0.04u
MN_d1 dm_n D nd0 VSS nch W=0.435u L=0.04u
MP_d0 pd0 en_b VDD VDD pch W=0.565u L=0.04u
MP_d1 dm_n D pd0 VDD pch W=0.565u L=0.04u
MN_q0 nq0 en_b nm0 VSS nch W=0.435u L=0.04u
MN_q1 dm_n Q nq0 VSS nch W=0.435u L=0.04u
MP_q0 pq0 E VDD VDD pch W=0.565u L=0.04u
MP_q1 dm_n Q pq0 VDD pch W=0.565u L=0.04u
MN_mt d0 INCPB dm_n VSS nch W=0.435u L=0.04u
MP_mt d0 INCP dm_n VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_mi d1 d0 VSS VSS nch W=0.32u L=0.04u
MP_mi d1 d0 VDD VDD pch W=0.415u L=0.04u
MP_mf1 pmf d1 VDD VDD pch W=0.28u L=0.04u
MP_mf2 d0 INCPB pmf VDD pch W=0.28u L=0.04u
MN_mf0 nmf0 CDN VSS VSS nch W=0.245u L=0.04u
MN_mf1 nmf d1 nmf0 VSS nch W=0.245u L=0.04u
MN_mf2 d0 INCP nmf VSS nch W=0.245u L=0.04u
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_tg d2 INCPB d1 VDD pch W=0.565u L=0.04u
MN_tg d2 INCP d1 VSS nch W=0.435u L=0.04u
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS EDFCNQD1

.SUBCKT DFCND1 D CP CDN Q QN VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MP_mr d0 CDN VDD VDD pch W=0.565u L=0.04u
MN_m0 nm0 CDN VSS VSS nch W=0.435u L=0.04u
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
MN_si0 nsi CDN VSS VSS nch W=0.435u L=0.04u
MN_si1 n_slv d2 nsi VSS nch W=0.435u L=0.04u
MP_si0 n_slv CDN VDD VDD pch W=0.565u L=0.04u
MP_si1 n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf1 nsf n_slv VSS VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
MN_qn QN Q VSS VSS nch W=0.565u L=0.04u
MP_qn QN Q VDD VDD pch W=0.685u L=0.04u
.ENDS DFCND1

.SUBCKT DFSNQD1 D CP SDN Q VDD VSS
MN_c1 INCPB CP VSS VSS nch W=0.32u L=0.04u
MP_c1 INCPB CP VDD VDD pch W=0.415u L=0.04u
MN_c2 INCP INCPB VSS VSS nch W=0.32u L=0.04u
MP_c2 INCP INCPB VDD VDD pch W=0.415u L=0.04u
MP_m1 pm1 INCP VDD VDD pch W=0.565u L=0.04u
MP_m2 d0 D pm1 VDD pch W=0.565u L=0.04u
MN_m1 nm1 INCPB VSS VSS nch W=0.435u L=0.04u
MN_m2 d0 D nm1 VSS nch W=0.435u L=0.04u
MN_mi0 nmi SDN VSS VSS nch W=0.32u L=0.04u
MN_mi1 d1 d0 nmi VSS nch W=0.32u L=0.04u
MP_mi0 d1 SDN VDD VDD pch W=0.415u L=0.04u
MP_mi1 d1 d0 VDD VDD pch W=0.415u L=0.04u
MP_mf1 pmf d1 VDD VDD pch W=0.28u L=0.04u
MP_mf2 d0 INCPB pmf VDD pch W=0.28u L=0.04u
MN_mf1 nmf d1 VSS VSS nch W=0.245u L=0.04u
MN_mf2 d0 INCP nmf VSS nch W=0.245u L=0.04u
MP_tg d2 INCPB d1 VDD pch W=0.565u L=0.04u
MN_tg d2 INCP d1 VSS nch W=0.435u L=0.04u
MP_sr d2 SDN VDD VDD pch W=0.565u L=0.04u
MN_si n_slv d2 VSS VSS nch W=0.435u L=0.04u
MP_si n_slv d2 VDD VDD pch W=0.565u L=0.04u
MP_sf1 psf n_slv VDD VDD pch W=0.28u L=0.04u
MP_sf2 d2 INCP psf VDD pch W=0.28u L=0.04u
MN_sf0 nsf0 SDN VSS VSS nch W=0.245u L=0.04u
MN_sf1 nsf n_slv nsf0 VSS nch W=0.245u L=0.04u
MN_sf2 d2 INCPB nsf VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS DFSNQD1

.SUBCKT LHQD1 D E Q VDD VSS
MN_e1 ENB E VSS VSS nch W=0.32u L=0.04u
MP_e1 ENB E VDD VDD pch W=0.415u L=0.04u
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
.ENDS LHQD1

.SUBCKT LNQD1 D EN Q VDD VSS
MN_e1 EN_i EN VSS VSS nch W=0.32u L=0.04u
MP_e1 EN_i EN VDD VDD pch W=0.415u L=0.04u
MN_e2 ENB_i EN_i VSS VSS nch W=0.32u L=0.04u
MP_e2 ENB_i EN_i VDD VDD pch W=0.415u L=0.04u
MN_tg d0 EN_i D VSS nch W=0.435u L=0.04u
MP_tg d0 ENB_i D VDD pch W=0.565u L=0.04u
MN_i1 n_slv d0 VSS VSS nch W=0.435u L=0.04u
MP_i1 n_slv d0 VDD VDD pch W=0.565u L=0.04u
MP_fb1 pfb n_slv VDD VDD pch W=0.28u L=0.04u
MP_fb2 d0 EN_i pfb VDD pch W=0.28u L=0.04u
MN_fb1 nfb n_slv VSS VSS nch W=0.245u L=0.04u
MN_fb2 d0 ENB_i nfb VSS nch W=0.245u L=0.04u
MN_out Q n_slv VSS VSS nch W=0.565u L=0.04u
MP_out Q n_slv VDD VDD pch W=0.685u L=0.04u
.ENDS LNQD1
