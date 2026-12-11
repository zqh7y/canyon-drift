#!/bin/bash
# traf2.sh page out "label|ovr"... : 16 roads with traffic each
PAGE=$1; OUT=$2; shift 2; : > $OUT
for cfg in "$@"; do L="${cfg%%|*}"; O="${cfg#*|}"; echo "$L $(OVR="$O" /tmp/phys/batch2.sh $PAGE 150 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 | tail -1)" >> $OUT; done; echo DONE >> $OUT
