#!/bin/bash
# no traffic, 12 seeds, several drift styles
cd /home/claude/drift/game
cp index.html /tmp/phys/sweep_page.html
for ov in "" \
  "H.PCTL.a0 = 0.7; H.PCTL.aMin = 0.66; H.PCTL.aMax = 1.0" \
  "H.PCTL.a0 = 0.7; H.PCTL.aMin = 0.66; H.PCTL.aMax = 1.0; H.AI_K.lineMin = 20; H.AI_K.lineVar = 14" \
  "H.PCTL.a0 = 0.78; H.PCTL.aMin = 0.74; H.PCTL.aMax = 1.08; H.AI_K.lineMin = 20; H.AI_K.lineVar = 14" \
  "H.AI_K.lineMin = 22; H.AI_K.lineVar = 12"; do
  echo "== $ov"
  OVR="H.TEST.noTraffic = true; $ov" /tmp/phys/batch2.sh /tmp/phys/sweep_page.html 150 1 2 3 4 5 6 7 8 9 10 11 12 | tail -1
done
