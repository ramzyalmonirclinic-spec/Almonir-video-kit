# Usage: python3 shot.py path/to/posts.html  -> post1.png post2.png post3.png next to it
import asyncio, sys, os
from playwright.async_api import async_playwright
html = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "posts.html")
import shutil
_sk = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_d = os.path.dirname(html)
if not os.path.isdir(os.path.join(_d, 'fonts')): shutil.copytree(os.path.join(_sk, 'brand/fonts'), os.path.join(_d, 'fonts'))
if not os.path.exists(os.path.join(_d, 'logo.png')): shutil.copy(os.path.join(_sk, 'brand/logo.png'), _d)
if not os.path.exists(os.path.join(_d, 'doc.png')): sys.exit('put the doctor cut-out photo as doc.png next to posts.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1400}, device_scale_factor=1)
        await pg.goto('file://' + html); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
        out = os.path.dirname(html)
        for i in (1, 2, 3):
            await pg.locator(f'#p{i}').screenshot(path=os.path.join(out, f'post{i}.png'))
        await b.close()
asyncio.run(main())
