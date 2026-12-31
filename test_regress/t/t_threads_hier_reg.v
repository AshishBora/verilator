// DESCRIPTION: Verilator: Verilog Test module
//
// This file ONLY is placed under the Creative Commons Public Domain.
// SPDX-FileCopyrightText: 2026 Wilson Snyder
// SPDX-License-Identifier: CC0-1.0

// verilog_format: off
`define stop $stop
`define checkh(gotv,expv) do if ((gotv) !== (expv)) begin $write("%%Error: %s:%0d:  got='h%x exp='h%x\n", `__FILE__,`__LINE__, (gotv), (expv)); `stop; end while(0)
// verilog_format: on

`ifndef HIER_DIRECTIVE
`define HIER_DIRECTIVE /*verilator hier_block*/
`endif

`ifndef LIB_ONLY_TOP
`ifndef LIB_ONLY_COMB
module seq_unit (
    input logic clk,
    input logic [62:0] d,
    output logic [62:0] q
);
  `HIER_DIRECTIVE
  function automatic [62:0] mix(input [62:0] value);
    mix = value;
    for (int i = 0; i < 40; ++i) mix = {mix[61:0], mix[62] ^ mix[5]} + 63'd11;
  endfunction
  initial q = '0;
  always @(posedge clk) q <= mix(d);
endmodule
`endif

`ifndef LIB_ONLY_SEQ
module comb_unit (
    input logic [62:0] d,
    output logic [62:0] q
);
  `HIER_DIRECTIVE
  function automatic [62:0] mix(input [62:0] value);
    mix = value;
    for (int i = 0; i < 40; ++i) mix = {mix[61:0], mix[62] ^ mix[5]} + 63'd13;
    for (int i = 0; i < 40; ++i) mix = {mix[61:0], mix[62] ^ mix[5]} + 63'd17;
    for (int i = 0; i < 40; ++i) mix = {mix[61:0], mix[62] ^ mix[5]} + 63'd19;
  endfunction
  assign q = mix(d);
endmodule
`endif
`endif

`ifndef LIB_ONLY_SEQ
`ifndef LIB_ONLY_COMB
module t (
    input logic clk
);
  int cyc = 0;
  logic [62:0] a_d0 = 63'h1234_5678_9abc_def0;
  logic [62:0] a_d1 = 63'h0fed_cba9_8765_4321;
  logic [62:0] b_d = 63'h7654_3210_fedc_ba98;
  logic [62:0] peer_pre = 63'h0;
  logic [63:0] checksum = 64'h0123_4567_89ab_cdef;
  wire [62:0] a_q0;
  wire [62:0] a_q1;
  wire [62:0] b_q;

  seq_unit u_seq0 (
      .clk(clk),
      .d(a_d0),
      .q(a_q0)
  );
  seq_unit u_seq1 (
      .clk(clk),
      .d(a_d1),
      .q(a_q1)
  );
  comb_unit u_comb (
      .d(b_d),
      .q(b_q)
  );

  // Combinational observer reads post-NBA values of a_d0, a_d1, and b_q
  wire [62:0] post_comb = a_d0 ^ a_d1 ^ {b_q[61:0], b_q[62]};

  // Peer sequential block must read pre-NBA values of a_d0, a_d1, and b_d
  always_ff @(posedge clk) peer_pre <= a_d0 ^ a_d1 ^ {b_d[61:0], b_d[62]};

  always_ff @(posedge clk) begin
    a_d0 <= b_q ^ 63'h1;
    a_d1 <= b_q ^ 63'h5;
    b_d <= a_q0 ^ a_q1 ^ 63'h3;
    cyc <= cyc + 1;
    checksum <= {checksum[62:0], checksum[63] ^ checksum[5]}
        ^ {1'b0, a_d0} ^ {1'b0, a_d1} ^ {1'b0, b_d}
        ^ {1'b0, a_q0} ^ {1'b0, a_q1} ^ {1'b0, b_q}
        ^ {1'b0, peer_pre} ^ {1'b0, post_comb};
    if (cyc == 200) begin
      `checkh(checksum, 64'ha9ff2c80360adda3);
      $write("*-* All Finished *-*\n");
      $finish;
    end
  end
endmodule
`endif
`endif
