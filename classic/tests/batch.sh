#!/bin/bash
# batch.sh page secs seeds... -> per-seed results + mean
PAGE=$1; SECS=$2; shift 2
for s in "$@"; do node /tmp/phys/harness.js $PAGE $s $SECS "" "$OVR" & done | python3 -c "
import sys, json
rows = [json.loads(l) for l in sys.stdin if l.startswith('{')]
rows.sort(key=lambda r: r['seed'])
for r in rows: print(r)
k = ['hits', 'big', 'drift', 'angle', 'speed', 'links', 'wall', 'serr', 'onT', 'over', 'spun']
print('MEAN', {x: round(sum(r[x] for r in rows) / len(rows), 2) for x in k})
"
