<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# LibreLane trial: the 3.3 V part of the slot 16 switch-matrix decoder

**Purpose:** find out whether OpenROAD (inside LibreLane) places and routes the decoder better than the in-house router
`scripts/l2_slot/router.py`. **Not run yet.** Nothing here has been through LibreLane; the cloud environment has no
OpenROAD. What has been checked: the Verilog (below).

## What is here
| file | what |
| --- | --- |
| `s16_sm_decoder_3v3.v` | structural Verilog, 136 Avalon cells (`gf180mcu_as_sc_mcu7t3v3__inv_2`, `nand2_2`, `nor2_2`, `mux4_2`, `tieh_4`, `tiel_4`), ports `enable`, `dig_in[23:0]`, `dig_out[11:0]` and 35 single-bit outputs: `en_s2d`, `en_d2s` and the 3.3 V input of every level-shifter row |
| `config.json` | LibreLane config: combinational (`CLOCK_PORT` null), core utilisation 40 %, routing up to Metal3 (the in-house router's layers). Modelled on IIC-OSIC-TOOLS test 53 (`_tests/53/counter.json`) |
| `emit_decoder_verilog.py` | writes the Verilog from the logic table in `gen_s16_sm_decoder.py` |
| `check_decoder_verilog.py` | simulates the Verilog with yosys and compares it with the table |

Source of the logic: `tatzelbrumm/gf180_cm_ip__single2diff2single`, branch `claude/l1-logic-macros`, commit `879f50d`,
file `macros/glue/scripts/gen_s16_sm_decoder.py`. The 37 `s16_ls5` level-shifter rows (3.3 V to 5 V) are **not** in this
module: a single-supply flow cannot place them with their n-well spacing (`NW.2b_MV`, 1.7 um).

**Checked here (2026-12-13):** yosys reads the Verilog; 3000 random input vectors, 49 outputs, 0 mismatches against the table
(`python3 -I check_decoder_verilog.py <gen_s16_sm_decoder.py> s16_sm_decoder_3v3.v`). The check shares the table with the
generator, so it proves the netlist is the table, not that the table is right; the table's logic is checked by the
project's own `macros/s16_ctrl/verification/sm_decoder/verify_logic.py` (not run here).

## Walkthrough: run it in your local IIC-OSIC-TOOLS container
Assumptions: Docker, an IIC-OSIC-TOOLS image whose tag includes LibreLane and `gf180mcuD` (the 2026.10 release notes say so;
whether the 3.3 V Avalon cells are installed by default is something its test 53 says depends on `ciel`, so step 3 checks), and
this repository's `sudel_buecher` branch reachable by `git`.

1. **Start the container shell** the way you always do (`./start_shell.sh`, or `start_x.sh` for the desktop). Inside it, go to a work folder:
   ```bash
   mkdir -p /foss/designs/decoder_trial && cd /foss/designs/decoder_trial
   ```
2. **Get the four files** (the branch is an orphan; a shallow clone of just it is enough):
   ```bash
   git clone --depth 1 -b sudel_buecher https://github.com/tatzelbrumm/claude-cloud-config.git ccc
   cp ccc/sudelbuecher/librelane_decoder/{config.json,s16_sm_decoder_3v3.v} .
   ```
3. **Select the PDK and the 3.3 V library, and check the library is there:**
   ```bash
   source sak-pdk-script.sh gf180mcuD gf180mcu_as_sc_mcu7t3v3
   ls $PDK_ROOT/$PDK/libs.ref/$STD_CELL_LIBRARY/lef
   ```
   If the folder does not exist, install it first: `ciel enable --pdk gf180mcu <commit> -l gf180mcu_as_sc_mcu7t3v3` (the commit
   your container's `$PDK_ROOT/$PDK/SOURCES` names).
4. **Run the flow** (several minutes at most for 136 cells; the log is long):
   ```bash
   librelane config.json 2>&1 | tee run.log
   ```
   It writes `runs/RUN_<date>/`. If it stops at the first step with a message about an unknown variable, tell me the message:
   the variable names in `config.json` are from memory, not tested.
5. **Look at the result:**
   ```bash
   ls runs/*/final/                 # gds, lef, def, nl (netlist), metrics.json
   sak-run-summary.py runs/*/       # area, checks, step times (from the IIC-OSIC-TOOLS notes)
   klayout runs/*/final/gds/s16_sm_decoder_3v3.gds
   ```
   Questions to answer: did routing finish with 0 violations; die area against the in-house `s16_mode` density; which metal layers carry the
   signals; whether DRC and LVS steps of the flow pass.
6. **Send me** `run.log` and `runs/*/final/metrics.json` (or push them to this folder) and I compare with the in-house router.

## What this will not settle
- Whether the flow's tap insertion respects the LU.7 limit noted in `logic_gf180mcuD.md` (L4) of the design repository: check the flow's DRC report and run the project's `lu_check`.
- Pin positions: the flow places pins itself. The slot needs them on the level-shifter side; that needs an `IO_PIN_ORDER_CFG` file later.
- Supply names: the flow uses `VDD`/`VSS`; the design uses `vdd_3v3`/`vss`. Rename at integration.

## Pin order and latch-up check (added 2026-12-13)
- `pin_order.cfg`, used by `config_trial4_pins.json` (= `config_trial3_u70.json` plus `IO_PIN_ORDER_CFG`): **assumption, not from the
  design:** inputs `enable`, `dig_in[*]` on the west side; the 35 single-bit outputs (the inputs of the level-shifter rows,
  `en_s2d`, `en_d2s`) on the east side; `dig_out[*]` on the north side. Change the side lists if the slot floorplan differs.
- `lu_check.py`: unchanged copy of `scripts/l2_slot/lu_check.py` of the design repository (branch `claude/l1-logic-macros`, last
  change in commit `879f50d`). Run it on a flow's GDS: `python3 -I lu_check.py --per-well runs/<RUN>/final/gds/s16_sm_decoder_3v3.gds`.

## Latch-up result of runs 1 and 3, and trial 5 (2026-12-13)
`lu_check.py --per-well` (owner's output): LU.3 / LU.4 pass in both runs (9.2 to 9.7 um, limit 15). LU.7 guideline (> 3 %) missed in
run 1 (all 11 regions, 1.2 to 2.3 %) and run 3 (7 of 9, 2.3 to 2.8 %). Run 3's tap distance was 20 um (`tapcell -distance 20.0` in its log).
`config_trial5_taps.json` = `config_trial4_pins.json` plus `FP_TAPCELL_DIST` 10 (variable exists in LibreLane 3.0.17,
`scripts/openroad/tapcell.tcl`): more taps to lift LU.7, at some area cost. Not run yet.

## Trial 5 result and trial 6 (2026-12-13)
Trial 5 (`config_trial5_taps.json`, tap distance 10 um, 70 % utilisation) stopped in `OpenROAD.RepairDesignPostGPL`:
`DPL-0033` detailed placement check failed, 12 cells could not be legalised (`DPL-0701`). Reading (inference, only the log tail was seen):
the extra taps leave no free area in a core sized before taps. `config_trial6_taps.json`: same, with `FP_CORE_UTIL` 60 and `PL_TARGET_DENSITY_PCT` 68.

## Trial 6 result and trial 7 (2026-12-13)
Trial 6 (tap distance 10 um, 60 % utilisation) failed the same way as trial 5: `DPL-0033`, 12 cells not legalised (`DPL-0701`). The core was
larger and the count unchanged, so the space explanation given for trial 5 is withdrawn; suspicion (unchecked): the 12 tie cells inserted by
`repair_design`. `config_trial7_taps.json`: tap distance 14 um, 70 % utilisation, 78 % density.

## Trial 7 result and trial 8 (2026-12-13)
Trial 7 (tap distance 14 um, 70 %, with `pin_order.cfg`) passed placement and stopped at global routing: `GRT-0116` congestion
(log hint `GRT-0704`: reduce the layer adjustment from 30 % to 0). Trials 5 to 7 changed the pin order and the tap distance together, so the
cause is not separated. `config_trial8_taps_only.json` = `config_trial3_u70.json` plus `FP_TAPCELL_DIST` 14 (no pin order); `config_trial4_pins.json` = pin order only.
