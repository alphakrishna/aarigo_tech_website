# Reads each UAE homepage once (public pages, read only) for genuine praise and fitting help.
import json,re,sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
D=json.load(open('drafts.json',encoding='utf-8'))
def one(x):
    u=x['site']
    if '/connect-with-us' in u: u=u.split('/connect-with-us')[0]+'/'
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(); pg=b.new_page(viewport={'width':1366,'height':900})
            pg.goto(u,wait_until='domcontentloaded',timeout=45000); pg.wait_for_timeout(3500)
            d=pg.evaluate(r"""()=>{const t=document.body.innerText.replace(/\s+/g,' ');
              return {title:document.title,h:[...document.querySelectorAll('h1,h2,h3')].map(h=>h.innerText.trim()).filter(Boolean).slice(0,25),
              reviews:(t.match(/[^.]{0,60}(?:reviews?|rating|★|years|since 19\d\d|since 20\d\d|clients|customers|patients)[^.]{0,60}/gi)||[]).slice(0,8),
              cta:[...document.querySelectorAll('a,button')].filter(a=>a.getBoundingClientRect().width>0&&/book|order|shop|call|whatsapp|enquir|appointment|contact|quote/i.test(a.innerText)).map(a=>a.innerText.trim().slice(0,30)).slice(0,8),
              text:t.slice(0,1800)}}""")
            b.close(); return {**x,'page':d}
    except Exception as e: return {**x,'page':{'error':str(e)[:150]}}
with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,D))
json.dump(R,open('sites.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(R),'read;',sum('error' in r['page'] for r in R),'errors')
