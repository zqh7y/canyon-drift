#!/bin/bash
: > /tmp/phys/traf_d.txt
echo "before_dirt $(/tmp/phys/batch2.sh /tmp/phys/index_before_dirt.html 150 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 | tail -1)" >> /tmp/phys/traf_d.txt
echo "dirt $(/tmp/phys/batch2.sh /tmp/phys/idx_dirt.html 150 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 | tail -1)" >> /tmp/phys/traf_d.txt
echo DONE >> /tmp/phys/traf_d.txt
