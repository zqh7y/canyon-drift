import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        files = []
        for k in range(8):
            await pg.wait_for_timeout(5000)
            f = f"/tmp/phys/bld_{SEED}_{k}.png"; await pg.screenshot(path=f); files.append(f)
        await b.close()
    ims = [Image.open(f) for f in files]
    sheet = Image.new('RGB', (412 * 4, 868 * 2))
    for k, im in enumerate(ims): sheet.paste(im, ((k % 4) * 412, (k // 4) * 868))
    sheet = sheet.resize((412 * 2, 868), Image.LANCZOS); sheet.save(f"/tmp/phys/bld_sheet_{SEED}.png")
    print(json.dumps({"errs": errs[:3]}))
asyncio.run(main())
