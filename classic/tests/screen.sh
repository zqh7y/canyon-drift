#!/bin/bash
# screen.sh page out "label|ovr" ... : 8 open roads each, one line per config
PAGE=$1; OUT=$2; shift 2
: > $OUT
for cfg in "$@"; do
  L="${cfg%%|*}"; O="${cfg#*|}"
  echo "$L $(/tmp/phys/sq6.sh $PAGE "$O" 1 2 3 4 5 6 7 8)" >> $OUT
done
echo DONE >> $OUT
