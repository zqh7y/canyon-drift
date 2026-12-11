#!/bin/bash
: > /tmp/phys/traf.txt
for pg in base_b2 idx_a3; do echo "$pg $(/tmp/phys/batch2.sh /tmp/phys/$pg.html 150 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 | tail -1)" >> /tmp/phys/traf.txt; done
echo DONE >> /tmp/phys/traf.txt
