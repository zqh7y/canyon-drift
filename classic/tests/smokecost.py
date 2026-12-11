# smoke drawing cost while drifting hard (lots of smoke), old vs new, plus how many puffs are alive
import asyncio
from playwright.async_api import async_playwright
async def run(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=1.25)).new_page()
    await pg.goto(f"http://localhost:8765/{page}?seed=21")
    await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
    await pg.wait_for_timeout(3000)
    cdp = await pg.context.new_cdp_session(pg)
    out = []
    for thr in [1, 4]:
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
        sm = 0; tot = 0; n = 0; puffs = 0
        for rep in range(8):
            r = await pg.evaluate("""(() => { const pr = window.__drift.profile(90); let t = 0; for (const k in pr) if (typeof pr[k] === 'number' && k !== 'renderTotal') t += pr[k]; return [pr.smoke, t, window.__drift.smoke.length]; })()""")
            sm += r[0]; tot += r[1]; puffs += r[2]; n += 1
        out.append(f"cpu x{thr}: smoke {sm / n:.3f} ms of {tot / n:.2f} ms/frame ({100 * sm / tot:.0f}%), puffs alive ~{puffs / n:.0f}")
    print(f"{page:14s} " + " | ".join(out))
    await b.close()
async def main():
    async with async_playwright() as p:
        for page in ['prof_old.html', 'prof_direct.html', 'prof_new.html', 'prof_k4.html']: await run(p, page)
asyncio.run(main())
