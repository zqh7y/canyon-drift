#!/bin/bash
# batch2.sh page secs seeds... -> per-seed results + mean (with traffic numbers)
PAGE=$1; SECS=$2; shift 2
for s in "$@"; do node /tmp/phys/harness2_old.js $PAGE $s $SECS "" "$OVR" & done | python3 -c "
import sys, json
rows = [json.loads(l) for l in sys.stdin if l.startswith('{')]
rows.sort(key=lambda r: r['seed'])
for r in rows: print({k: r[k] for k in r if k != 'hitsAt'})
k = ['hits', 'big', 'drift', 'angle', 'speed', 'links', 'wall', 'onT', 'spun', 'car', 'carBig', 'pass', 'slow']
print('MEAN', {x: round(sum(r[x] for r in rows) / len(rows), 2) for x in k})
"
