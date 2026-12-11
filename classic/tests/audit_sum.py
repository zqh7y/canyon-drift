import sys, json, collections
TR = collections.Counter(); CP = collections.Counter(); reach = []; ev = collections.Counter(); evs = collections.defaultdict(list)
bumps = collections.Counter(); runs = 0; hits = 0; car = 0; mins = 0; chases = collections.Counter()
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
    m = r.get('m', 0)
    hits += r['hits']; car += r['car']
    for k, v in r['cop'].items():
        if isinstance(v, (int, float)): chases[k] += v
print('runs', runs)
t = TR['t']; print('TRAFFIC car-seconds %.0f' % t)
for k in ['offroad', 'wrong', 'stuck', 'spin', 'edge', 'tightPass']: print('  %-10s %.1f s  (%.2f%%)' % (k, TR[k], 100 * TR[k] / max(1, t)))
for k in ['wobble', 'popIn', 'popOut']: print('  %-10s %d' % (k, TR[k]))
t = CP['t']; print('POLICE car-seconds %.0f' % t)
for k in ['offroad', 'wrong', 'stuck', 'spin', 'linger']: print('  %-10s %.1f s  (%.2f%%)' % (k, CP[k], 100 * CP[k] / max(1, t)))
for k in ['popIn', 'popOut', 'ram', 'unreached']: print('  %-10s %d' % (k, CP[k]))
if reach: print('  reach time: n=%d median %.1f s  max %.1f s' % (len(reach), sorted(reach)[len(reach) // 2], max(reach)))
print('AI-AI bumps', dict(bumps), ' player wall hits/min avg %.2f car hits/min avg %.2f' % (hits / max(1, runs), car / max(1, runs)))
print('chase stats', dict(chases))
for k in sorted(evs): print('EV', k, ev[k], evs[k][:4])
