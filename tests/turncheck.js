// every spin-round on a few roads: which way it turns, and how far its corners get from the middle (vs the rails)
const fs = require('fs');
const seeds = process.argv[3].split(',').map(Number), secs = +process.argv[4];
for (const seed of seeds) {
  const src0 = fs.readFileSync('/tmp/phys/audit2.js', 'utf8');
  // run the harness in-process: simplest is to spawn; use child_process
}
