<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# claude-cloud-config

A prebuilt open-source analog EDA toolchain, pinned to the **IIC-OSIC-TOOLS 2026.10** versions, and a setup
setup scripts for **Claude Code cloud sessions**. Made for Chipalooza 2026 designs in IHP **sg13cmos5l**, so that
cloud results come from the same tool versions as the IIC-OSIC-TOOLS container. The same tools are also set up with
**sky130A** and **gf180mcuD** (one PDK per cloud environment; see "Which script when" for what has been tested).

Why prebuilt: a Claude Code cloud environment is cached only if its setup script finishes in about five minutes.
Compiling ngspice alone takes almost that long, so a compiling setup script is never cached and gets cut off.
This setup script only downloads and unpacks.

## Use

Paste the setup script of your PDK (table below) into the cloud environment's **Setup script** (claude.ai/code: the
caret after the session title, then **Edit cloud environment**, then **Setup script**; save with **Save changes**).
Network access: the default package managers plus `www.klayout.org`; for sky130A and gf180mcuD also the hosts that
ciel downloads from (`fossi-foundation.github.io`, and the host of the tarballs it lists; the log shows
`PDK_FAILED` if one is blocked). Environment variables: `PDK_ROOT=/foss/pdks` and `PDK=<PDK>`; gf180mcuD also
`GF_PDK_OPTION=D`, `STD_CELL_LIBRARY=gf180mcu_as_sc_mcu7t3v3` (the Avalon 3.3 V cells the Chipalooza #3 harness
uses; IIC-OSIC-TOOLS sets `gf180mcu_fd_sc_mcu7t5v0`), `TMPDIR=/var/tmp` and `USER=root`. `USER` is an environment
setting, not set by the setup script: without it the PDK's KLayout-API PCell library fails to load with
`KeyError 'USER'` (`draw_efuse.py:18`; with it, 31 PCells register). In a session, `source .designinit` of a Chipalooza
project sets the rest.

The script logs each step with its time in `/foss/setup.log` (`APT_OK`, `PIP_OK`, `TOOLS_OK`, `PDK_OK`, `OSDI_OK`
(ihp only), `CACE_OK`) and ends with `SETUP_DONE <PDK> <seconds>`. `PDK_DANGLING_LINKS` counts dangling links. For
ihp-sg13cmos5l there are two counts, both expected to be 1:
- under `libs.tech/klayout` (`README.md`). Most of that directory links into `ihp-sg13g2/`, so the PDK's sparse
  checkout includes `ihp-sg13g2/libs.tech/klayout/tech/`. Without it (before 2026-11-03), IHP's main DRC deck and 45
  LVS decks were dangling links, and `run_drc.py` printed "Passed" while every table raised an exception (found by
  cloud session C2).
- under `libs.ref`: `sg13cmos5l_sram` links to `ihp-sg13g2/libs.ref/sg13g2_sram` (44 MB, fetched with `WITH_SRAM=1`,
  then the count is 0). The 84 stdcell schematics of `sg13cmos5l_stdcell` link into `ihp-sg13g2/libs.ref/sg13g2_stdcell/sch`
  (1.2 MB), which the sparse checkout includes since 2026-11-13; before that they dangled. The IO pad library
  `sg13cmos5l_io` consists of real files.

For sky130A and gf180mcuD the count is over the whole PDK (`find -L`) and expected to be 0.

## Notes for the gf180mcuD environment

**Network hosts**, as configured in the owner's environment on 2026-11-26 (read from the environment settings; the
container cannot list them): `www.klayout.org`, `github.com`, `api.github.com`, `fossi-foundation.github.io`,
`release-assets.githubusercontent.com`, `objects.githubusercontent.com`, `gitea.osmocom.org`, `evampire.readthedocs.io`,
`en.wikipedia.org`, and `gf180mcu-pdk.readthedocs.io` (the foundry design manual and the I/O library datasheet). Added
later for an ESD literature search: `www.esda.org`, `esdindustrycouncil.org`, `www.jedec.org`, `ieeexplore.ieee.org`.
The first two serve pages and PDFs to plain `curl`; `www.jedec.org` answers 403 and `ieeexplore.ieee.org` answers 202
with an empty body, so allowing those two did not make them readable. `raw.githubusercontent.com` was reachable without
being listed. The GitHub web pages of repositories outside the session answered 403 to `curl`.

**Documents that are not in the PDK:** the design manual (`google/gf180mcu-pdk`, folder `docs/`) and the pad library
datasheet (`RTimothyEdwards/gf180mcu_ocd_io`, folder `docs/`). Public GitHub repositories can be cloned anonymously
from a cloud session without attaching them. The setup script does not fetch them.

**`run_lvs.py`** of the PDK needs `docopt`; the setup script installs `docopt-ng` (module `docopt`; the PyPI package
`docopt` does not build under Python 3.13). **`gdsfill`** (dummy metal fill, called by the GF180 project template's
`gds-fill` targets) is not installed by default: IIC-OSIC-TOOLS builds it with `cargo install gdsfill@0.1.11`, which took
65 s here and would endanger the five-minute limit. Set the environment variable `GDSFILL=1` to have the script build it
(background, into `/usr/local/bin`; `GDSFILL_OK` in the log). **Tools and references:** `tools/session-facts.sh` prints
what a session has; `tools/pdk-inspect/` (GDS and Magic inspection); `reference/gf180mcuD/` (process facts, where the
rules are, the pad library, the KLayout flow; each page states the commits it was read from).

**The gdsfactory-based PCell library does not load** (`No module named 'gdsfactory'`). This is intended
(`parts/pdk-gf180mcuD.sh`, "not ported"); the message does not mean a broken install. The KLayout-API PCell library
loads once `USER` is set (see "Use").

