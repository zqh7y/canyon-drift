#!/bin/bash
# usage: ab.sh <html> <tag> "<seeds>" <secs>
H=$1; TAG=$2; SEEDS=$3; SECS=$4
for s in $SEEDS; do node /tmp/phys/audit2.js $H $s $SECS "" "" > /tmp/phys/ab_${TAG}_$s.txt 2>&1 & done; wait
