import sys, json, collections
TR = collections.Counter(); CP = collections.Counter(); reach = []; ev = collections.Counter(); evs = collections.defaultdict(list)
bumps = collections.Counter(); runs = 0; hits = 0; car = 0; chases = collections.Counter(); per = []
for l in sys.stdin:
    l = l.strip()
    if not l.startswith('{'):
        if l and not l.startswith('at '): print('LOG', l[:200])
        continue
    r = json.loads(l); a = r['audit']; runs += 1
    for k, v in a['tr'].items(): TR[k] += v
    for k, v in a['cop'].items():
        if k == 'reach': reach += v
        else: CP[k] += v
    for k, t, o in a['ev']: ev[k] += 1; evs[k].append((r['seed'], t, o))
    for k, v in (r.get('bumps') or {}).items(): bumps[k] += v
    hits += r['hits']; car += r['car']
    per.append((r['seed'], r['wall'], r['car'], r['drift'], r['speed']))
    for k, v in r['cop'].items():
        if isinstance(v, (int, float)): chases[k] += v
print('runs', runs, ' per seed (seed, wall/min, car/min, drift, speed):', per)
t = TR['t']; print('TRAFFIC car-seconds %.0f' % t)
for k in ['offroad', 'wrong', 'wrongLane', 'stuck', 'spin', 'edge', 'hardBrake', 'overlap', 'parkOverlap']: print('  %-11s %.1f s  (%.2f%%)' % (k, TR[k], 100 * TR[k] / max(1, t)))
for k in ['wobble', 'popIn', 'popOut']: print('  %-11s %d' % (k, TR[k]))
t = CP['t']; print('POLICE car-seconds %.0f' % t)
for k in ['offroad', 'wrong', 'stuck', 'stuckLot', 'spin', 'linger', 'fastBend', 'blockSpawn']: print('  %-11s %.1f s  (%.2f%%)' % (k, CP[k], 100 * CP[k] / max(1, t)))
for k in ['snap', 'popIn', 'popOut', 'ram', 'unreached']: print('  %-11s %d' % (k, CP[k]))
if reach: print('  reach time: n=%d median %.1f s  max %.1f s' % (len(reach), sorted(reach)[len(reach) // 2], max(reach)))
print('AI-AI bumps', dict(bumps))
print('chase stats', dict(chases))
for k in sorted(evs): print('EV', k, ev[k], evs[k][:5])
