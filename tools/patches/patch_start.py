p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# lighter: fewer pixels, finer build steps, drop far-away map pieces sooner
sub("const MAX_PIX = 0.5e6;", "const MAX_PIX = 0.42e6;")
sub("      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1900 || Math.abs(ch.y0 + CS / 2 - cam.y) > 2800) {", "      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1300 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1900) {")
sub("  if (pool.length < 48) pool.push(c);", "  if (pool.length < 32) pool.push(c);")
sub("""    drawSpriteWorld(g, fake, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 40 === 0) yield;
  }
  for (const t of trees) { drawSpriteWorld(g, fake, t.img, t.x, t.y, t.size, t.rot, 1); if (++n % 40 === 0) yield; }""",
"""    drawSpriteWorld(g, fake, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 20 === 0) yield;
  }
  for (const t of trees) { drawSpriteWorld(g, fake, t.img, t.x, t.y, t.size, t.rot, 1); if (++n % 20 === 0) yield; }""")
sub("""    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 40 === 0) yield;""", """    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 20 === 0) yield;""")
sub("""    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 40 === 0) yield;""", """    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 20 === 0) yield;""")
# forest tiles only when a chunk on screen needs one
sub("  for (let q = 0; q < FPER * FPER; q++) TILEQ.push(q);\n", "")
sub("""  const tile = !ch.canyon && TILES[fq(ch.cx, ch.cy)];
  if (tile) { ch.top = tile; ch.topDone = true; return; }""", """  if (!ch.canyon) {
    const q = fq(ch.cx, ch.cy);
    if (!TILES[q]) yield* bakeTileJob(q);
    ch.top = TILES[q]; ch.topDone = true; return;
  }""")
# startup: build what's on screen first while the car waits; never a black screen
sub("  pumpBakes(T < 1.6 ? 30 : clamp(FRAME_MS * 0.22, 1.2, 4), T < 1.6 ? 1e9 : clamp(Math.round(FRAME_MS / 2.8), 2, 6));",
    "  pumpBakes(READY ? clamp(FRAME_MS * 0.22, 1.2, 4) : 10, READY ? clamp(Math.round(FRAME_MS / 2.8), 2, 6) : 1e9);")
sub("let T = 0, last = 0, running = true, started = false;", "let T = 0, last = 0, running = true, started = false, READY = false, readyAt = 0, warm0 = 0, FAILED = false;")
sub("""  if (!running || !started) return;
  const a0 = performance.now();
  update(dt);""", """  if (!started) {                       // assets still loading: dark green, not black
    if (!FAILED) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#1f2d23'; ctx.fillRect(0, 0, SW, SH); }
    return;
  }
  if (!running) return;
  if (!READY) {                         // the map on screen gets built first (the car waits, frames keep coming)
    if (!warm0) warm0 = now;
    updateCamera(0, true); manageChunks();
    if (!VIS.some(needsBake) || now - warm0 > 2500) { READY = true; readyAt = performance.now(); }
    render();
    return;
  }
  const a0 = performance.now();
  update(dt);""")
sub("""  if (T < 1.6) { ctx.fillStyle = 'rgba(8,8,10,' + (1 - smooth(clamp(T / 1.6, 0, 1))).toFixed(3) + ')'; ctx.fillRect(0, 0, SW, SH); }""",
    """  const fade = READY ? 0.5 * (1 - smooth(clamp((performance.now() - readyAt) / 600, 0, 1))) : 0.5;
  if (fade > 0.004) { ctx.fillStyle = 'rgba(8,8,10,' + fade.toFixed(3) + ')'; ctx.fillRect(0, 0, SW, SH); }""")
# any crash shows its message on screen (so it can be reported), instead of a silent black screen
sub("requestAnimationFrame(frame);\nstart().catch(err => {\n  started = false;", """let errBox = null;
function showError(msg) {
  if (errBox) return;
  errBox = document.createElement('div');
  errBox.style.cssText = 'position:fixed;left:8px;right:8px;bottom:8px;padding:8px 10px;background:rgba(0,0,0,0.72);color:#f3eee4;font:12px/1.35 monospace;white-space:pre-wrap;pointer-events:none;z-index:9;border-radius:6px';
  errBox.textContent = 'Error: ' + msg;
  document.body.appendChild(errBox);
}
window.addEventListener('error', e => showError((e.message || 'unknown') + (e.lineno ? ' @' + e.lineno : '')));
window.addEventListener('unhandledrejection', e => showError(String((e.reason && (e.reason.message || e.reason)) || 'promise rejected')));
requestAnimationFrame(frame);
start().catch(err => {
  started = false; FAILED = true; showError(String(err && (err.message || err)));""")
open(p, 'w').write(s)
print('ok')