## Which script when

| PDK | analog flow | with the digital tools |
|---|---|---|
| ihp-sg13cmos5l | `setup-cloud.sh` (the name from before there were three PDKs) | `setup-cloud-digital.sh` |
| sky130A | `setup-sky130A.sh` | `./make-setup.sh sky130A digital` |
| gf180mcuD | `setup-gf180mcuD.sh` | `./make-setup.sh gf180mcuD digital` |

**Tested:** `setup-cloud.sh` end to end (2026-11-13, an Ubuntu 24.04 sandbox with 2 CPUs: 32 s, without KLayout,
which the sandbox could not download). **Not tested:** the ciel download of `setup-sky130A.sh` and
`setup-gf180mcuD.sh`: the session that wrote them could not reach ciel's release index. Their control flow (variant
removal, the xschem and KLayout fixes) was run against a fake `ciel` and a fake PDK tree only. The first real run
shows in `/foss/setup.log` how long the PDK takes; if the five-minute limit is hit, set `CIEL_LIB_OPTS` in the PDK's
part (see there) to fetch fewer libraries. The sky130A and gf180mcuD scripts install what IIC-OSIC-TOOLS 2026.10
installs (open_pdks commit `1689ac3f`; gf180mcuD since 2026-11-22 instead PDK `e7a6777`, Magic 8.3.706 and netgen 1.5.332 built
from source, and YoWASP yosys 0.71 for netgen, which the Chipalooza #3 harness needs, see `parts/pdk-gf180mcuD.sh`), with its xschem/KLayout-tech fixes; not ported: Liberty gzip, Magic bindkeys,
the gdsfactory patches of the KLayout PyCells.

`make-setup.sh` builds the setup scripts from `parts/` (`header.sh`, one `pdk-<PDK>.sh`, optionally `digital.sh`, then
`main.sh`, concatenated in exactly this order; `main.sh` ends with `exit 0`, so it must come last). Edit the parts, run
`./make-setup.sh all`, commit both. The digital part takes about 25 s (tested: Icarus 12.0, Yosys 0.33, Verilator
5.020, cocotb 2.1.0, distro versions, not the IIC-OSIC-TOOLS pins). LibreLane/OpenROAD are not included: harden digital
blocks in the local container. The old `setup-digital.sh`, appended after `setup-cloud.sh` in one pasted script, would
not have run: `setup-cloud.sh` ends with `exit 0`. It is kept unchanged for reference; use the generated `-digital`
script instead.

Minimal-overhead session: paste the script into the **Setup script** field of one environment per row above; select
the design repo (and only that repo) when starting the session. Public repos need no selection to be read, only to be
pushed.

## Contents

| path | |
|---|---|
| `setup-cloud.sh`, `setup-sky130A.sh`, `setup-gf180mcuD.sh` | the setup scripts, generated by `make-setup.sh` from `parts/` |
| `setup-cloud-digital.sh` | `setup-cloud.sh` with the digital tools (generated) |
| `parts/`, `make-setup.sh` | the sources of the setup scripts (see "Which script when") |
| `setup-digital.sh` | the old add-on, kept unchanged; superseded by `parts/digital.sh` |
| `tools/foss-tools-iic2026.10-ubuntu24.04-x86_64.tar.xz` | unpacks to `/foss/tools`: xschem, magic, netgen, ngspice, OpenVAF (`openvaf-r`), the IIC-OSIC-TOOLS `sak-*` scripts, and the IHP OSDI models compiled for one PDK commit |
| `tools/BUILDINFO` | the exact source commits, compiler, date (also inside the archive) |
| `sources/sources-iic2026.10.tar.xz` | the sources of those commits (`git archive`), plus OpenVAF's `Cargo.lock` after `cargo update` |
| `recipe/setup-build-from-source.sh` | the setup script that compiled them |

| tool | version |
|---|---|
| xschem | `d76e6cc7` (3.4.8RC) |
| magic | 8.3.685 (gf180mcuD: 8.3.706, built from source by `parts/pdk-gf180mcuD.sh`) |
| netgen | 1.5.324 (gf180mcuD: 1.5.332, likewise) |
| ngspice | ngspice-47 (`--enable-osdi --enable-xspice --enable-klu --enable-openmp`) |
| OpenVAF | `dd05b5e2` (`mb-experimental`, `openvaf-r`) |
| `sak-*` scripts | IIC-OSIC-TOOLS tag 2026.10 |
| KLayout, klayout-pex | 0.30.12, 0.6.8 (installed by the setup script, not in the archive) |
| CACE | 2.11.0, under `python3.12` with Ubuntu's `python3-tk` (installed by the setup script; `python3` is 3.13, which has no Tk) |
| IHP-Open-PDK (iic-jku fork) | `df4c5054` (cloned by the setup script; the archive's OSDI models match it) |

## Where it runs

The binaries are built for x86_64 Linux against Ubuntu 24.04's libraries and are installed at the fixed path
`/foss/tools` (the IIC-OSIC-TOOLS layout; the tools look for their own support files there). They run in Claude
Code cloud sessions, on GitHub Actions `ubuntu-24.04` runners and on Ubuntu 24.04 machines or containers. They
don't run on older distributions, macOS or ARM.

## Provenance

Built once in a Claude Code cloud session on 2026-10-30, with the recipe in `recipe/`. Not yet built by CI.

## Licenses

The scripts in this repository: Apache-2.0. The tools keep their own licenses: xschem GPL-2.0-or-later, netgen GPL-1.0,
OpenVAF GPL-3.0, magic (Regents of the University of California, permissive), ngspice (its `COPYING`), `sak-*`
scripts Apache-2.0. Their sources are in `sources/`.
