p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# ---- canvases: freed instantly (phones otherwise keep their memory until much later), smaller spare pool
sub("""function releaseCanvas(c) {
  if (!c || c.shared) return;
  const pool = c.opaque ? POOL.o : POOL.a;
  if (pool.length < 32) pool.push(c);
}""", """function freeCanvas(c) { if (c && !c.shared) { c.width = 0; c.height = 0; } }   // gives the memory back right away
function releaseCanvas(c) {
  if (!c || c.shared) return;
  const pool = c.opaque ? POOL.o : POOL.a;
  if (pool.length < 12) pool.push(c); else freeCanvas(c);
}""")
sub("""  POOL.o.length = 0; POOL.a.length = 0; TILES.length = 0;""", """  for (const c of POOL.o) freeCanvas(c);
  for (const c of POOL.a) freeCanvas(c);
  for (const t of TILES) if (t) { t.width = 0; t.height = 0; }
  if (OV) { OV.width = 0; OV.height = 0; }
  POOL.o.length = 0; POOL.a.length = 0; TILES.length = 0;""")
# ---- map pieces the road has left behind keep only their finished picture
sub("""  for (const [i0, i1] of runs) drawWallShadows(g, i0, i1);""", """  for (const [i0, i1] of runs) drawWallShadows(g, i0, i1);
  ch.maxI = runs.length ? runs[runs.length - 1][1] : -1;""")
sub("function markDirty(ch, x0, y0, x1, y1) {\n  if (!ch.comp) return;", "function markDirty(ch, x0, y0, x1, y1) {\n  if (!ch.comp || ch.frozen) return;")
sub("    if (!ch.comp || !D) continue;\n    const w = D[2] - D[0]", "    if (!ch.comp || !D || ch.frozen) continue;\n    const w = D[2] - D[0]")
sub("""  if (frameN % 90 === 0) {
    for (const [k, ch] of chunks) {
      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1300 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1900) {
        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }
        releaseChunk(ch);
      }
    }
  }""", """  if (frameN % 90 === 0) {
    for (const [k, ch] of chunks) {
      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1150 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1700) {
        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }
        releaseChunk(ch);
      } else if (ch.comp && !ch.frozen && ch.maxI >= 0 && ch.maxI < car.hint - 160) {
        // the road here is behind us for good: keep the finished picture, drop the layers it was made from
        DIRTY.delete(ch); ch.dirty = null;
        releaseCanvas(ch.top); releaseCanvas(ch.floor); releaseCanvas(ch.leafC);
        ch.top = ch.floor = ch.leafC = null; ch.fg = ch.lg = null; ch.frozen = true;
      }
    }
  }
  if (frameN % 600 === 0) trimRoad();""")
sub("""  ch.top = ch.floor = ch.leafC = ch.comp = null; ch.fg = ch.lg = ch.cg = null; ch.topDone = false; ch.dirty = null;""",
    """  ch.top = ch.floor = ch.leafC = ch.comp = null; ch.fg = ch.lg = ch.cg = null; ch.topDone = false; ch.dirty = null; ch.frozen = false;""")
# ---- road far behind the car is forgotten (memory stays flat however long you play)
sub("const RI = { i: 0, lat: 0, p: null, far: false };", """const DEAD_PT = Object.freeze({ x: 0, y: 1e9, s: -1e9, a: 0, tx: 0, ty: -1, nx: 1, ny: 0, wl: EDGE, wr: EDGE, rl: 0, rr: 0, hw: ROAD_HW, k: 0, ks: 0, cl: 0, cr: 0, up: 1, conc: false, pw: 0 });
function trimRoad() {
  const cut = Math.min(car.hint - 2600, road.fin - 3000);
  if (!(cut > (road.trimmed || 0))) return;
  for (let i = road.trimmed || 0; i < cut; i++) road.pts[i] = DEAD_PT;
  road.trimmed = cut;
  for (const M of [RG, GG]) for (const [key, list] of M) { if (list.length && list[list.length - 1] < cut) M.delete(key); }
}
const RI = { i: 0, lat: 0, p: null, far: false };""")
# ---- keep watching the speed the whole time: if the phone slows down later (heat), go lighter; lastly a steady 30
a = s.index("function watchSpeed(real) {")
b = s.index("function setTier(t) {")
s = s[:a] + """let lowN = 0, FPS30 = false;
function watchSpeed(real) {
  if (!HZ_CAP && RAFS.length >= 40) {
    const q = RAFS.slice().sort((u, v) => u - v)[Math.floor(RAFS.length * 0.25)];
    if (q < 9.5) HZ_CAP = true;            // display faster than ~105 Hz
  }
  if (!READY || performance.now() - readyAt < 1500) return;
  tierT += real; tierN++;
  if (tierT < 3) return;
  const f = tierN / tierT;
  tierT = 0; tierN = 0;
  lowN = f < (FPS30 ? 26 : 44) ? lowN + 1 : 0;
  if (lowN >= 2) {                          // slow for ~6 s, at any point in the session
    lowN = 0;
    if (TIER < TIERS.length - 1) setTier(TIER + 1);
    else FPS30 = true;                      // already lightest: hold a steady 30 instead of a shaky 35-45
  }
}
""" + s[b:]
sub("  if (HZ_CAP && now - last < 14) return;", "  if ((FPS30 && now - last < 30) || (HZ_CAP && now - last < 14)) return;")
sub("let HZ_CAP = false, tierT = 0, tierN = 0, tierFps = 0, tierDone = false, tierPrev = 0;", "let HZ_CAP = false, tierT = 0, tierN = 0;")
# live canvas memory, for checking
sub(" get leak() { let lv = 0;", " get canvasMB() { let px = 0; const add = c => { if (c) px += c.width * c.height; }; for (const ch of chunks.values()) { if (ch.top && !ch.top.shared) add(ch.top); add(ch.floor); add(ch.leafC); add(ch.comp); } for (const c of POOL.o) add(c); for (const c of POOL.a) add(c); for (const t of TILES) add(t); add(OV); return Math.round(px * 4 / 1e5) / 10; }, get leak() { let lv = 0;")
open(p, 'w').write(s)
print('ok')
