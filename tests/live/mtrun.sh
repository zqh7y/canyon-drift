#!/bin/bash
# mtrun.sh "cfg" "seeds": mtn.py per seed (8 at a time); mountain pace, following, left lane, hits off the highway
CFG=$1; SEEDS=${2:-"1 2 4 6 9 11 14 17 21 25 30 33 37 41 45 50"}; OUT=$(mktemp -d)
for sd in $SEEDS; do timeout 900 python3 /home/claude/canyon-drift/tests/live/mtn.py $sd 70 "$CFG" > $OUT/r_$sd.txt 2>&1 & while [ $(jobs -r | wc -l) -ge ${PAR:-8} ]; do sleep 1; done; done; wait 2>/dev/null
python3 - "$OUT" "$CFG" <<'PY'
import json, glob, sys
V = F = Lf = N = 0; H = []; HH = 0; W = {}
for f in glob.glob(sys.argv[1] + '/r_*.txt'):
    try: r = json.loads(open(f).read().splitlines()[0])
    except Exception: print('ERR', f); continue
    [W.__setitem__(k, W.get(k, 0) + v) for k, v in r.get('why', {}).items()]; V += r['v'] * r['n']; N += r['n']; F += r['fol'] * r['n']; Lf += r['left'] * r['n']
    for h in r.get('hits', []):
        if h.get('hwy', 0) < 0.3: H.append(h)
        else: HH += 1
print(json.dumps({'cfg': sys.argv[2][:50], 'v': round(V / max(1, N)), 'fol': round(F / max(1, N), 3), 'left': round(Lf / max(1, N), 3), 'mtnHits': len(H), 'mtnBig': sum(1 for h in H if h['imp'] > 110), 'hwyHits': HH, 'why': W}))
for h in H: print('   ', json.dumps(h))
PY
