import asyncio, sys, json
from playwright.async_api import async_playwright
ARGS = {
 'soft': ["--use-gl=swiftshader", "--enable-unsafe-swiftshader"],
 'gpu': ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--enable-accelerated-2d-canvas", "--enable-zero-copy", "--disable-software-rasterizer=false"],
}
async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS[mode], headless=True)
        pg = await b.new_page()
        await pg.goto("chrome://gpu")
        await pg.wait_for_timeout(1500)
        txt = await pg.evaluate("document.body.innerText")
        if 'Graphics Feature Status' not in txt:
            txt = await pg.evaluate("(() => { const a = document.querySelector('info-view'); return a && a.shadowRoot ? a.shadowRoot.textContent : document.body.innerText; })()")
        i = txt.find('Graphics Feature Status')
        print(mode, txt[i:i + 700] if i >= 0 else txt[:700])
        await b.close()
asyncio.run(main())
