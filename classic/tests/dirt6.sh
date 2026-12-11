#!/bin/bash
PAGE=$1; O=${2:-}; shift 2; SEEDS=${@:-1 2 3 4 5 6}
for s in $SEEDS; do node /tmp/phys/harness_dirt.js $PAGE $s 150 "" "H.TEST.noTraffic = true; $O" & done 2>&1 | python3 -c "
import sys, json
rows = [json.loads(l) for l in sys.stdin if l.startswith('{')]
D = {}
for r in rows:
  for k, v in r['dirt'].items():
    if isinstance(v, (int, float)) and not isinstance(v, bool): D[k] = D.get(k, 0) + v
k = ['hits', 'big', 'drift', 'speed', 'spun']
print('MEAN', {x: round(sum(r[x] for r in rows) / len(rows), 3) for x in k}, 'DIRT', {k: round(v, 1) for k, v in D.items()}, 'sideOnDirt%', round(100 * D.get('sideD', 0) / max(1, D.get('td', 1)), 1))"
