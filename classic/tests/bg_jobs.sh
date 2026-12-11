#!/bin/bash
cd /home/claude/drift/game
cp index.html /tmp/phys/bg_page.html
echo "== traffic v3, 24 seeds"
/tmp/phys/batch2.sh /tmp/phys/bg_page.html 150 1 2 3 4 5 6 7 8 9 10 11 12 | tail -1
/tmp/phys/batch2.sh /tmp/phys/bg_page.html 150 13 14 15 16 17 18 19 20 21 22 23 24 | tail -1
L='H.AI_K.lineMin = 22; H.AI_K.lineVar = 12'
for ov in "$L; H.PCTL.a0 = 0.7; H.PCTL.aMin = 0.66; H.PCTL.aMax = 1.0" \
          "$L; H.PH.power = 250000; H.PCTL.a0 = 0.72; H.PCTL.aMin = 0.68; H.PCTL.aMax = 1.02" \
          "$L; H.PH.power = 300000; H.PH.spinMax = 1300; H.PCTL.a0 = 0.76; H.PCTL.aMin = 0.72; H.PCTL.aMax = 1.06"; do
  echo "== no traffic: $ov"
  OVR="H.TEST.noTraffic = true; $ov" /tmp/phys/batch2.sh /tmp/phys/bg_page.html 150 1 2 3 4 5 6 7 8 9 10 11 12 | tail -1
done
echo DONE
