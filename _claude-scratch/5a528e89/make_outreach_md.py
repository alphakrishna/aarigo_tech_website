import csv, json, re, html, datetime, sys, pathlib
OUT = pathlib.Path(r"E:\Aaurigo\website\New_website\lead_generation_auto\outreach")
sys.path.insert(0, str(OUT))
import httpx
import zoho_drafts as z

res = {}
for f in ['strict-2026-11-23-au.json', 'strict-2026-11-23-ae.json', 'strict-2026-11-23b-au.json']:
    for x in json.load(open(OUT / f, encoding='utf-8')):
        res[x['id']] = x
fu = {r['email'].lower(): r for r in csv.DictReader(open(OUT / 'batch-2026-11-23-fu.csv', encoding='utf-8'))}
fuc = {r['id']: r for r in csv.DictReader(open(OUT / 'batch-2026-11-23-fu-candidates.csv', encoding='utf-8'))}
bodies = {}
for f in ['batch-2026-11-23-au.csv', 'batch-2026-11-23-ae.csv', 'batch-2026-11-23b-au.csv', 'batch-2026-11-23-fu.csv']:
    for r in csv.DictReader(open(OUT / f, encoding='utf-8')):
        bodies[r['email'].lower()] = r
rows = [r for r in csv.reader(open(OUT / 'human-check-2026-11-23.csv', encoding='utf-8-sig'))][1:]

with httpx.Client(headers={"Authorization": "Zoho-oauthtoken " + z.token()}, timeout=30) as c:
    acc = z.account_id(c)
    f = c.get(f"{z.MAIL}/accounts/{acc}/folders").json()['data']
    sid = [x for x in f if x['folderType'] == 'Sent'][0]['folderId']
    se = c.get(f"{z.MAIL}/accounts/{acc}/messages/view", params={'folderId': sid, 'limit': 150}).json().get('data', [])
today = datetime.date(2026, 11, 23)
sent = ' '.join(html.unescape(m.get('toAddress', '')).lower() for m in se
                if datetime.datetime.fromtimestamp(int(m.get('sentDateInGMT') or m['receivedTime']) / 1000).date() == today)

manual = {
    'sales@prostarmanage.com': 'CHECK BY HAND: "Cart" may be only a cart icon in the header, not a word. If you cannot see a Cart link, delete this draft.',
    'info@hotgetaways.com.au': 'CHECK BY HAND: my re-check could not see "About Hot Getaways" as readable text. If you cannot find it, delete this draft.'}
special = {
    'admin@twosensetherapy.com': 'Homepage, scroll to "Our Services". Tap any of the five service titles. Each opens "doesn\'t exist". They replied (see below).',
    'contactus@commercial.net.au': 'Homepage property tiles: "47-49 Planthurst Road, Carlton" and "6/53 Rhodes Street, Hillsdale" both open not found. The sent email names only the first.',
    'hello@cheekii.com.au': 'Footer: "TERMS & CONDITIONS" opens not found. The email also compliments their red theme.',
    'info@arabelbow.com': 'The email address info@arabelbow.com on the page is linked as a web page, so tapping it opens not found instead of starting an email.',
    'beans@roasterscoffee.ae': 'The text "www.roasterscoffee.ae" on the page is a link missing its https:// part, so it opens a not found page.',
    'info@solaris-spa.com': 'Type https://www.solaris-spa.com: it sends you back to http and the browser shows "Not secure".',
    'admin@morgansudlow.com.au': 'Type https://www.morgansudlow.com.au: it sends you back to http and the browser shows "Not secure".',
    'info@elephant-properties.com': 'Open the site: the browser shows "Not secure"; the https address does not open.',
    'roslyn@stardecorgroup.com.au': 'The Pinterest link on the homepage opens a not found page on their own site instead of Pinterest.',
    'info@alltablesports.com.au': 'On a laptop: the "Man Cave Deal, 50% off selected" offer opens not found.',
    'team@hairandsoul.com.au': 'Open the homepage: it shows "There has been a critical error on this website".',
    'hello@casaaire.me': 'Open casaairewellness.com: it shows "This account has expired".',
    'info@alwahaclinic.com': 'Open alwahaclinic.com: the homepage shows "404 Page Not Found".'}


