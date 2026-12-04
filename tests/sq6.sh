#!/bin/bash
# sq6.sh page [ovr] [seeds...]: open-road straights/bends sideways + hits
PAGE=$1; O=${2:-}; shift 2; SEEDS=${@:-1 2 3 4 5 6}
for s in $SEEDS; do node /tmp/phys/harness_sq.js $PAGE $s 150 "" "H.TEST.noTraffic = true; $O" & done 2>&1 | python3 -c "
import sys,json
rows=[json.loads(l) for l in sys.stdin if l.startswith('{')]
k=['hits','big','drift','speed','spun']; print('MEAN',{x:round(sum(r[x] for r in rows)/len(rows),3) for x in k}, 'stSide', round(sum(r['straights']['side'] for r in rows)/len(rows),1), 'stSlip', round(sum(r['straights']['slipDeg'] for r in rows)/len(rows),1), 'stHold', round(sum(r['straights']['hold'] for r in rows)/len(rows),1), 'bdSide', round(sum(r['bends']['side'] for r in rows)/len(rows),1), 'hitSeeds', [r['seed'] for r in rows if r['hits']>0])"
