const fs = require('fs');
const base = fs.readFileSync('/tmp/phys/cp_test.js', 'utf8');
const cut = base.indexOf("const secs = +secsS");
let s = base.slice(0, cut) + `
const secs = +secsS, dt = 1 / 60, SC = globalThis.SC_, X = globalThis.CPX;
SC.total = 0;   // nothing affordable: it never stops, we only watch the police at each lot
const seen = new Map(); let n = 0, chased = 0, cop = 0, chaseT = 0;
for (let k = 0; k < secs / dt; k++) {
  H.ensureRoad(car.y - 2400); SC.total = 0; update(dt);
  if (H.COP.chase) chaseT += dt;
  const sP = road.pts[car.hint].s;
  for (const pd of road.pads) { const d = pd.s - sP; if (d < 150 && d > 100 && !seen.has(pd)) { seen.set(pd, 1); n++; if (H.COP.chase) chased++; if (H.COP.cars.some(c => c.pad === pd)) cop++; } }
}
console.log(JSON.stringify({ seed: +seedS, lots: n, chasedAtLot: chased, copInLot: cop, chaseShare: +(chaseT / H.T).toFixed(2) }));
`;
fs.writeFileSync('/tmp/phys/chase_at_lots_run.js', s);