def how(e, k, x):
    if e in special:
        return special[e]
    if e in manual:
        return manual[e]
    if k == 'Appreciation':
        return 'Nothing to check: a compliment on something real on their homepage.'
    if k == 'Follow up':
        w = fuc.get(fu.get(e, {}).get('id', ''), {}).get('website', '')
        return f'Open {w}: the homepage shows "domain isn\'t connected to a site".'
    if not x:
        return ''
    rs = x['reason']
    u = re.search(r'-> \d+/\d+,? (https?://\S+?)(?: \||$)', rs)
    if rs.startswith('visible link'):
        t = re.search(r'"([^"]+)"', rs).group(1)
        dev = 'laptop only' if '(laptop)' in rs.split('|')[0] else 'phone and laptop'
        return f'Homepage: tap "{t}" ({dev}). It opens a not found page' + (f': {u.group(1)}' if u else '') + '.'
    if rs.startswith('homepage shows'):
        return 'Just open the homepage: it shows an error page instead of the site.'
    if rs.startswith('site down'):
        return 'The address does not open at all (the name no longer exists).'
    if 'listing' in rs or 'Facebook page or ad' in rs:
        m = re.search(r'\((https?://[^)]+)\)', rs)
        return f'Not on the site itself: open {m.group(1) if m else "the listing link"} (the link on their map listing or Facebook page). It says not found. The homepage works.'
    if rs.startswith('not visible'):
        m = re.search(r': (\S+) \(([^)]+)\)', rs)
        return f'Not visible to visitors. Paste {m.group(1)} in the browser: it opens not found, yet it is {m.group(2)}, so search engines and AI tools still find it.'
    return rs[:150]


def says(e, k):
    paras = [p for p in bodies.get(e, {}).get('body', '').split('\n\n') if p.strip()]
    if not paras:
        return ''
    return (paras[1] if k == 'Appreciation' else paras[2]).replace('\n', ' ').replace('|', '/')


out, seen = {'AU': [], 'AE': []}, set()
stat = {'AU': [0, 0], 'AE': [0, 0]}
for r in rows:
    n, cc, k, b, e, web = r[0], r[1], r[2], r[3], r[4].lower(), r[5]
    if r[8] == 'DELETED' or e in seen or e == 'joanne@tedbull.com':
        continue
    seen.add(e)
    is_sent = e in sent
    stat[cc][0 if is_sent else 1] += 1
    st = 'Sent' if is_sent else 'Draft'
    if e in manual and not is_sent:
        st += ' ⚠️ check'
    dom = re.sub(r'^https?://(www\.)?', '', web).split('/')[0].lower()
    x = res.get(bodies.get(e, {}).get('id', ''))
    out[cc].append(f"| {n} | {k} | {b} | {e} | [{dom}](https://{dom}) | {says(e, k)} | {how(e, k, x).replace('|', '/')} | {st} |")

