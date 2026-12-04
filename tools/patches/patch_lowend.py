p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# ---- render tiers: if the device can't keep up, rebuild the map at a lower resolution with fewer extras
sub("const MAX_PIX = 0.42e6;          // cap on canvas pixels so phones stay smooth",
    "const TIERS = [0.42e6, 0.26e6, 0.16e6];   // canvas pixels per tier (lighter tiers also drop extras)\nlet TIER = 0, MAX_PIX = TIERS[0];")
sub("  const ri = recycle(smoke, 64);", "  const ri = recycle(smoke, TIER ? 36 : 64);")
sub("  if (flying.length > 120) return;", "  if (flying.length > (TIER ? 60 : 120)) return;")
sub("flying.length < 130; k++) {", "flying.length < (TIER ? 66 : 130); k++) {")
sub("function drawAmbience() {", "function drawAmbience() {\n  if (TIER) return;")
sub("  if (OV) ctx.drawImage(OV, 0, 0);", "  if (OV && !TIER) ctx.drawImage(OV, 0, 0);")
# ---- real-time speed even at a low frame rate (no slow motion), physics in small steps
sub("  const n = 2;\n  for (let i = 0; i < n; i++) updateCar(dt / n);", "  const n = Math.max(2, Math.ceil(dt * 120));\n  for (let i = 0; i < n; i++) updateCar(dt / n);")
sub("  const real = (now - last) / 1000, dt = Math.min(real, 1 / 30); last = now;",
    """  // 120 Hz screens: run a steady 60 instead of an uneven 70-120
  if (HZ_CAP && now - last < 14) return;
  const real = (now - last) / 1000, dt = Math.min(real, 1 / 12); last = now;
  RAFS.push(real * 1000); if (RAFS.length > 60) RAFS.shift();""")
sub("  adaptQuality(real);", "  watchSpeed(real);")
sub("function adaptQuality(real) {", r"""// Pick the frame cap and the render tier from how this device actually runs
let HZ_CAP = false, tierT = 0, tierN = 0, tierFps = 0, tierDone = false, tierPrev = 0;
const RAFS = [];
function watchSpeed(real) {
  if (!HZ_CAP && RAFS.length >= 40) {
    const q = RAFS.slice().sort((u, v) => u - v)[Math.floor(RAFS.length * 0.25)];
    if (q < 9.5) HZ_CAP = true;            // display faster than ~105 Hz
  }
  if (tierDone || !READY || performance.now() - readyAt < 1500) return;
  tierT += real; tierN++;
  if (tierT < 2.5) return;
  const f = tierN / tierT;
  tierT = 0; tierN = 0;
  if (tierPrev && f < tierPrev * 1.15) { tierDone = true; return; }   // going lighter didn't help: stop here
  if (f < 47 && TIER < TIERS.length - 1) { tierPrev = f; setTier(TIER + 1); }
  else tierDone = true;
}
function setTier(t) {
  TIER = t; MAX_PIX = TIERS[t];
  for (const ch of chunks.values()) releaseChunk(ch);
  POOL.o.length = 0; POOL.a.length = 0; TILES.length = 0;
  JOB = null; JOBCH = null; DIRTY.clear();
  RES_LOCKED = false; RES = 0; OV = null;
  applyScale();
  READY = false; warm0 = 0;
}
function adaptQuality(real) {""")
# ---- temporary frame-rate readout (to find out what's slow on this device)
sub("  if (DEBUG) {", """  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.75; ctx.fillStyle = '#fff';
  ctx.font = Math.round(11 * PX) + 'px monospace';
  ctx.fillText(fps + ' fps' + (TIER ? ' L' + TIER : '') + (HZ_CAP ? ' c' : ''), 6 * PX, 15 * PX);
  ctx.globalAlpha = 1;
  if (DEBUG) {""")
open(p, 'w').write(s)
print('ok')
