<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# gf180mcu_ocd_io: facts for agents

**Read from:** library commit `6e0e354a78793339a4a004a6d9c08990d0eee3e4` as installed by open_pdks `e7a6777d` (checked
2026-12-01). Origin: proposal P3 (see `PROCESS_FACTS.md`). Statements the installed files do not show are in the last
section, marked unchecked.

- Location: `$PDK_ROOT/gf180mcuD/libs.ref/gf180mcu_ocd_io/{gds,lef,lib,mag,spice,verilog,xschem}`.
- Cells (subckts in `spice/gf180mcu_ocd_io.spice`): `asig_5p0`, `bi_24t`, `bi_a`, `bi_t`, `brk2`, `brk5`, `cor`,
  `dvdd`, `dvss`, `fill1`, `fill5`, `fill10`, `fillnc`, `in_c`, `in_s`, `vdd`, `vss`.
- Sizes (`lef/gf180mcu_ocd_io.lef`, `SIZE`): pad cells 75 x 350 um, corner 355 x 355 um.
- `asig_5p0` (`ASIG5V DVDD DVSS VDD VSS`), the whole netlist: `D1` DVSS-DVDD `diode_nd2ps_06v0` 1 x 40 um, m=4;
  `D2` DVSS-ASIG5V `diode_nd2ps_06v0` 3 x 50 um, m=4; `D3` ASIG5V-DVDD `diode_pd2nw_06v0` 3 x 50 um, m=4;
  `XC1` DVDD-DVSS `cap_nmos_06v0` 15 x 15 um, m=36. VDD and VSS are declared `noconn`.
- LEF pin `ASIG5V`: pad rectangle (7.5, 2.0) to (67.5, 62.0) um, then strips at the cell's top edge
  (y = 350 um) of width 2.54 um (e.g. x = 15.34 to 17.88).
- Supply pins of the pad cells are `DVDD DVSS VDD VSS`, not `iovdd iovss`.
- `bi_a` exposes the internal analog node `ANA` (subckt `gf180mcu_ocd_io__bi_a`, pin list).
- `brk2` and `brk5` have only the pin `VSS`.

## Unchecked (from the proposal, not re-read)
- Layout facts (one Metal2 net for the bond pad, no ESD implant / deep n-well / LVS layers in the GDS), digital-pad
  input resistors (about 110 ohm), supply clamps (W = 4 mm), rail passing of break/fill cells, datasheet ratings
  (2 kV HBM, 200 V MM, 500 V CDM, labelled "Target").
- Origin as Tim Edwards' rework of the foundry library `gf180mcu_fd_io`.

## Newer upstream, not installed (added 2026-12-02)
The library repository `github.com/RTimothyEdwards/gf180mcu_ocd_io` has a commit newer than the installed one:
`8cdf780` (2026-12-02, on top of `6e0e354`). Its message: four analog pad variants added, "all cells have been
extracted and validated", GDS of the original cells updated for modified timestamps. Read from a fresh clone's file
list and `netlist/schematic/*.spice` subckt lines (the layout was not read):
- `gf180mcu_ocd_io__asig_noesd` (pins `ASIG DVDD DVSS VDD VSS`: metal straight to the pad, no ESD devices per the commit message),
- `gf180mcu_ocd_io__asig_3p3` and `..._asig_3p3_minesd` (pin `ASIG3V3`; 3.3 V analog pad, diodes to the 3.3 V supply and ground),
- `gf180mcu_ocd_io__asig_5p0_minesd` (pin `ASIG5V`; minimum-ESD version of `asig_5p0`).
They are **not in the PDK this environment installs**: open_pdks `e7a6777` pins `6e0e354`, and as of this check no ciel release
exists for open_pdks HEAD `c0b74da` (404 for `gf180mcu-c0b74da.../gf180mcu_ocd_io.tar.zst`), nor does open_pdks pin `8cdf780`.
The device contents of the new cells were not read.
