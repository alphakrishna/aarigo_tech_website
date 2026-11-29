import sys
from playwright.sync_api import sync_playwright
urls=sys.argv[1:]
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
with sync_playwright() as p:
    for headless in (True,):
        b=p.chromium.launch(headless=headless, channel="chrome") if not headless else p.chromium.launch()
        for u in urls:
            pg=b.new_page(user_agent=UA if not headless else None)
            try:
                r=pg.goto(u,wait_until="domcontentloaded",timeout=40000)
                t=pg.inner_text("body")[:120].replace("\n"," ")
                print("headless" if headless else "real-chrome", u, r.status if r else None, "|", t)
            except Exception as e: print("headless" if headless else "real-chrome", u, "ERR", str(e)[:80])
            pg.close()
        b.close()
