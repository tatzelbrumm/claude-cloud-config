<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# Run 3 (owner, 2026-12-13): `config_trial3_u70.json` (70 % utilisation, port buffers off) finished, clean

Numbers: `metrics.json`. Quoted lines from the owner's `run3.log` (1.8 MB, not filed).

| item | value |
| --- | --- |
| checks | KLayout DRC 0, Magic DRC 0, LVS 0, antenna 0, XOR 0, route DRC 0 (iterations 94, 47, 38, 0); global-route congestion 0 (Metal2 46.5 %, Metal3 50.7 % used) |
| core / die | 60.48 x 58.80 um = 3 556 um2 / 73.96 x 91.88 um = 6 795 um2 (the flow adds 6.72 um sides, 15.68 um top and bottom) |
| instances | 209 std cells = 134 logic + 12 tie + 55 tap/endcap + 8 repair buffers (132 um2); cell area 3 025 um2 = 85 % of the core |
| wiring | Metal2 2 281 um, Metal3 2 396 um, nothing else; 967 vias, all single-cut |
| timing | virtual clock, 10 ns period, 2 ns input and output delay, 72.9 fF load on every output: worst setup slack 0.074 ns (ss, 125 C, 3.0 V), hold 3.96 ns, 0 violations in 9 corners |

Run 1 -> run 3: core 6 234 -> 3 556 um2, buffers 81 -> 8, wirelength 4 729 -> 4 678 um, all checks still 0.
The worst setup path got longer (slack 2.34 -> 0.07 ns) because the outputs are no longer buffered and drive the assumed
72.9 fF directly. In the slot the load is a level-shifter input, so this is pessimistic; not checked against a real load.
Comparison with the in-house router (estimate, not a run): the 134 logic cells have a summed bbox area of about 3 200 um2 (30 inv,
44 nand2, 48 nor2 at the sizes in `RELAYOUT_PROPOSAL.md`, mux4 not counted); `s16_mode` fills about 93 % of its outline with such bboxes.
So the OpenROAD core (3 556 um2, taps included) is of the same order, not smaller.
