<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# 2026-12-01: proposals P1 to P9 from the pad session, taken into `tatzelbrumm/claude-cloud-config`

Written by the assistant (a summary, not a chat log). Task file:
`tatzelbrumm/gf180_cm_ip__single2diff2single`, branch `pad_esd_exploration`, `docs/launch/CLOUD_CONFIG_UPDATE_TASK.md`;
proposals in `docs/PROPOSALS_FOR_CLAUDE_CLOUD_CONFIG.md` of the same branch. Work is on branch
`claude/magical-goldberg-l7wk54` of `claude-cloud-config` (the branch this session was started with, instead of
`claude/proposals-2026-12`), commit `cf14f8e`, pushed. The owner merges. Logs: `sudelbuecher/logs/claude-proposals-2026-12/`.

## Does the owner have anything to paste?
**Yes, one small change.** `setup-gf180mcuD.sh` changed (parts: `parts/pdk-gf180mcuD.sh`): it now also installs
`docopt-ng`, in the background next to the YoWASP step, and has an optional `gdsfill` step that does nothing unless
`GDSFILL=1`. Tool versions, PDK commit and step order are unchanged. Also set by hand in the environment settings:
`USER=root` (and, if absent, `TMPDIR=/var/tmp`). Optional: `GDSFILL=1`.

## Run time of the regenerated script
Run in this session's container (`bash setup-gf180mcuD.sh`, 4 CPUs): **177 s, ended with `SETUP_DONE gf180mcuD 177s`**,
`DOCOPT_OK` at 166 s (parallel with YOSYS, which ended at 166 s; docopt adds nothing to the total). **Caveat:** in this
container the Ubuntu mirrors answered 503/504 and the clone of the magic and netgen sources failed, so the Magic 8.3.706
and netgen 1.5.332 builds (about 35 s together, README) and the apt step were **not exercised**; this container still has
Magic 8.3.685 / netgen 1.5.324 and neither runs (no `libtcl8.6`). The previous script ran 217 s in the same container
state, so there is no evidence of a slowdown, but the run does not prove the healthy-network total. `SETUP_DONE` is
reached either way. The setup log file contains both runs (the log is appended).

## Per proposal
| Proposal | Result |
| --- | --- |
| P9 | Taken in: section "Messages stand on their own (#contextfree)" in `CLAUDE.md`, text of the draft unchanged. Plus a short rule that reference pages state their source commits. |
| P8 item 2, P6 | Taken in: README lists `USER=root`, `TMPDIR=/var/tmp` and the corrected `STD_CELL_LIBRARY` among the gf180mcuD variables, says it is an environment setting. Not set from the script (nothing shows that reaches a session's shell; `USER` is unset in this session). README section "Notes for the gf180mcuD environment": hosts, documents outside the PDK, the PCell library that does not load. Host list is as written in the proposal (environment settings were not re-read: not visible from the container). P6 item 3 (fetch the manual in setup): not taken, unmeasured and the owner's decision. |
| README corrections | Magic/netgen table now says 8.3.685 / 1.5.324 for the archive and 8.3.706 / 1.5.332 for gf180mcuD (checked in `parts/pdk-gf180mcuD.sh`: `MAGIC_TAG`, `NETGEN_TAG`); `STD_CELL_LIBRARY` is `gf180mcu_as_sc_mcu7t3v3` (part line 25, and this session's environment). `/foss/setup.log` of this session cannot confirm the built versions, because the builds failed here. |
| P1, P2, P3 | Taken in as `reference/gf180mcuD/{PROCESS_FACTS,DESIGN_RULES_INDEX,PAD_LIBRARY_gf180mcu_ocd_io}.md`, each with its commits. Everything re-read in the installed PDK (open_pdks `e7a6777`) or in a shallow clone of `google/gf180mcu-pdk` (`de3240d`) was kept; what I could not re-read is in an "unchecked" section, not in the facts. Corrected on re-reading: nothing contradicted; table 57's title was confirmed as LV SAB MOSFET. |
| P4 (slot interface) | **Not taken in**: it describes the fork of the Chipalooza harness, which this session may not read, so no fact could be re-checked. Needs a session with the harness checked out. |
| P8 item 4 (KLayout flow) | Taken in as `KLAYOUT_FLOW.md`, **mostly unchecked**: KLayout is not installed in this container (`www.klayout.org` download was not available), so DRC/LVS/PCell results are listed as reported by the pad session. |
| P5 | Taken in: `tools/pdk-inspect/` (four scripts, `layers.tsv`, README), copied unchanged from the pad session's `sudel_buecher` branch; each run once on `gf180mcu_ocd_io__asig_5p0`, all exit 0, outputs filed. The two further scripts the proposal suggests (net tracer, `layers.tsv` generator for other PDKs) are not written. |
| P7 | Taken in: `tools/session-facts.sh`, run once; its output shows this session's degraded state (magic/netgen/xschem fail to start for lack of Tcl, klayout absent). |
| P8 item 1 | Taken in: `docopt-ng` (module `docopt`) installed in `pdk_post`; `run_lvs.py --help` works afterwards (tested here). |
| Item 7, `gdsfill` | IIC-OSIC-TOOLS (master `cb0b8b8`, 2026-11-23) installs the Rust `gdsfill@0.1.11` with `cargo install` (`install_eda.sh`; the Python package is gone). Built here in 65 s with 4 CPUs (crates.io reachable). Too long for a script limited to five minutes, so **optional**: `GDSFILL=1`. `gdsfill --help` runs (commands erase, density, fill). Not run on a layout, and the template's `gds-fill` target was not tried. IIC-OSIC-TOOLS master may be newer than its tag 2026.10; I did not check the tag. |

## What the owner has to do by hand
1. Merge the branch (or cherry-pick), paste the regenerated `setup-gf180mcuD.sh` into the environment's Setup script.
2. Add environment variable `USER=root`; confirm `TMPDIR=/var/tmp`.
3. Decide on `GDSFILL=1` (adds about 1 to 2 minutes in the background).
4. After pasting, read `/foss/setup.log` of the first session: the Magic and netgen build lines, `DOCOPT_OK`, and the total.
5. Network: if the Magic / netgen clones or apt fail again, the cause in this container was blocked mirrors, not the script.
