# 2026-11-27: read only. For "No website" leads, open the domain of their business email the way a visitor would.
import sqlite3, glob, csv, json, re, socket, sys
from concurrent.futures import ThreadPoolExecutor
import httpx
OUT = sys.argv[1]
c = sqlite3.connect('file:leads.db?mode=ro', uri=True)
earlier = set()
for f in glob.glob('../outreach/batch-*.csv'):
    if f.endswith('-candidates.csv'): continue
    for r in csv.DictReader(open(f, encoding='utf-8')): earlier.add(r.get('id', ''))
rows = c.execute("""select b.id,b.name,b.country,o.sub_category,coalesce(b.website,''),group_concat(x.value,' '),coalesce(b.facebook_page,'')
 from outreach o join business b on b.id=o.business_id
 join contact x on x.business_id=b.id and x.kind='email' and coalesce(x.suppressed,0)=0 and coalesce(x.free_mail,0)=0
 where o.lead_type='possible client' and o.status='new' and o.category like 'D%' group by b.id""").fetchall()
rows = [r for r in rows if str(r[0]) not in earlier]
PARK = re.compile(r"domain (?:is )?for sale|buy this domain|parked|coming soon|under construction|account (?:has been )?suspended|"
                  r"isn.t connected to a site|default web site page|welcome to nginx|it works!|index of /|hosting account|"
                  r"this site can.t be reached|future home of|launching soon|website coming", re.I)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
def one(r):
    i, name, cc, sub, web, emails, fb = r
    doms = sorted({e.split('@')[-1].lower() for e in emails.split() if '@' in e})
    res = {"id": i, "name": name, "country": cc, "sub": sub, "listed": web, "emails": emails, "facebook": fb, "domains": []}
    for d in doms:
        info = {"domain": d}
        try: socket.getaddrinfo(d, 443); info["dns"] = True
        except Exception: info["dns"] = False
        for u in (f"https://{d}", f"https://www.{d}", f"http://{d}"):
            try:
                h = httpx.get(u, headers=UA, follow_redirects=True, timeout=20)
                t = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", h.text))
                t = re.sub(r"\s+", " ", t).strip()
                title = (re.search(r"(?is)<title[^>]*>(.*?)</title>", h.text) or [None, ""])[1].strip()[:90]
                info.update(url=u, final=str(h.url), status=h.status_code, title=title, words=len(t.split()),
                            park=bool(PARK.search(t[:3000])), text=t[:200])
                break
            except Exception as e:
                info.update(url=u, error=type(e).__name__)
        res["domains"].append(info)
    return res
with ThreadPoolExecutor(12) as ex:
    out = list(ex.map(one, rows))
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(out), "checked")