head = "| # | Type | Business | Email | Website | What the email says | How to find the issue | Status |\n|---|---|---|---|---|---|---|---|"
now = datetime.datetime.now().strftime('%H:%M')
md = f"""# Outreach, 23 November 2026

Internal working list. Lead data: keep it local, never commit or share. Made by Claude on 2026-11-23; statuses checked against Zoho at {now} IST.
Source files: `lead_generation_auto/outreach/human-check-2026-11-23.csv`, `batch-2026-11-23*.csv`; screenshots of every problem in `lead_generation_auto/outreach/shots-strict/`.

## Today in numbers

| | Total | Sent | Drafts in Zoho |
|---|---|---|---|
| Australia | {sum(stat['AU'])} | {stat['AU'][0]} | {stat['AU'][1]} |
| UAE | {sum(stat['AE'])} | {stat['AE'][0]} | {stat['AE'][1]} |
| **All** | **{sum(stat['AU']) + sum(stat['AE'])}** | **{stat['AU'][0] + stat['AE'][0]}** | **{stat['AU'][1] + stat['AE'][1]}** |

Mix: questions, hidden pages, listing links and follow ups about 75%, appreciation about 25%.
Ted Bull (#80) was removed after your check: its "Shop" link is invisible text in the footer, and it is a funeral director.

## How to use this list

1. In Zoho Mail, open **Drafts** and click the **AU** or **UAE** label in the left sidebar.
2. Before sending a question email, open the website and follow **How to find the issue** (about 30 seconds). Phone first, since most visitors are on phones.
3. If you can see the issue, send it. If you cannot, delete the draft in Zoho and tell Claude the number.
4. Rows marked ⚠️ **check** need a look by hand before sending.
5. After a batch is sent, tell Claude **"sent"**: it records the sends, sets follow up dates (question emails only, one day in between) and labels the sent mail.

### Sending times (IST)
- **Australia:** Sydney, Melbourne and Brisbane until about 11:30 IST (17:00 there); Adelaide until about 12:00; Perth until about 14:30.
- **UAE:** 10:30 to 18:30 IST (09:00 to 17:00 in Dubai). Best 10:30 to 13:00.
- Send questions, hidden pages and follow ups first, appreciation emails last.

### The email types
| Type | What it means | How to check |
|---|---|---|
| **Question** | A real problem a visitor sees: a button or link opens "not found", the homepage shows an error, or the site is not secure. Confirmed twice, on phone and laptop. | Do what the row says. |
| **Hidden page** | A dead page visitors never see, but search engines and AI tools still find (listed in the sitemap, or a hidden link in the code). Worded as a "behind the scenes" note, never "when I tapped". | Paste the address from the row into the browser: it opens "not found". |
| **Listing link** | The website link on their map listing or Facebook page is dead; the homepage itself works. | Open the address from the row. |
| **Follow up** | Second note to a business emailed on 10 to 12 Nov whose site is still down. Offers help. | Open the homepage: still the error page. |
| **Appreciation** | A genuine compliment and an offer of a few ideas. No problem claimed. | Nothing to check. |

### What is checked before any email
- Only what a normal visitor sees: links with readable text on the homepage, at phone or laptop size.
- Every problem confirmed twice; https and www are tried before ever saying "not secure".
- A firewall or robot block is never called an error (Inner City Plumbing taught us this).
- Slow loading is never a reason on its own (we measure from India).
- No chains, big brands, hotels, or businesses outside Australia and the UAE.
- No dashes, never "free", no prices or timelines, short paragraphs. Claude never sends; you send every email.

## Australia
{head}
{chr(10).join(out['AU'])}

## UAE
{head}
{chr(10).join(out['AE'])}

## Replies today
- **#2 Two Sense Therapy** (Sarah Jackson, Business Manager): "Thank you for bringing this to our team's attention; we really appreciate it. Our team will review internally and make updates as required."
  - Suggested reply (in the chat): send it from her email with **Reply**, so it stays in the thread. It lists the five working page addresses, then softly offers a short list of ideas.
  - Marked **replied** in the lead database, so no follow up.
- **CPG South West:** sent with one property named. If they reply, add 6/53 Rhodes Street, Hillsdale.
- **Cheekii:** if they reply, Claude drafts the design follow up (keep their red, a few concrete ideas, your own 4 years of building websites).

## Changes made today, so the same mistakes don't return
- Checker: firewall and block pages count as "unsure", never a server error.
- Checker: a link counts only if a visitor can read it (its own text, or a visible image).
- Follow ups: only when today's check proves the same problem again; no nudges on old first emails.
- Foreign businesses that only advertise in the UAE are dropped.
- A leading "The" is dropped from names ("the The House of Sole" went out once).
- Zoho: one access token is reused for an hour (Zoho had refused new ones).
"""
p = pathlib.Path(r"E:\Aaurigo\website\New_website\doc\outreach\outreach-2026-11-23.md")
p.write_text(md, encoding='utf-8')
print(p, stat)
