* IHP SG13G2 low-voltage CMOS inverter
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="pdk-ihp-sg13g2",version="0.2",path="symbols.rnl"); }
VDD vdd 0 1.2
VIN in 0 0
X1 out in 0 0 sg13_lv_nmos w=0.64u l=0.13u
X2 out in vdd vdd sg13_lv_pmos w=1.28u l=0.13u
* This drawing routes both bulk pins explicitly.
* @RNL {
*   #X1 @SET-SYMBOL(terminals=["d", "g", "s", "b"]) $NMOS_4TERM;
*   #X2 @SET-SYMBOL(terminals=["d", "g", "s", "b"]) $PMOS_4TERM;
*   {#VDD #VIN} @SET-SYMBOL $VOLTAGE_SOURCE;
*   #VDD @PLACE(-20, 0); #VIN @PLACE(-11, -2);
*   #X1 @PLACE(0, -6); #X2 @PLACE(0, 6);
*   %pin = (-5, 0); %pout = (0, 0);
*   %hi = (0, 10); %lo = (0, -10); %ref = (-11, -10);
*   &0 @TEXT("${name}", halign="middle", valign="top") => @PLACE(-11, -11.3);
*   &out @TEXT("${name}", valign="middle") => @PLACE(5.5, 0);
*   &in @WIRE {#VIN:p %pin};
*   &in @WIRE {#X1:g (-5, -6) %pin (-5, 6) #X2:g};
*   &out @WIRE {#X1:d %pout #X2:d};
*   &out @WIRE {%pout (5, 0)};
*   &vdd @WIRE {#VDD:p (-20, 10) %hi #X2:s};
*   &vdd @WIRE {%hi (9, 10) (9, 6) #X2:b};
*   &0 @WIRE {#VDD:n (-20, -10) %ref %lo #X1:s};
*   &0 @WIRE {%lo (9, -10) (9, -6) #X1:b};
*   &0 @WIRE {#VIN:n %ref (-11, -11)};
*   $JUNCTION @ATTACH %pin => @PLACE(-5, 0);
*   $JUNCTION @ATTACH %pout => @PLACE(0, 0);
*   $JUNCTION @ATTACH %hi => @PLACE(0, 10);
*   $JUNCTION @ATTACH %lo => @PLACE(0, -10);
*   $JUNCTION @ATTACH %ref => @PLACE(-11, -10);
* }
.end
