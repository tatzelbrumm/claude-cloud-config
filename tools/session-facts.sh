#!/bin/bash
# SPDX-FileCopyrightText: 2026 Christoph Maier
# SPDX-License-Identifier: Apache-2.0
# Prints what a cloud session of the claude-cloud-config environments has. No network access, no writes.
F=${F:-/foss}; : "${PDK_ROOT:=$F/pdks}"
echo "== setup log (tail) =="; tail -n 5 $F/setup.log 2>&1
echo "== setup markers =="; grep -E '^[A-Z0-9_]+(_OK|_FAILED|_MISSING|_VERSION|_DONE| [0-9])|SETUP_DONE|PDK_DANGLING' $F/setup.log 2>/dev/null | sort -u
P=$PDK_ROOT/${PDK:-gf180mcuD}
echo "== PDK =="; echo "PDK=$PDK PDK_ROOT=$PDK_ROOT STD_CELL_LIBRARY=$STD_CELL_LIBRARY USER=${USER:-<unset>} TMPDIR=${TMPDIR:-<unset>}"
readlink -f $P; cat $P/SOURCES 2>&1
[ -f $P/.config/nodeinfo.json ] && python3 -I - $P/.config/nodeinfo.json <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("nodeinfo commits:", {k:v for k,v in d.get("commit",{}).items()}, "magic:", d.get("build",{}).get("magic"))
for sec in ("iocells","primitive","stdcells"): print(sec, d.get(sec))
PY
echo "== libs.ref =="; ls $P/libs.ref 2>&1 | tr '\n' ' '; echo
echo "== tool versions =="
for t in magic netgen; do echo "$t: $($F/tools/$t/bin/$t --version 2>&1 | tail -1)"; done
echo "ngspice: $(ngspice -v 2>&1 | grep -m1 -i 'ngspice-')"
echo "xschem: $(xschem --version 2>&1 | head -1)"
echo "klayout: $(klayout -v 2>&1 | head -1)"
echo "cace: $(python3.12 -m pip show cace 2>/dev/null | grep -m1 Version)"
echo "python3: $(python3 -V 2>&1)"
python3 -I -c "import klayout.db; print('klayout.db: ok')" 2>&1 | tail -1
echo "gdsfill: $(command -v gdsfill || echo absent)"
echo "== reminder: allowed network hosts cannot be read from inside the container; they are set in the cloud environment's settings =="
