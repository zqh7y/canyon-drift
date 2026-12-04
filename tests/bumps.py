import sys, json, collections
C = collections.Counter(); L = []
for l in sys.stdin:
    if not l.startswith('{'): continue
    r = json.loads(l)
    for b in r.get('bumpList', []):
        k = tuple(sorted([b[1], b[2]])); C[(k, b[7])] += 1; L.append((r['seed'],) + tuple(b))
for k, n in C.most_common(): print(n, k)
print('--- samples')
for x in L[:40]: print(x)
