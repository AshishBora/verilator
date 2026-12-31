#!/usr/bin/env python3
# DESCRIPTION: Verilator: Verilog Test driver/expect definition
#
# This program is free software; you can redistribute it and/or modify it
# under the terms of either the GNU Lesser General Public License Version 3
# or the Perl Artistic License Version 2.0.
# SPDX-FileCopyrightText: 2026 Wilson Snyder
# SPDX-License-Identifier: LGPL-3.0-only OR Artistic-2.0

import vltest_bootstrap

test.scenarios('vltmt')
test.sim_time = 2500
test.top_filename = "t/t_threads_hier_reg.v"

test.clean_objs()

seq_dir = test.obj_dir + "/seq_lib"
comb_dir = test.obj_dir + "/comb_lib"
test.mkdir_ok(seq_dir)
test.mkdir_ok(comb_dir)

test.run(logfile=seq_dir + "/vlt_compile.log",
         cmd=[
             "perl", os.environ["VERILATOR_ROOT"] + "/bin/verilator", "-cc", "--build",
             "-Mdir", seq_dir, "--prefix", "Vseq_unit_lib", "--lib-create", "seq_unit",
             "-DLIB_ONLY_SEQ", "-DHIER_DIRECTIVE=", "--top-module", "seq_unit",
             "t/t_threads_hier_reg.v"
         ],
         verilator_run=True)

test.run(logfile=comb_dir + "/vlt_compile.log",
         cmd=[
             "perl", os.environ["VERILATOR_ROOT"] + "/bin/verilator", "-cc", "--build",
             "-Mdir", comb_dir, "--prefix", "Vcomb_unit_lib", "--lib-create", "comb_unit",
             "-DLIB_ONLY_COMB", "-DHIER_DIRECTIVE=", "--top-module", "comb_unit",
             "t/t_threads_hier_reg.v"
         ],
         verilator_run=True)

test.compile(verilator_flags2=[
    "--stats", "-DLIB_ONLY_TOP", "-DHIER_DIRECTIVE=", "-CFLAGS", "-DVL_THREADS_SERIAL_COST=0",
    seq_dir + "/seq_unit.sv", comb_dir + "/comb_unit.sv",
    "--top-module", "t",
    "-LDFLAGS", "'seq_lib/libseq_unit.a comb_lib/libcomb_unit.a'"
],
             threads=4)

par = int(test.file_grep(test.stats, r'MTask graph, final, parallelism factor\s+(\d+)')[0])
if par < 3:
    test.error("Expected parallelism factor >= 3, got " + str(par))
crit = int(test.file_grep(test.stats, r'MTask graph, final, critical path cost\s+(\d+)')[0])
if crit >= 10000:
    test.error("Expected critical path cost < 10000, got " + str(crit))

test.execute()
test.passes()
