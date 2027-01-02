`timescale 1ns/1ps
`celldefine

// Auto-generated behavioral Verilog library for VCS zero-delay & SDF gate-level simulation

module FILL1 ();
endmodule

module FILL2 ();
endmodule

module FILL4 ();
endmodule

module FILL8 ();
endmodule

module FILL16 ();
endmodule

module DCAP4 ();
endmodule

module DCAP8 ();
endmodule

module TAPCELL ();
endmodule

module TIEH (Z);
  output Z;
  assign Z = 1'b1;
endmodule

module TIEL (ZN);
  output ZN;
  assign ZN = 1'b0;
endmodule

module INVD1 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module INVD2 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module INVD4 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module INVD8 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module CKND1 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module CKND2 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module CKND4 (I, ZN);
  output ZN;
  input  I;
  assign ZN = ~I;
  specify
    (I => ZN) = (0.010, 0.010);
  endspecify
endmodule

module BUFFD1 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module BUFFD2 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module BUFFD4 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module BUFFD8 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module CKBD2 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module CKBD4 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module CKBD8 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module CKLNQD1 (TE, E, CP, Q);
  output Q;
  input  TE;
  input  E;
  input  CP;
  reg qd;
  always @(CP or E or TE) begin
    if (!CP) qd = (E | TE);
  end
  assign Q = CP & qd;
  specify
    (CP => Q) = (0.025, 0.025);
  endspecify
endmodule

module CKLNQD2 (TE, E, CP, Q);
  output Q;
  input  TE;
  input  E;
  input  CP;
  reg qd;
  always @(CP or E or TE) begin
    if (!CP) qd = (E | TE);
  end
  assign Q = CP & qd;
  specify
    (CP => Q) = (0.025, 0.025);
  endspecify
endmodule

module DLY1D1 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module DLY2D1 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module DLY4D1 (I, Z);
  output Z;
  input  I;
  assign Z = I;
  specify
    (I => Z) = (0.010, 0.010);
  endspecify
endmodule

