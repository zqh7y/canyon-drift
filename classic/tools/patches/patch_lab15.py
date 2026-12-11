#!/usr/bin/env python3
# AI LAB, take 15: only AI. The hand-tuned driver is now just the AI's first version (v1); every brain that passes
# the driving test becomes the next version (v2, v3, ...). In the lab the gold car is YOUR AI (the version in your
# car); after the first upgrade v1 still races, unseen, as the yardstick for the learning curve and the test.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
# versions, saved
rep("""const LAB = { on: false, speed: 4, n: 14, gen: 0, stage: 0, exam: null,""", """const LAB = { on: false, speed: 4, n: 14, gen: 0, stage: 0, ver: 1, drvG: null, exam: null,""")
rep("""    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
  }
} catch (e) {}""", """    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
    LAB.ver = Math.max(sv.ver | 0, LAB.champ ? 2 : 1);
  }
} catch (e) {}""")
rep("""JSON.stringify({ v: 3, gen: LAB.gen, pop:""", """JSON.stringify({ v: 3, gen: LAB.gen, ver: LAB.ver, pop:""")
# who is your AI in this race; v1 races unseen once it has been replaced
rep("""  LAB.pro = newGhost(PRO.slice(), 'pro', LAB.trk); LAB.pop.push(LAB.pro);""",
    """  LAB.pro = newGhost(PRO.slice(), 'pro', LAB.trk); LAB.pop.push(LAB.pro);
  LAB.pro.hidden = !!LAB.champ;                         // v1: the yardstick, only seen while it is still your AI
  LAB.drvG = LAB.pop.find(g => g.kind === 'rival') || (LAB.champ ? null : LAB.pro);""")
rep("""  for (const g of LAB.pop) if (!g.out && !g.done && (!best || g.maxS > best.maxS)) best = g;""",
    """  for (const g of LAB.pop) if (!g.out && !g.done && !g.hidden && (!best || g.maxS > best.maxS)) best = g;""")
rep("""      if (g === LAB.pro && g.done) LAB.deadline""", """      if (g === (LAB.drvG || LAB.pro) && g.done) LAB.deadline""")
# splits against your AI
rep("""  const L = LAB.lead || LAB.pop[0], pro = LAB.pro;
  if (L !== L0) LAB.leadCp = L.cp;
  if (L.cp > LAB.leadCp) { LAB.leadCp = L.cp; LAB.gates[L.cp - 1] = 1; }
  // at each checkpoint, the one in front against the PRO
  const both = Math.min(L.cp, pro.cp);
  if (L !== pro && both > LAB.splitN) {
    LAB.splitN = both;
    const d = L.splits[both - 1] - pro.splits[both - 1];
    LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs PRO'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3;
  }""", """  const L = LAB.lead || LAB.pop[0], dg = LAB.drvG;
  if (L !== L0) LAB.leadCp = L.cp;
  if (L.cp > LAB.leadCp) { LAB.leadCp = L.cp; LAB.gates[L.cp - 1] = 1; }
  // at each checkpoint, the one in front against your AI
  const both = dg ? Math.min(L.cp, dg.cp) : 0;
  if (dg && L !== dg && both > LAB.splitN) {
    LAB.splitN = both;
    const d = L.splits[both - 1] - dg.splits[both - 1];
    LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs YOUR AI'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3;
  }""")
# the result of each road: did a new brain beat your AI?
rep("""  else if (mBest > 0) { m = 'AI BEAT THE PRO ON THIS ROAD'; col = '#5dff9a'; sub = '+' + (mBest * 100).toFixed(1) + '%  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed'; }
  else { m = 'PRO WINS THIS ROAD'; col = '#ffb36a'; sub = 'AI ' + (mBest * 100).toFixed(1) + '%  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed'; }""",
    """  else {
    const nb = learners.find(g => g.kind !== 'rival'), mN = nb ? marg(drv, dc, nb) : -1, tail = '  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed';
    if (nb && nb.done && mN > 0) { m = 'NEW BRAIN BEAT YOUR AI HERE'; col = '#5dff9a'; sub = '+' + (mN * 100).toFixed(1) + '%' + tail; }
    else { m = 'YOUR AI WON THIS ROAD'; col = '#ffb36a'; sub = 'best new brain ' + (mN * 100).toFixed(1) + '%' + tail; }
  }""")
rep("""    sub = 'beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on 5 roads in a row · now ' + LABW.exam + ' roads it has never seen';""",
    """    sub = 'beat your AI on 5 roads in a row · now ' + LABW.exam + ' roads it has never seen';""")
# the driving test
rep("""  const S = (G, f) => G.reduce((a, g) => a + f(g), 0), who = LAB.champ ? 'your AI' : 'the PRO', bad = E.c.find(g => !g.done);""",
    """  const S = (G, f) => G.reduce((a, g) => a + f(g), 0), who = 'your AI', bad = E.c.find(g => !g.done);""")
rep("""  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'""",
    """  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls too much'""")
