#!/bin/bash
# par.sh NT "seed1 seed2 ..." "cfg1" "cfg2" ...   — every (cfg, seed) in parallel (up to the cores), then a summary per cfg
NT=$1; SEEDS=$2; shift 2
OUT=$(mktemp -d)
i=0
for cfg in "$@"; do for s in $SEEDS; do
  python3 -u /tmp/phys/hwy/sweep3.py $s $NT "$cfg" > $OUT/r_${i}_${s}.json 2>$OUT/e_${i}_${s}.txt &
  i=$((i+1))
  while [ $(jobs -r | wc -l) -ge ${PAR:-4} ]; do sleep 1; done
done; done
wait
python3 - "$OUT" <<'PY'
import json, glob, sys, collections
R = collections.OrderedDict()
for f in sorted(glob.glob(sys.argv[1] + '/r_*.json')):
    for line in open(f):
        line = line.strip()
        if line.startswith('{'): d = json.loads(line); R.setdefault(d['cfg'], []).append(d)
for cfg, L in R.items():
    k = len(L); avg = lambda key: round(sum(d[key] for d in L) / k, 2)
    print(json.dumps(dict(cfg=cfg, runs=k, v=round(avg('v')), vmin=min(d['vmin'] for d in L), vmax=max(d['vmax'] for d in L), slow=sum(d['slow'] for d in L), drift=avg('drift'), presses=sum(d['presses'] for d in L), walls=sum(d['walls'] for d in L), carHits=sum(d['carHits'] for d in L), passes=sum(d['passes'] for d in L))))
for f in glob.glob(sys.argv[1] + '/e_*.txt'):
    t = open(f).read().strip()
    if t: print('ERR', f, t[-300:])
PY
