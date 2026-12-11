#!/bin/bash
PAGE=$1; OUT=$2; shift 2; : > $OUT
for cfg in "$@"; do L="${cfg%%|*}"; O="${cfg#*|}"; echo "$L $(/tmp/phys/dirt6.sh $PAGE "$O" 1 2 3 4 5 6 7 8)" >> $OUT; done; echo DONE >> $OUT
