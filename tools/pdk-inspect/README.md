<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# pdk-inspect

Read-only scripts to get numbers out of Magic `.mag` and GDS files. Copied unchanged from the pad-structure session
(`tatzelbrumm/gf180_cm_ip__single2diff2single`, branch `sudel_buecher`,
`sudelbuecher/logs/pad_esd_exploration/tools/`). Run Python with `-I`. They never write a layout. The GDS tools need
`klayout.db` (works in the gf180mcuD environment's `python3`).

```bash
R=$PDK_ROOT/gf180mcuD/libs.ref/gf180mcu_ocd_io; C=gf180mcu_ocd_io__asig_5p0
python3 -I magtree.py $R/mag $C 2                         # hierarchy, instance counts, device tiles
python3 -I gds_layers.py $R/gds/gf180mcu_ocd_io.gds $C layers.tsv          # per-layer polygons, area, bbox
python3 -I gds_shapes.py $R/gds/gf180mcu_ocd_io.gds $C layers.tsv 34/0 10  # merged shapes of Metal1, at most 10
python3 -I gds_rings.py  $R/gds/gf180mcu_ocd_io.gds $C 22/0               # ring polygons of COMP, ring widths
```

`layers.tsv`: GDS number, name, `.lyp` line of the 119 layers of `gf180mcu.lyp` (one regular expression over
`<source>NAME L/D@1</source>`). It is for gf180mcuD, open_pdks `e7a6777`; regenerate for another PDK.
Run once on 2026-12-01 against the installed `gf180mcu_ocd_io__asig_5p0` (all four exit 0); outputs are filed on the
`sudel_buecher` branch under `sudelbuecher/logs/`.
