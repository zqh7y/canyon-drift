#!/bin/bash
# usage: stage_eval.sh page.html seeds secs  -> per-stage wall hits/min, car hits/min, drift %, speed
PAGE=$1; SEEDS=${2:-"1 2 3 4 5 6 7 8"}; SECS=${3:-240}
for s in $SEEDS; do node /tmp/phys/harness_cop2.js $PAGE $s $SECS "" "" & done 2>&1 | grep -v "^\s*at " | python3 -c "
import sys, json
J = [0,0,0]; T = [0]*4; Hh = [0]*4; D = [0]*4; V = [0]*4; C = [0]*4; tot = []
for l in sys.stdin:
    l = l.strip()
    if l.startswith('{'):
        r = json.loads(l); pk = r['pk']; J = [a + b for a, b in zip(J, r.get('jumps', [0,0,0]))]; tot.append((r['hits'], r['car'], r['drift'], r['speed']))
        for k in range(len(pk['t'])): T[k] += pk['t'][k]; Hh[k] += pk['hits'][k]; D[k] += pk['drift'][k]; V[k] += pk['v'][k]; C[k] += pk['car'][k]
    elif l: print('LOG', l[:200])
for k, name in enumerate(['forest', 'offroad', 'sakura', 'city']):
    if T[k] > 0: print(f'{name:8s} {T[k]/60:5.1f} min  wall hits/min {Hh[k]/(T[k]/60):.2f}  car hits/min {C[k]/(T[k]/60):.2f}  drift {100*D[k]/T[k]:.0f}%  speed {V[k]/T[k]:.0f}')
print('jumps', J[0], 'clean landings', J[1], 'air time', round(J[2], 1)); n = len(tot); print('all: wall/min %.2f car/min %.2f drift %.0f%% speed %.0f' % tuple(sum(t[i] for t in tot)/n for i in range(4)))
"
