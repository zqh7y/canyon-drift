#!/bin/bash
# sweep.sh page secs "label|override js" ...   (16 maps each)
PAGE=$1; SECS=$2; shift 2
for v in "$@"; do
  label="${v%%|*}"; ovr="${v#*|}"
  res=$(OVR="$ovr" /tmp/phys/batch.sh $PAGE $SECS $(seq 1 16) | tail -1)
  echo "$label  ${res#MEAN }"
done
