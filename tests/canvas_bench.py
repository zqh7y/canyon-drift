import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async () => {
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const W = 600, H = 1080, c = mk(W, H); document.body.appendChild(c);
  const g = c.getContext('2d');
  const big = mk(1024, 1024), bg = big.getContext('2d'); for (let i = 0; i < 300; i++) { bg.fillStyle = `hsl(${i * 37 % 360},60%,40%)`; bg.fillRect(Math.random() * 1000, Math.random() * 1000, 40, 40); }
  const pat = g.createPattern(big, 'repeat');
  const tests = {
    base: () => {},
    strokesRound: () => { g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; g.lineWidth = 6; g.strokeStyle = 'rgba(80,80,90,0.3)'; for (let i = 0; i < 300; i++) { g.beginPath(); g.moveTo((i * 37) % W, (i * 53) % H); g.lineTo((i * 37) % W + 8, (i * 53) % H + 9); g.stroke(); } },
    longPolyline: () => { g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = 5; g.strokeStyle = 'rgba(120,120,140,0.25)'; g.beginPath(); for (let i = 0; i < 2000; i++) g.lineTo(W / 2 + Math.sin(i * 0.05) * 200, i * 0.5); g.stroke(); },
    arcs: () => { g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 300; i++) { g.fillStyle = 'rgba(200,200,200,0.1)'; g.beginPath(); g.arc((i * 37) % W, (i * 53) % H, 10 + i % 30, 0, 6.283); g.fill(); } },
    text: () => { g.globalCompositeOperation = 'source-over'; g.fillStyle = '#fff'; g.font = '14px monospace'; for (let i = 0; i < 200; i++) g.fillText('road 1 checkpoint ' + i, (i * 37) % W, (i * 53) % H); },
    bigImages: () => { g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 12; i++) { g.globalAlpha = 0.9; g.drawImage(big, (i % 3) * 200 - 100, ((i / 3) | 0) * 300 - 100, 700, 700); } g.globalAlpha = 1; },
    multiply: () => { g.globalCompositeOperation = 'multiply'; for (let i = 0; i < 6; i++) { g.fillStyle = 'rgba(40,60,120,0.2)'; g.fillRect(0, 0, W, H); } g.globalCompositeOperation = 'source-over'; },
    pattern: () => { g.globalCompositeOperation = 'source-over'; g.fillStyle = pat; for (let i = 0; i < 6; i++) g.fillRect(0, i * 180, W, 180); },
    clipPath: () => { g.save(); g.beginPath(); for (let i = 0; i < 400; i++) g.lineTo(W / 2 + Math.cos(i * 0.1) * (200 + i % 50), H / 2 + Math.sin(i * 0.1) * (300 + i % 70)); g.closePath(); g.clip(); g.drawImage(big, 0, 0, W, H); g.restore(); },
    dirtySource: () => { bg.fillStyle = 'rgba(0,0,0,0.05)'; bg.fillRect(Math.random() * 900, Math.random() * 900, 60, 60); g.drawImage(big, 0, 0, W, H); },
    shadowBlur: () => { g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 12; for (let i = 0; i < 20; i++) g.fillRect((i * 37) % W, (i * 53) % H, 30, 30); g.shadowBlur = 0; g.shadowColor = 'transparent'; }
  };
  const res = {};
  for (const [name, fn] of Object.entries(tests)) {
    const t = [];
    for (let f = 0; f < 6; f++) { g.setTransform(1, 0, 0, 1, 0, 0); const t0 = performance.now(); fn(); g.getImageData(0, 0, 1, 1); t.push(performance.now() - t0); await new Promise(r => setTimeout(r, 10)); }
    t.sort((a, b) => a - b); res[name] = +t[3].toFixed(1);
  }
  return res;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await b.new_page(); await pg.goto("about:blank")
        print(json.dumps(await pg.evaluate(JS)))
        await b.close()
asyncio.run(main())
