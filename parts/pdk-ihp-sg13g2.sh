# SPDX-FileCopyrightText: 2026 Christoph Maier
# SPDX-License-Identifier: Apache-2.0
#
# ---- PDK: ihp-sg13g2 (full BiCMOS: CMOS plus SiGe HBTs; IHP-Open-PDK, iic-jku fork, sparse checkout at PDK_REV) ----
# Defines PDK_NAME, pdk_fetch (runs in the background, in parallel with the tools) and pdk_post (runs after `wait`).
PDK_NAME=ihp-sg13g2
PDK_REV=df4c5054ee8ca481c3eb873687274f28cdb50b1e          # same commit as parts/pdk-ihp-sg13cmos5l.sh
# The whole ihp-sg13g2/ tree is about 795 MB at PDK_REV. Left out (sizes at PDK_REV):
#   libs.doc/          443 MB  (436 MB of it is libs.doc/meas, device measurement data)
#   libs.tech/openems/  59 MB  libs.tech/gnucap/ 20 MB  (simulators the toolchain doesn't have)
#   libs.ref/sg13g2_sram/ 44 MB  (fetched with WITH_SRAM=1)
# Later lines of a no-cone sparse-checkout list win, so each "!" line removes a folder that the first line added.
WITH_SRAM=${WITH_SRAM:-0}

pdk_fetch() {
  S="/ihp-sg13g2/ !/ihp-sg13g2/libs.doc/ !/ihp-sg13g2/libs.tech/openems/ !/ihp-sg13g2/libs.tech/gnucap/
     !/ihp-sg13g2/libs.ref/sg13g2_sram/"
  [ "$WITH_SRAM" = 1 ] && S="$S /ihp-sg13g2/libs.ref/sg13g2_sram/"
  git clone -q --filter=blob:none --no-checkout https://github.com/iic-jku/IHP-Open-PDK $F/pdks/IHP-Open-PDK \
    && cd $F/pdks/IHP-Open-PDK \
    && git sparse-checkout set --no-cone $S \
    && git checkout -q $PDK_REV \
    && git submodule update -q --init --depth 1 ihp-sg13g2/libs.tech/klayout/python/pycell4klayout-api \
         ihp-sg13g2/libs.tech/klayout/python/pypreprocessor \
    && ln -sfn $F/pdks/IHP-Open-PDK/ihp-sg13g2 $F/pdks/ihp-sg13g2 && ok PDK \
    && echo "PDK_DANGLING_LINKS libs.tech $(find $F/pdks/ihp-sg13g2/libs.tech -xtype l | wc -l)" \
    && echo "PDK_DANGLING_LINKS libs.ref $(find $F/pdks/ihp-sg13g2/libs.ref -xtype l | wc -l)"
}

pdk_post() {
  # OSDI models (PSP103 MOSFETs, r3_cmc resistors, MOS varactor, MOM capacitors). The HBTs are VBIC (level 9),
  # built into ngspice, and need none. The tools archive holds prebuilt OSDI files for ihp-sg13cmos5l only, so for
  # ihp-sg13g2 they are compiled here (about 20 s) unless a prebuilt set for PDK_REV is added to the archive later.
  O=$F/pdks/ihp-sg13g2/libs.tech/ngspice/osdi; mkdir -p $O
  if ls $F/tools/osdi/ihp-sg13g2-$PDK_REV/*.osdi > /dev/null 2>&1; then
    cp $F/tools/osdi/ihp-sg13g2-$PDK_REV/*.osdi $O/ && ok OSDI
  else
    ( cd $F/pdks/ihp-sg13g2/libs.tech/verilog-a && PATH=$F/tools/openvaf/bin:$PATH \
        ./openvaf-compile-va.sh --compile-model-generic && ok OSDI_COMPILED )
  fi
}
