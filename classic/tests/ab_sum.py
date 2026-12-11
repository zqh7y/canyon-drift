import sys, json, glob, collections
def load(tag):
    R = {}
    for f in glob.glob(f'/tmp/phys/ab_{tag}_*.txt'):
        for l in open(f):
            if l.startswith('{'): r = json.loads(l); R[r['seed']] = r
    return R
for tag in sys.argv[1:]:
    R = load(tag); n = len(R)
    if not n: continue
    hits = sum(len(r.get('phits', [])) for r in R.values()); mins = sum(r['audit']['tr']['t'] for r in R.values())
    tr = collections.Counter(); cp = collections.Counter()
    for r in R.values():
        for k, v in r['audit']['tr'].items(): tr[k] += v
        for k, v in r['audit']['cop'].items():
            if k != 'reach': cp[k] += v
    st = collections.Counter()
    for r in R.values():
        for k, v in r['cop'].items(): st[k] += v
    bumps = sum(len(r.get('bumpList', [])) for r in R.values())
    vis = sum(1 for r in R.values() for b in r.get('bumpList', []) if b[7] == 'ON')
    print(f"{tag:6} runs {n}  wall/min {sum(r['wall'] for r in R.values())/n:.2f}  carHits {hits} ({sum(r['car'] for r in R.values())/n:.2f}/min)  drift {sum(r['drift'] for r in R.values())/n:.1f}  speed {sum(r['speed'] for r in R.values())/n:.0f}  AIbumps {bumps} (visible {vis})")
    print(f"        traffic: stuck {tr['stuck']:.1f}s spin {tr['spin']:.1f}s hardBrake {tr['hardBrake']:.1f}s edge {tr['edge']:.0f}s offroad {tr['offroad']:.1f}s | police: t {cp['t']:.0f}s stuck {cp['stuck']+cp['stuckLot']:.1f}s spin {cp['spin']:.1f}s fastBend {cp['fastBend']:.1f}s linger {cp['linger']:.1f}s offroad {cp['offroad']:.1f}s unreached {cp['unreached']}")
    print(f"        chases {st['chases']} busted {st['busted']} escaped {st['escaped']} headOn {st['headOn']} behind {st['behind']} fromLot {st['fromLot']} traps {st['traps']}")
