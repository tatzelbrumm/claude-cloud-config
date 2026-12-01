<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# gf180mcuD: where the design rules are

**Read from:** open_pdks `e7a6777d157a9d94c7ac757457b9e4309e9e9000` (KLayout deck, installed) and
`google/gf180mcu-pdk` commit `de3240d` (design manual, shallow clone of its default branch on 2026-12-01). Re-check after
a change of either. Origin: proposal P2 (see `PROCESS_FACTS.md`).

## KLayout DRC deck (installed)
- Loader: `libs.tech/klayout/tech/drc/gf180mcu.drc` (202 lines). Rules: `libs.tech/klayout/tech/drc/rule_decks/*.rb`
  (41 files, one per layer family: antenna, comp, contact, cup, density, dnwell, dualgate, dummy_*, efuse, esd, geom,
  guard_ring, hres, ldnmos, ldpmos, lres, lvpwell, mcell, metal, metaltop, mim_a, mim_b, mslot, nat, nplus, nwell,
  otp_mk, poly2, pplus, pres, sab, sram_3p3, sram_5p0, via, ymtp_mk, drc_bjt, lvs_bjt).
- A rule's name is the first argument of `.output('NAME', ...)`: list a family with `grep -n "output('" rule_decks/<family>.rb`.
- `esd.rb` codes ESD.1, 2, 3a, 3b, 4a, 4b, 5a, 5b, 6, 7, 8, pl, 9, 10. `sab.rb` codes SB.1 to SB.16 (with a/b variants).
- Not found in the deck (searched `HVNESD`, `HVPESD`, `14.4.5` in `drc/`, no hit): the manual's HV/LV ESD structure
  rules and the I/O latch-up rules. Of the I/O latch-up rule names `IO.<n>` the search was **not** repeated in this pass.
  Treat "DRC clean" as not covering the manual's chapter 14.

## Design manual (not installed with the PDK)
- Repository `github.com/google/gf180mcu-pdk`, folder `docs/physical_verification/design_manual/`: `drm_<chapter>.rst`,
  tables in `tables_clear/<nn>_<name>.csv`. Rendered: `gf180mcu-pdk.readthedocs.io`. A public clone needs no attachment.
- Chapter 14 files present at `de3240d`: `drm_14_3*.rst` (latch-up), `drm_14_4*.rst` (ESD layout guidelines,
  `drm_14_4_1` to `_5`), `drm_14_5*.rst` (ESD characterization, `_1` to `_8`).
- Tables present in `tables_clear/`: 54 (electromigration, two files), 55 (latch-up), 56 (I/O latch-up, two files),
  57, 58, 59 (LV / HV / HV2 SAB MOSFET), 60 to 67 (ESD performance).
- Not read in this pass: the contents of those tables and of the 14.1 / 14.2 sections (operating conditions,
  electromigration), and the electrical-specification tables under `docs/analog/spice/elec_specs/`. Open them before
  quoting a number.
- Pad library datasheet tables: `github.com/RTimothyEdwards/gf180mcu_ocd_io`, `docs/specs/*.csv` (**unchecked**, not cloned).
