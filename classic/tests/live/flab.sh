#!/bin/bash
# flab.sh SECS "seeds" "cfg1" "cfg2" ...: freelane.py for each, summed per cfg
SECS=$1; SEEDS=$2; shift 2; OUT=$(mktemp -d); i=0
for cfg in "$@"; do for s in $SEEDS; do
  python3 -u /home/claude/canyon-drift/tests/live/freelane.py $s $SECS "$cfg" > $OUT/r_${i}_${s}.txt 2>&1 &
  while [ $(jobs -r | wc -l) -ge ${PAR:-6} ]; do sleep 1; done
done; i=$((i+1)); done; wait
python3 - "$OUT" "$@" <<'PY'
import json, glob, sys
out, cfgs = sys.argv[1], sys.argv[2:]
for i, cfg in enumerate(cfgs):
    L = []
    for f in glob.glob(f'{out}/r_{i}_*.txt'):
        try: L.append(json.loads(open(f).read().strip().splitlines()[0]))
        except Exception as e: print('ERR', f, open(f).read()[-200:])
    if not L: continue
    k = len(L); st = lambda key: sum(d['stats'][key] for d in L)
    print(json.dumps(dict(cfg=cfg[:40], runs=k, v=round(sum(d['v'] for d in L) / k), walls=sum(d['walls'] for d in L), inFree=round(sum(d['inFreeAvg'] for d in L) / k, 2), shifts=sum(d['shifts'] for d in L), honks=sum(d['honks'] for d in L), hits=st('hits'), carHits=st('carHits'), slowT=round(st('slowT'), 1), passes=st('passes'))))
PY
