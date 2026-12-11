#!/bin/bash
: > /tmp/phys/traf_c.txt
echo "base17 $(/tmp/phys/batch2.sh /tmp/phys/base_b2.html 150 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 | tail -1)" >> /tmp/phys/traf_c.txt
echo "L2c2_17 $(OVR='H.ALWAYS.look = 2.0; H.ALWAYS.calm = 0.2' /tmp/phys/batch2.sh /tmp/phys/idx_a5.html 150 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 | tail -1)" >> /tmp/phys/traf_c.txt
echo DONE >> /tmp/phys/traf_c.txt
