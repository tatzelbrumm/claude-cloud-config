<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# gf180mcuD: process facts for agents

**Read from:** open_pdks `e7a6777d157a9d94c7ac757457b9e4309e9e9000` (installed by `setup-gf180mcuD.sh`), checked
2026-12-01 in a cloud session on `$PDK_ROOT=/foss/pdks`. Re-check after any change of the PDK commit.
Origin: proposal P1 of the pad-structure session (`tatzelbrumm/gf180_cm_ip__single2diff2single`, branch
`pad_esd_exploration`, `docs/PROPOSALS_FOR_CLAUDE_CLOUD_CONFIG.md`); every line below was re-read in the installed PDK.

## Which build is installed
- `/foss/pdks/gf180mcuD` is a link to `/foss/pdks/ciel/gf180mcu/versions/<commit>/gf180mcuD`.
- `$PDK_ROOT/gf180mcuD/SOURCES` holds `open_pdks <commit>`.
- `$PDK_ROOT/gf180mcuD/.config/nodeinfo.json`: options `MIM_2P0`, `METAL5` (5 metal layers, 1.1 um thick top metal,
  2 fF/um2 MiM, 1k high-sheet-rho poly); Magic build `8.3.693` (minimum); library commits, among them
  `gf180mcu_ocd_io` `6e0e354a`, `gf180mcu_fd_pr` `5e4be872`, `gf180mcu_as_sc_mcu7t3v3` `aa30990f`,
  `gf180mcu_fd_io` `40cdef6d`. The Magic tech file says `version 1.0.588-128-ge7a6777`.

## GDS layer numbers
Names and numbers are in `libs.tech/klayout/tech/gf180mcu.lyp`, inside `<source>NAME L/D@1</source>` (the name is
part of the source element, there is no `<name>` element). Read from there:

| layer | L/D | layer | L/D | layer | L/D |
|---|---|---|---|---|---|
| COMP | 22/0 | Contact | 33/0 | DIODE_MK | 115/5 |
| Nplus | 32/0 | Metal1 | 34/0 | MOS_CAP_MK | 166/5 |
| Pplus | 31/0 | Metal2 | 36/0 | RES_MK | 110/5 |
| Nwell | 21/0 | Metal3 | 42/0 | ESD_MK | 24/5 |
| DNWELL | 12/0 | Metal4 | 46/0 | Latchup_MK | 137/5 |
| LVPWELL | 204/0 | Metal5 | 81/0 | LVS_IO | 119/5 |
| Dualgate | 55/0 | Via1 | 35/0 | LVS_Source | 100/8 |
| Poly2 | 30/0 | Via2 | 38/0 | ISOSUB | 23/5 |
| SAB | 49/0 | Via3 | 40/0 | PR_bndry | 0/0 |
| ESD | 24/0 | Via4 | 41/0 | Pad | 37/0 |

Metal5 is the top metal of this variant (option `METAL5`).

## Devices and models (`libs.tech/ngspice/sm141064.ngspice`)
- 6 V diodes: `.model diode_nd2ps_06v0 d` (line 38379, `bv=11`), `.model diode_pd2nw_06v0 d` (line 38405, `bv=10.5`).
- ESD-style FETs: subcircuits `nfet_06v0_dss` (line 37039) and `pfet_06v0_dss` (line 38075), with parameters `s_sab`,
  `d_sab` (salicide-block lengths).
- `ppolyf_u` sheet resistance `rsh_ppolyf_u`: 350 (typical, line 413), 420 (`res_ss`), 280 (`res_ff`).
- `cap_nmos_06v0` (line 39037): `c = cap_nmos_06v0_corner * L * W * (cvar1 + cvar2*tanh(cvar3*v(1,2) + cvar4))`,
  `cvar1 = 0.001107`, `cvar2 = 0.00107` (so 2.18 fF/um2 at full inversion, if the corner factor is 1: inferred, the
  factor was not looked up).
- No file `libs.tech/ngspice/*.ngspice` contains "esd" or "snapback" (searched, no hit): the PDK has no ESD model.
- Corner sections of the model library: `typical`, `ff`, `ss`, `fs`, `sf` (the first four seen at lines 105 to 201).

## Not re-checked in this pass (from the proposal, **unchecked**)
- `magscale 1 10` meaning one unit = 5 nm for pad `.mag` files: the first lines of
  `gf180mcu_ocd_io__asig_5p0.mag` (`tech gf180mcuD`, `magscale 1 10`) were seen, the conversion was not.
- ngspice-47 rejecting `cap_nmos_06v0 ... m=36` ("unknown parameter (e9)"); model bins ending at W = 100 um;
  Magic's split of contacted diffusion; absence of `gdstk` and `column` in the container.
