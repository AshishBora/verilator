#!/usr/bin/env python3
# DESCRIPTION: Verilator: Verilog Test driver/expect definition
#
# This program is free software; you can redistribute it and/or modify it
# under the terms of either the GNU Lesser General Public License Version 3
# or the Perl Artistic License Version 2.0.
# SPDX-FileCopyrightText: 2026 Wilson Snyder
# SPDX-License-Identifier: LGPL-3.0-only OR Artistic-2.0

import vltest_bootstrap

test.scenarios('vlt_all')
test.sim_time = 2500

test.clean_objs()

flags = ["--hierarchical", "--stats", "-CFLAGS", "-DVL_THREADS_SERIAL_COST=0"]
if test.vltmt:
    flags.append("--prof-exec")

test.compile(verilator_flags2=flags, threads=(2 if test.vltmt else 1))

if test.vltmt:
    stats = test.obj_dir + "/V" + test.name + "__hier.dir/V" + test.name + "__stats.txt"
    par = int(test.file_grep(stats, r'MTask graph, final, parallelism factor\s+(\d+)')[0])
    if par < 3:
        test.error("Expected parallelism factor >= 3, got " + str(par))
    crit = int(test.file_grep(stats, r'MTask graph, final, critical path cost\s+(\d+)')[0])
    if crit >= 10000:
        test.error("Expected critical path cost < 10000, got " + str(crit))

run_flags = []
if test.vltmt:
    run_flags = [
        "+verilator+prof+exec+start+10",
        " +verilator+prof+exec+window+20",
        " +verilator+prof+exec+file+" + test.obj_dir + "/profile_exec.dat",
    ]

test.execute(all_run_flags=run_flags)

if test.vltmt:
    gantt_log = test.obj_dir + "/gantt.log"
    test.run(cmd=[
        os.environ["VERILATOR_ROOT"] + "/bin/verilator_gantt",
        test.obj_dir + "/profile_exec.dat",
        "--no-vcd",
        "| tee " + gantt_log,
    ])
    test.file_grep(gantt_log, r'Parallelized code\s*=\s*[0-9.]+%')

test.passes()
