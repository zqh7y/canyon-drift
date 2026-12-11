#!/bin/bash
SECS=$1; SEEDS=$2; shift 2; OUT=$(mktemp -d); i=0
for cfg in "$@"; do for s in $SEEDS; do
  python3 -u /home/claude/canyon-drift/tests/live/mtn.py $s $SECS "$cfg" > $OUT/r_${i}_${s}.txt 2>&1 &
  while [ $(jobs -r | wc -l) -ge ${PAR:-6} ]; do sleep 1; done
done; i=$((i+1)); done; wait
python3 - "$OUT" "$@" <<'PY'
import json, glob, sys
out, cfgs = sys.argv[1], sys.argv[2:]
for i, cfg in enumerate(cfgs):
    L = []
    for f in glob.glob(f'{out}/r_{i}_*.txt'):
        try: L.append(json.loads(open(f).read().strip().splitlines()[0]))
        except Exception as e: print('ERR', f, open(f).read()[-300:])
    if not L: continue
    k = len(L); st = lambda key: sum(d['stats'][key] for d in L)
    print(json.dumps(dict(cfg=cfg[:60], runs=k, n=sum(d['n'] for d in L), v=round(sum(d['v'] * d['n'] for d in L) / max(1, sum(d['n'] for d in L))), slow=sum(d['slow'] for d in L), honks=sum(d['honks'] for d in L), hits=st('hits'), big=st('big'), carHits=st('carHits'), carBig=st('carBig'), passes=st('passes'), drift=round(st('driftT') / max(1, st('t')), 2), left=round(sum(d['left'] * d['n'] for d in L) / max(1, sum(d['n'] for d in L)), 3), tleft=round(sum(d['tleft'] * d['tn'] for d in L) / max(1, sum(d['tn'] for d in L)), 3), stuck=sum(1 for d in L for h in d['hk'] if h[2] == 'stuck'), fol=round(sum(d['fol'] * d['n'] for d in L) / max(1, sum(d['n'] for d in L)), 3), hitsLog=[[h['car'][0], h['car'][1], h['imp']] for d in L for h in d.get('hits', [])])))
PY
