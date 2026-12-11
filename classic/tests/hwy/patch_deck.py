# the bridge on the map: sea and shore under the chunks, the deck drawn on them
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)

deck = open('/tmp/phys/hwy/deck.js').read()
rep("""function* bakeNightJob(ch) {""", deck + """function* bakeNightJob(ch) {""")

rep("""  const comp = acquire(S, true), g = comp.getContext('2d'), world = () => worldXf(g, ch);
  const runs = roadRuns(X0 - 320, Y0 - 320, X0 + E + 320, Y0 + E + 320);
  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  world();
  const sakM = SAK_TEX ? sakuraMask(X0, Y0, E) : 0;          // how much of this piece is sakura
  if (sakM !== 1) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }
  if (sakM) { yield; drawSakuraGround(g, ch, X0, Y0, E, S, sakM); }""",
"""  // the bay: is any of this piece sea (then it's see-through there: the sea is drawn under it, deeper down)
  const sea = seaField(X0, Y0, E), seaAll = !!sea && sea.all === 1;
  const comp = acquire(S, !sea), g = comp.getContext('2d'), world = () => worldXf(g, ch);
  const allRuns = roadRuns(X0 - 320, Y0 - 320, X0 + E + 320, Y0 + E + 320);
  const runs = sea ? splitRuns(allRuns)[0] : allRuns, hruns = sea ? splitRuns(roadRuns(X0 - 440, Y0 - 440, X0 + E + 440, Y0 + E + 440))[1] : [];
  const allPads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500), hpads = allPads.filter(pd => hwyAt(pd.s) >= 0.5), pads = allPads.filter(pd => !hpads.includes(pd));
  const onLand = (x, y, m) => !sea || seaAt(sea, x, y) < -m;
  world();
  const sakM = SAK_TEX && !seaAll ? sakuraMask(X0, Y0, E) : 0;          // how much of this piece is sakura
  if (sakM !== 1 && !seaAll) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }
  if (sakM) { yield; drawSakuraGround(g, ch, X0, Y0, E, S, sakM); }
  if (sea && !seaAll) {                                      // the land cut back to the shore, the rocks along it put in under
    yield;
    const [lc, sc] = seaMasks(sea);
    world(); g.imageSmoothingEnabled = true;
    g.globalCompositeOperation = 'destination-in'; g.drawImage(lc, X0, Y0, E, E);
    g.globalCompositeOperation = 'destination-over'; g.drawImage(sc, X0, Y0, E, E);
    g.globalCompositeOperation = 'source-over';
  }""")
rep("""  const blds = buildingsIn(runs, X0, Y0, E);""", """  const blds = buildingsIn(runs, X0, Y0, E).filter(b => onLand(b.x, b.y, b.R + 40));""")
rep("""      if (blds.length && inBuilding(blds, x, y, rock ? 0 : 6)) continue;   // a house stands there""",
    """      if (blds.length && inBuilding(blds, x, y, rock ? 0 : 6)) continue;   // a house stands there
      if (!onLand(x, y, rock ? 4 : size * 0.3)) continue;                    // (the sea)""")
rep("""  const [padLamps, vends] = padLights(pads), lamps = roadLamps.concat(padLamps, sakM ? bonboriIn(runs) : [], toriiLights(gates));""",
    """  const [padLamps, vends] = padLights(allPads), lamps = roadLamps.concat(padLamps, sakM ? bonboriIn(runs) : [], toriiLights(gates), deckL);""")
rep("""  for (const L of lamps) {                      // lamp posts and the arm reaching over the road (a lantern: its little roof)
    if (L.bon) {""",
    """  for (const L of lamps) {                      // lamp posts and the arm reaching over the road (a lantern: its little roof)
    if (L.deck) continue;                       // (the bridge's: drawn with it)
    if (L.bon) {""")
# the deck goes down after the land's rails and chevron boards, before the trees
rep("""    g.lineWidth = 6; g.strokeStyle = '#f2efe6'; g.stroke();
    g.setLineDash([9, 9]); g.strokeStyle = '#d6392e'; g.stroke(); g.setLineDash([]);
  }
  yield;""",
"""    g.lineWidth = 6; g.strokeStyle = '#f2efe6'; g.stroke();
    g.setLineDash([9, 9]); g.strokeStyle = '#d6392e'; g.stroke(); g.setLineDash([]);
  }
  const deckL = hruns.length ? deckLamps(hruns) : [];
  if (hruns.length) { yield; drawDeck(g, ch, hruns, hpads, deckL, X0, Y0, E); }
  yield;""")
rep("""  yield;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.drawImage(lm, 0, 0); g.globalCompositeOperation = 'source-over';
  releaseCanvas(lm);""",
"""  yield;
  const keep = sea ? acquire(S, false) : null;        // (the see-through stays see-through: its shape, kept to put back after)
  if (keep) { const kg = keep.getContext('2d'); kg.setTransform(1, 0, 0, 1, 0, 0); kg.drawImage(comp, 0, 0); }
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.drawImage(lm, 0, 0); g.globalCompositeOperation = 'source-over';
  if (keep) { g.globalCompositeOperation = 'destination-in'; g.drawImage(keep, 0, 0); g.globalCompositeOperation = 'source-over'; releaseCanvas(keep); }
  releaseCanvas(lm);""")
rep("""  g.lineCap = 'butt';
  if (blds.length) drawBuildingLights(g, blds);""",
    """  g.lineCap = 'butt';
  if (hruns.length) drawDeckGlow(g, hruns);
  if (blds.length) drawBuildingLights(g, blds);""")
rep("""  ch.maxI = runs.length ? runs[runs.length - 1][1] : -1;
  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true; ch.lamps = lamps;""",
    """  ch.maxI = allRuns.length ? allRuns[allRuns.length - 1][1] : -1;
  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true; ch.lamps = lamps; ch.sea = !!sea;""")
# no speed cameras out on the bridge, no speed traps in its lots, no police head-on in a one-way carriageway
rep("""    if (bk < 0.003 && p.s > START_BACK + 3500 && !(p.dirt > 0.5) && !padHalfWidth(p.s)""",
    """    if (bk < 0.003 && p.s > START_BACK + 3500 && !(p.dirt > 0.5) && !((p.hwy || 0) > 0.05) && !padHalfWidth(p.s)""")
rep("""    if (nh(Math.round(pd.s), 701) > COP.trapP || pd.s > road.pts[road.fin - 1].s - 60) continue;""",
    """    if (nh(Math.round(pd.s), 701) > COP.trapP || pd.s > road.pts[road.fin - 1].s - 60 || hwyAt(pd.s) > 0.05) continue;""")
rep("""        const r = roadAt(s), lat = -Math.max(TRAF.lane, r.hw * 0.55);
        if (padAt(r.x, r.y, 80)""",
    """        const r = roadAt(s), lat = -Math.max(TRAF.lane, r.hw * 0.55);
        if (r.hwy > 0.05 || padAt(r.x, r.y, 80)""")
open(p, 'w').write(s)
print('deck ok')
