<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# gf180mcuD in KLayout: what is known

**Read from:** open_pdks `e7a6777d157a9d94c7ac757457b9e4309e9e9000`; KLayout 0.30.12 and klayout-pex 0.6.8 as
reported by the pad-structure session. In the cloud session of 2026-12-01 **KLayout was not installed** (`klayout`
not on `PATH`; the setup log shows no KLayout step failing, the download host `www.klayout.org` was not
checked), `kpex --version` printed 0.6.8. So everything marked "unchecked" below was not reproduced. Origin: P8
item 4 (see `PROCESS_FACTS.md`).

## Checked on 2026-12-01 (file reading only)
- DRC command, from the deck: `klayout -b -r $PDK_ROOT/gf180mcuD/libs.tech/klayout/tech/drc/gf180mcu.drc
  -rd input=<gds> -rd topcell=<cell> -rd report=<out.lyrdb> -rd variant=gf180mcuD` (option names as the pad session used
  them; **unchecked** against the loader's `$input` handling).
- LVS: `libs.tech/klayout/tech/lvs/{gf180mcu.lvs, run_lvs.py, gf180_xschem_klayout_spice_convert.py}`; `run_lvs.py`
  line 49 is `from docopt import docopt` (see the `docopt-ng` change in the README / `parts/pdk-gf180mcuD.sh`).
- PCells: `libs.tech/klayout/tech/pymacros/klayout_api_cells/` (bjt, cap_mim, cap_mos, diode, efuse, fet, mos, res);
  `draw_efuse.py:18` reads `os.environ["USER"]`, so an unset `USER` raises `KeyError`. Also `pymacros/cells`,
  `sealring_cells`.

## Unchecked (reported by the pad session, not reproduced here)
- 777 rules, about 30 s for a pad cell; on a single cell the die-coverage rules (PL.8, M<n>.4, MT.3, DCF.1a/b) fire
  and mean nothing.
- LVS: `diode_nd2ps_*` extracted only where an LVPWELL is drawn; `*_dss` FETs need ESD_MK, SAB and LVS_Source, and the
  `gf180mcu_ocd_io` GDS has no LVS_Source layer; no pad cell of `gf180mcu_ocd_io` or `gf180mcu_fd_io` passes.
- 31 device PCells in library `gf180mcu_klayoutapi` once `USER` is set; no ESD, guard-ring, via-stack or bond-pad PCell.
- `kpex --pdk gf180mcuD --gds <gds> --cell <cell> --2.5D --out_dir <dir>` (capacitances only).