rep("""  for (const g of LAB.pop) if (g.kind === 'rival') g.kind = '';
  for (const g of LAB.pop) if (!g.kind && sameX(g.x, LAB.champ)) g.kind = 'rival';
  labSave();
  labMsg(wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN!', '#ffd36a', 'passed the driving test, ' + (gain * 100).toFixed(1) + '% better · it drives your car now', 3.4, 3);""",
    """  for (const g of LAB.pop) if (g.kind === 'rival') g.kind = '';
  for (const g of LAB.pop) if (!g.kind && sameX(g.x, LAB.champ)) g.kind = 'rival';
  LAB.ver++; LAB.drvG = LAB.pop.find(g => g.kind === 'rival') || null; LAB.pro.hidden = true;
  labSave();
  labMsg('AI UPGRADED TO v' + LAB.ver + '!', '#ffd36a', 'passed the driving test, ' + (gain * 100).toFixed(1) + '% better · it drives your car now', 3.4, 3);""")
# reset: back to v1
rep("""  LAB.gen = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;""",
    """  LAB.gen = 0; LAB.ver = 1; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;""")
rep("""    labMsg('GENERATION 1', '#7fe3ff', 'everything forgotten · it knows nothing yet', 2.4, 3);""",
    """    labMsg('GENERATION 1', '#7fe3ff', 'everything forgotten · your AI is v1 again', 2.4, 3);""")
# drawing: your AI in gold with its version, v1 unseen once replaced
rep("""    ctx.strokeStyle = g.kind === 'pro' ? 'rgba(255,200,90,1)' : g.kind ? 'rgba(110,255,170,1)' : 'rgba(80,200,255,1)';""",
    """    if (g.hidden) continue;
    ctx.strokeStyle = g === LAB.drvG ? 'rgba(255,200,90,1)' : 'rgba(80,200,255,1)';""")
rep("""    if (g === L && !g.out && !g.done) continue;
    let a = g.kind ? 0.62 : 0.45, spr = g.kind === 'pro' ? H.gold : g.kind ? H.green : H.cyan;""",
    """    if ((g === L && !g.out && !g.done) || g.hidden) continue;
    let a = g === LAB.drvG ? 0.62 : 0.45, spr = g === LAB.drvG ? H.gold : H.cyan;""")
rep("""  for (const g of LAB.pop) if (g.out && g.endT < 0.8) {""", """  for (const g of LAB.pop) if (g.out && g.endT < 0.8 && !g.hidden) {""")
rep("""  // name tags on the PRO (above) and on your AI (below)""", """  // a name tag on your AI""")
rep("""  for (const g of LAB.pop) {
    if (!g.kind || g.out || g.done) continue;
    ctx.fillStyle = g.kind === 'pro' ? '#ffd36a' : '#8dffb8'; ctx.globalAlpha = 0.9;
    ctx.fillText(g.kind === 'pro' ? 'PRO' : 'YOUR AI', LCX + (g.car.x - LCAMX) * k0, LCY + (g.car.y - LCAMY) * k0 + (g.kind === 'pro' ? -38 : 40) * k0);
  }""", """  const dg = LAB.drvG;
  if (dg && !dg.out && !dg.done) {
    ctx.fillStyle = '#ffd36a'; ctx.globalAlpha = 0.9;
    ctx.fillText('YOUR AI v' + LAB.ver, LCX + (dg.car.x - LCAMX) * k0, LCY + (dg.car.y - LCAMY) * k0 - 38 * k0);
  }""")
# the board
rep("""  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done).length;""",
    """  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done && !g.hidden).length;""")
rep("""    text('FORM  ' + dots + '  beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 92 * u, 9, '#ffd36a', 0.9);""",
    """    text('FORM  ' + dots + '  beat your AI on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 92 * u, 9, '#ffd36a', 0.9);""")
rep("""  // the learning curve: each generation's best against the PRO (above the line: faster than the PRO)""",
    """  // the learning curve: each generation against v1, where the AI started (above the line: better than v1)""")
rep("""  text('LEARNING  ·  vs PRO', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');""",
    """  text('LEARNING  ·  vs v1', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');""")
rep("""    text('PRO', gx + gw - 6 * u, Y(0), 7, '#ffd36a', 0.9, 'right');""", """    text('v1', gx + gw - 6 * u, Y(0), 7, '#ffd36a', 0.9, 'right');""")
rep("""  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB' + (LAB.gen ? '  ·  GEN ' + LAB.gen : '');""",
    """  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB  ·  v' + LAB.ver + (LAB.gen ? '  ·  GEN ' + LAB.gen : '');""")
# the notes in the code
rep("""// next 3,000 of road, checkpoint to checkpoint, against the PRO (the hand-tuned driver, racing along in gold).""",
    """// next 3,000 of road, checkpoint to checkpoint, against YOUR AI (the version in your car, racing along in gold).""")
rep("""// better, about as clean as the PRO usually is, as sideways) and it takes over your car. It is kept in this
// browser, so it carries on learning next time. Its speed instincts stay inside a safe envelope, and in your
// game it hands back to the PRO's manners near traffic and in the parking lots.""",
    """// better, about as clean as v1 usually is, as sideways) and becomes the next version of your AI. v1 is the
// hand-tuned driver it started from; it keeps racing, unseen, as the yardstick. Everything is kept in this
// browser, so it carries on learning next time. Its speed instincts stay inside a safe envelope, and in your
// game it hands back to v1's manners near traffic and in the parking lots.""")
open(P, 'w').write(s); print('ok', len(s))
