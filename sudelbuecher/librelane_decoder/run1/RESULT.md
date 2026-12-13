<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# Run 1 (owner, 2026-12-13, local IIC-OSIC-TOOLS): LibreLane on `s16_sm_decoder_3v3`

Inputs: `../config.json` (core utilisation 40 %, `RT_MAX_LAYER` Metal3), `../s16_sm_decoder_3v3.v`. Run `RUN_2026-12-13_05-16-27`,
76 steps, classic flow, no errors. Raw numbers: `metrics.json` (the 1.8 MB `run.log` is not filed; quoted lines below are from it).

## Result
| item | value |
| --- | --- |
| signoff checks | KLayout DRC 0, Magic DRC 0, LVS 0 differences, antenna 0, XOR 0, route DRC 0 (after 7 detail-route iterations: 76, 43, 46, 3, 2, 2, 0) |
| die / core | 93.5 x 111.42 um = 10 418 um2 / 79.5 x 78.4 um = 6 234 um2; instance utilisation 65.4 % |
| instances | 302 std cells = 134 logic + 12 tie + 75 tap/endcap + 81 buffers; 1098 single-cut vias, 0 multi-cut |
| layers | signals on Metal2 (2599 um) and Metal3 (2275 um) only; Metal1 carries rails only; nothing on Metal4/5 |
| timing | virtual clock (no real clock): setup ws 2.34 ns (ss, 125 C, 3.0 V), hold ws 4.14 ns; 0 violations in 9 corners |

## Reading it
- **The flow works for this block**: clean, DRC/LVS-clean, in the project's metal set (M1 to M3).
- **The area is not a footprint comparison.** The 40 % utilisation request produced a 6 234 um2 core. Cells plus taps without the
  buffers are 2 981 um2.
- **81 buffers (1 093 um2) are the flow's, not the design's**: 25 input and 47 output port buffers (`RSZ-0027/0028`) and 9 from
  `repair_design`. A macro placed inside the slot does not want port buffers.
- **12 tie cells** (4 `tiel`, 8 `tieh`) instead of the 2 in the netlist: one per constant mux input (pattern 0xBAD).
- **Single-cut vias only**: the same gap the in-house router has (`logic_gf180mcuD.md` L9).
- **Taps:** 75 tap/endcap cells (40 endcaps, 35 taps). LU.7 not examined; KLayout DRC 0 says nothing about the guideline.
- Verilator lint: 544 warnings, the first is `PINMISSING 'VPW'`: the netlist has no power pins by design.
- The 5 V level-shifter rows are still outside this module.

## Next trial (changes to `../config.json`, variable names from memory: untested)
`FP_CORE_UTIL` 80 and `PL_TARGET_DENSITY_PCT` 85 for a footprint figure; port buffers off (`DESIGN_REPAIR_BUFFER_INPUT_PORTS`,
`DESIGN_REPAIR_BUFFER_OUTPUT_PORTS` false); `IO_PIN_ORDER_CFG` to put pins on the level-shifter side.