module ND2D1 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 & A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module ND2D2 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 & A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module ND2D4 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 & A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module ND3D1 (A1, A2, A3, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  A3;
  assign ZN = ~(A1 & A2 & A3);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (A3 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module ND4D1 (A1, A2, A3, A4, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  A3;
  input  A4;
  assign ZN = ~(A1 & A2 & A3 & A4);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (A3 => ZN) = (0.010, 0.010);
    (A4 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module NR2D1 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 | A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module NR2D2 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 | A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module NR2D4 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 | A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module NR3D1 (A1, A2, A3, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  A3;
  assign ZN = ~(A1 | A2 | A3);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (A3 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module NR4D1 (A1, A2, A3, A4, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  A3;
  input  A4;
  assign ZN = ~(A1 | A2 | A3 | A4);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (A3 => ZN) = (0.010, 0.010);
    (A4 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module AN2D1 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 & A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module AN2D2 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 & A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module AN2D4 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 & A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module AN3D1 (A1, A2, A3, Z);
  output Z;
  input  A1;
  input  A2;
  input  A3;
  assign Z = (A1 & A2 & A3);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (A3 => Z) = (0.010, 0.010);
  endspecify
endmodule

module AN4D1 (A1, A2, A3, A4, Z);
  output Z;
  input  A1;
  input  A2;
  input  A3;
  input  A4;
  assign Z = (A1 & A2 & A3 & A4);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (A3 => Z) = (0.010, 0.010);
    (A4 => Z) = (0.010, 0.010);
  endspecify
endmodule

module OR2D1 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 | A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module OR2D2 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 | A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module OR2D4 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 | A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module OR3D1 (A1, A2, A3, Z);
  output Z;
  input  A1;
  input  A2;
  input  A3;
  assign Z = (A1 | A2 | A3);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (A3 => Z) = (0.010, 0.010);
  endspecify
endmodule

module OR4D1 (A1, A2, A3, A4, Z);
  output Z;
  input  A1;
  input  A2;
  input  A3;
  input  A4;
  assign Z = (A1 | A2 | A3 | A4);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (A3 => Z) = (0.010, 0.010);
    (A4 => Z) = (0.010, 0.010);
  endspecify
endmodule

module IND2D1 (A1, B1, ZN);
  output ZN;
  input  A1;
  input  B1;
  assign ZN = ~(~A1 & B1);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (B1 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module INR2D1 (A1, B1, ZN);
  output ZN;
  input  A1;
  input  B1;
  assign ZN = ~(~A1 | B1);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (B1 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module AOI21D1 (A1, A2, B, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B;
  assign ZN = ~((A1 & A2) | B);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B => ZN) = (0.010, 0.010);
  endspecify
endmodule

module AOI22D1 (A1, A2, B1, B2, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B1;
  input  B2;
  assign ZN = ~((A1 & A2) | (B1 & B2));
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B1 => ZN) = (0.010, 0.010);
    (B2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module AOI211D1 (A1, A2, B, C, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B;
  input  C;
  assign ZN = ~((A1 & A2) | B | C);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B => ZN) = (0.010, 0.010);
    (C => ZN) = (0.010, 0.010);
  endspecify
endmodule

module OAI21D1 (A1, A2, B, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B;
  assign ZN = ~((A1 | A2) & B);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B => ZN) = (0.010, 0.010);
  endspecify
endmodule

module OAI22D1 (A1, A2, B1, B2, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B1;
  input  B2;
  assign ZN = ~((A1 | A2) & (B1 | B2));
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B1 => ZN) = (0.010, 0.010);
    (B2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module OAI211D1 (A1, A2, B, C, ZN);
  output ZN;
  input  A1;
  input  A2;
  input  B;
  input  C;
  assign ZN = ~((A1 | A2) & B & C);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
    (B => ZN) = (0.010, 0.010);
    (C => ZN) = (0.010, 0.010);
  endspecify
endmodule

module AO21D1 (A1, A2, B, Z);
  output Z;
  input  A1;
  input  A2;
  input  B;
  assign Z = ((A1 & A2) | B);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (B => Z) = (0.010, 0.010);
  endspecify
endmodule

module OA21D1 (A1, A2, B, Z);
  output Z;
  input  A1;
  input  A2;
  input  B;
  assign Z = ((A1 | A2) & B);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (B => Z) = (0.010, 0.010);
  endspecify
endmodule

module XOR2D1 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 ^ A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module XOR2D2 (A1, A2, Z);
  output Z;
  input  A1;
  input  A2;
  assign Z = (A1 ^ A2);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
  endspecify
endmodule

module XNOR2D1 (A1, A2, ZN);
  output ZN;
  input  A1;
  input  A2;
  assign ZN = ~(A1 ^ A2);
  specify
    (A1 => ZN) = (0.010, 0.010);
    (A2 => ZN) = (0.010, 0.010);
  endspecify
endmodule

module MUX2D1 (I0, I1, S, Z);
  output Z;
  input  I0;
  input  I1;
  input  S;
  assign Z = ((~S & I0) | (S & I1));
  specify
    (I0 => Z) = (0.010, 0.010);
    (I1 => Z) = (0.010, 0.010);
    (S => Z) = (0.010, 0.010);
  endspecify
endmodule

module MUX2D2 (I0, I1, S, Z);
  output Z;
  input  I0;
  input  I1;
  input  S;
  assign Z = ((~S & I0) | (S & I1));
  specify
    (I0 => Z) = (0.010, 0.010);
    (I1 => Z) = (0.010, 0.010);
    (S => Z) = (0.010, 0.010);
  endspecify
endmodule

module MUX2ND1 (I0, I1, S, ZN);
  output ZN;
  input  I0;
  input  I1;
  input  S;
  assign ZN = ~((~S & I0) | (S & I1));
  specify
    (I0 => ZN) = (0.010, 0.010);
    (I1 => ZN) = (0.010, 0.010);
    (S => ZN) = (0.010, 0.010);
  endspecify
endmodule

module XOR3D1 (A1, A2, A3, Z);
  output Z;
  input  A1;
  input  A2;
  input  A3;
  assign Z = (A1 ^ A2 ^ A3);
  specify
    (A1 => Z) = (0.010, 0.010);
    (A2 => Z) = (0.010, 0.010);
    (A3 => Z) = (0.010, 0.010);
  endspecify
endmodule

module MUX4D1 (I0, I1, I2, I3, S0, S1, Z);
  output Z;
  input  I0;
  input  I1;
  input  I2;
  input  I3;
  input  S0;
  input  S1;
  assign Z = ((~S1 & ~S0 & I0) | (~S1 & S0 & I1) | (S1 & ~S0 & I2) | (S1 & S0 & I3));
  specify
    (I0 => Z) = (0.010, 0.010);
    (I1 => Z) = (0.010, 0.010);
    (I2 => Z) = (0.010, 0.010);
    (I3 => Z) = (0.010, 0.010);
    (S0 => Z) = (0.010, 0.010);
    (S1 => Z) = (0.010, 0.010);
  endspecify
endmodule

module HA1D1 (A, B, S, CO);
  output S;
  output CO;
  input  A;
  input  B;
  assign S = (A ^ B);
  assign CO = (A & B);
  specify
    (A => S) = (0.010, 0.010);
    (A => CO) = (0.010, 0.010);
    (B => S) = (0.010, 0.010);
    (B => CO) = (0.010, 0.010);
  endspecify
endmodule

module FA1D1 (A, B, CI, S, CO);
  output S;
  output CO;
  input  A;
  input  B;
  input  CI;
  assign S = (A ^ B ^ CI);
  assign CO = ((A & B) | (CI & (A | B)));
  specify
    (A => S) = (0.010, 0.010);
    (A => CO) = (0.010, 0.010);
    (B => S) = (0.010, 0.010);
    (B => CO) = (0.010, 0.010);
    (CI => S) = (0.010, 0.010);
    (CI => CO) = (0.010, 0.010);
  endspecify
endmodule

module DFQD1 (D, CP, Q);
  output Q;
  input  D;
  input  CP;
  reg iq;
  always @(posedge CP) begin
    iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
  endspecify
endmodule

module DFQD2 (D, CP, Q);
  output Q;
  input  D;
  input  CP;
  reg iq;
  always @(posedge CP) begin
    iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
  endspecify
endmodule

module DFQD4 (D, CP, Q);
  output Q;
  input  D;
  input  CP;
  reg iq;
  always @(posedge CP) begin
    iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
  endspecify
endmodule

module DFCNQD1 (D, CP, CDN, Q);
  output Q;
  input  D;
  input  CP;
  input  CDN;
  reg iq;
  always @(posedge CP or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module DFCNQD2 (D, CP, CDN, Q);
  output Q;
  input  D;
  input  CP;
  input  CDN;
  reg iq;
  always @(posedge CP or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module DFCNQD4 (D, CP, CDN, Q);
  output Q;
  input  D;
  input  CP;
  input  CDN;
  reg iq;
  always @(posedge CP or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module DFCSNQD1 (D, CP, CDN, SDN, Q);
  output Q;
  input  D;
  input  CP;
  input  CDN;
  input  SDN;
  reg iq;
  always @(posedge CP or negedge CDN or negedge SDN) begin
    if (!CDN) iq <= 1'b0;
    else if (!SDN) iq <= 1'b1;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
    (negedge SDN => (Q +: 1'b1)) = (0.030, 0.030);
  endspecify
endmodule

module DFNCNQD1 (D, CPN, CDN, Q);
  output Q;
  input  D;
  input  CPN;
  input  CDN;
  reg iq;
  always @(negedge CPN or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (negedge CPN => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module EDFCNQD1 (D, E, CP, CDN, Q);
  output Q;
  input  D;
  input  E;
  input  CP;
  input  CDN;
  reg iq;
  always @(posedge CP or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else if (E) iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module DFCND1 (D, CP, CDN, Q, QN);
  output Q;
  output QN;
  input  D;
  input  CP;
  input  CDN;
  reg iq;
  always @(posedge CP or negedge CDN) begin
    if (!CDN) iq <= 1'b0;
    else iq <= D;
  end
  assign Q = iq;
  assign QN = ~iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge CDN => (Q +: 1'b0)) = (0.030, 0.030);
    (posedge CP => (QN +: D)) = (0.040, 0.040);
    (negedge CDN => (QN +: 1'b0)) = (0.030, 0.030);
  endspecify
endmodule

module DFSNQD1 (D, CP, SDN, Q);
  output Q;
  input  D;
  input  CP;
  input  SDN;
  reg iq;
  always @(posedge CP or negedge SDN) begin
    if (!SDN) iq <= 1'b1;
    else iq <= D;
  end
  assign Q = iq;
  specify
    (posedge CP => (Q +: D)) = (0.040, 0.040);
    (negedge SDN => (Q +: 1'b1)) = (0.030, 0.030);
  endspecify
endmodule

module LHQD1 (D, E, Q);
  output Q;
  input  D;
  input  E;
  reg iq;
  always @(E or D) begin
    if (E) iq = D;
  end
  assign Q = iq;
  specify
    (D => Q) = (0.030, 0.030);
    (E => Q) = (0.030, 0.030);
  endspecify
endmodule

module LNQD1 (D, EN, Q);
  output Q;
  input  D;
  input  EN;
  reg iq;
  always @(EN or D) begin
    if (!EN) iq = D;
  end
  assign Q = iq;
  specify
    (D => Q) = (0.030, 0.030);
    (EN => Q) = (0.030, 0.030);
  endspecify
endmodule

`endcelldefine
