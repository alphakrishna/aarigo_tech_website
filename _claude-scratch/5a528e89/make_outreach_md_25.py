import csv, json, re, html, datetime, sys, pathlib, glob
OUT = pathlib.Path(r"E:\Aaurigo\website\New_website\lead_generation_auto\outreach")
sys.path.insert(0, str(OUT))
import httpx
import zoho_drafts as z

# latest body per email (later files win)
order = ['batch-2026-11-23-fu.csv', 'batch-2026-11-23-ae.csv', 'batch-2026-11-23-au.csv', 'batch-2026-11-23b-au.csv',
         'batch-2026-11-25-ae.csv', 'batch-2026-11-25-au.csv', 'batch-2026-11-25-extra.csv', 'batch-2026-11-25-boss.csv', 'batch-2026-11-25-acm.csv', 'batch-2026-11-25-spine.csv', 'batch-2026-11-25-adv.csv', 'batch-2026-11-25-appreciation-v2.csv', 'batch-2026-11-25-mm-bro.csv', 'batch-2026-11-25-morgan.csv', 'batch-2026-11-25-slide.csv', 'batch-2026-11-25-from2to3.csv', 'batch-2026-11-25-natlynn.csv', 'batch-2026-11-25-guidepost.csv', 'batch-2026-11-25-academy.csv', 'batch-2026-11-25-hampton.csv', 'batch-2026-11-25-dyno-v2.csv', 'batch-2026-11-25-serp.csv', 'batch-2026-11-25-emfl.csv', 'batch-2026-11-26-willcraft.csv', 'batch-2026-11-26-readable.csv', 'batch-2026-11-26-stirling.csv', 'batch-2026-11-26-newstyle.csv', 'batch-2026-11-26-spencer.csv']
rows = {}
for f in order:
    for r in csv.DictReader(open(OUT / f, encoding='utf-8')):
        rows[r['email'].lower()] = r
web = {}
for fn in glob.glob(str(OUT / 'batch-2026-11-2*-candidates.csv')):
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        web.setdefault(r['email'].lower(), r['website'])
# today's proof (re-validation of old drafts, fresh check, follow up check)
proof = {}
for f in ['strict-2026-11-25v-au.json', 'strict-2026-11-25v-ae.json', 'strict-2026-11-25-au.json', 'strict-2026-11-25-ae.json',
          'strict-2026-11-25-fu-1.json']:
    p = OUT / f
    if p.exists():
        for x in json.load(open(p, encoding='utf-8')):
            proof[x['id']] = x

with httpx.Client(headers={"Authorization": "Zoho-oauthtoken " + z.token()}, timeout=30) as c:
    acc = z.account_id(c)
    base = f"{z.MAIL}/accounts/{acc}"
    f = c.get(f"{base}/folders").json()['data']
    g = lambda t: [x for x in f if x['folderType'] == t][0]['folderId']
    dr = c.get(f"{base}/messages/view", params={'folderId': g('Drafts'), 'limit': 200}).json().get('data', [])
    se = c.get(f"{base}/messages/view", params={'folderId': g('Sent'), 'limit': 200}).json().get('data', [])
    lab = {l['labelId']: l['displayName'] for l in c.get(f"{base}/labels").json()['data']}
addr = lambda m: re.sub(r'.*<|>.*', '', html.unescape(m.get('toAddress', ''))).strip('" ').lower()
today = datetime.date.today()
sent_today = {addr(m) for m in se if datetime.datetime.fromtimestamp(int(m.get('sentDateInGMT') or m['receivedTime']) / 1000).date() == today}
items = [(addr(m), 'Draft') for m in dr] + [(e, 'Sent') for e in sent_today]

manual = {
    'sales@prostarmanage.com': 'CHECK BY HAND: add any product to the cart. If it now works, delete this draft.',
    'info@sydneyhomeextensionco.com.au': 'CHECK BY HAND: the site did not open for our checker this morning. Open it once; if it is down, delete this appreciation draft.'}
special = {
    'info@iqaccountants.com.au': '"Learn More" under Tax Accountant opens not found. Laptop first screen: photo cropped, top half empty wall. Three fonts, dated logo and colours. Says award winning but no badges or reviews up top.',
    'admin@completepowerandair.com.au': 'Footer: "Commercial Solar Maintenace" opens not found. Pitch: no home battery content, no savings or rebate tool, Canberra and Queanbeyan mixed in the headings.',
    'contact@budgetdental.com.au': 'Footer: "Extractions (Simple)" opens not found. The Services drop down is cut off at the screen edge. On a phone the header splits into three bars.',
    'socialenterprises@secondchances.org.au': 'Homepage, under "Transforming Lives and Communities": Second Chances Family Support, Emergency Relief Services and Domestic Violence open not found. The menu versions work.',
    'hello@robofit.com.au': 'Homepage, "Funding options available": NDIS, DVA and EPC & Medicare open not found; the other six options are not clickable at all.',
    'info@hmcomputers.com.au': 'Map listing link /support opens not found; footer copyright years old. Pitch: white label partner (we build websites and apps under their name, they keep a share). IT provider since 1996, Melbourne north.',
    'info@qanc.com.au': 'Open the menu: "Self Referral" opens not found (/patient-application). No online booking. The ADHD and exercise page is plain lists. Founded 2013 by Dr Ashar Khan.',
    'info@southpaws.com.au': 'Site does not open at all (server times out; address active). Same hosting network as Motion Health Rehab, so possibly a host outage. Krishna confirmed, 26 Nov.',
    'hello@adelaidedentalspa.com.au': 'Hidden: /testimonials listed in their sitemap, opens not found. Homepage has no reviews or patient stories, and no section for older patients (only children and cosmetic).',
    'admin@villagephysios.com': 'Hidden: homepage still links to /physiotherapy/applied-movement-classes (not found). No patient reviews anywhere on the homepage.',
    'ashgrove@hairytails.com.au': 'Hidden: homepage still links to /promotions (not found). First screen is a services list; trust and warmth only further down. More for the follow up: years in business, products used.',
    'walks@grampianspeaks.com.au': 'On a phone: the first screen "Book Now" button reloads the homepage; the line "Hiking Victoria’s newest iconic walk" runs off the screen; homepage about 10 MB and 150+ files; no main heading; old ?p=2339 link is dead.',
    'admin@shiquehairbeauty.com': 'Secure (no issue there). Photoshoot package page and Media Day link do not work; Fitness Competitions opens a separate booking site; Workshops tab hard to find; little on weddings and workshops; site from 2022. Krishna checked, 26 Nov.',
    'admin@motionhealthrehab.com.au': 'Site does not open at all on any device (server times out; address still active). Krishna confirmed, 26 Nov. They run ads.',
    'hrh@londonskin.com.au': 'Open the site on a phone: a red security warning shows instead of the website (Krishna saw it, 26 Nov).',
    'info@spencersigns.com.au': 'Just below the first screen, four service boxes: Learn More under CORPORATE (/office-corporate) and STORE FRONT (/real-estate) open not found; Billboards and Construction work. No portfolio page (work spread over 10 Signage tabs), little story on the homepage, footer says 2022, no way to design or preview a sign.',
    'info@stirlingfloors.com.au': 'Homepage first screen: the "WHO WE ARE?" button at the bottom of the "Transform your space" photo opens not found (?page_id=566).',
    'team@willcraft.com.au': 'Close the side form panel, scroll to the footer: "Privacy Policy" opens not found (/privacy). Krishna confirmed; LCP 0.37 s (fast).',
    'info@emfl.com.au': 'Homepage, "Who We Are" section: the words "Our team" (light gold, start of a sentence) link to /our-people/, which opens not found.',
    'sales@serpentinespringwater.com.au': 'The delivery email address is linked as a web page: tapping it opens not found instead of the mail app. Products page: uneven layout, no prices, every product ends in Enquire Now.',
    'service@dynotunebelconnen.com.au': 'Footer at the very bottom: "Suspension & Steering" opens not found (/Suspension-Steering/). The top menu link to the same page works.',
    'info@hamptoncottage.com.au': 'Enrolment works (Krishna checked). The site still shows 2021; pitch for a new, warmer website.',
    'chloe@academytravel.com.au': 'On a laptop: "BOOKING" in the top menu opens not found (/booking). The Booking a Tour page works but uses a downloadable PDF booking form returned by email.',
    'enquiries@guidepost-travel.com': 'Bottom of the homepage: "Contact Us" opens not found (/contact-us/); the top menu one works. Facebook and LinkedIn icons open not found (missing https://). Footer says Copyright 2020-2025.',
    'hello@natlynn.com.au': 'arcmindtherapy.com.au forwards to natlynn.com.au. Scroll near the bottom to the paragraph listing hypnotherapy services: the words "weight loss" are a link that opens not found. Typos at the top: conrol, beleifs, REVEIWS.',
    'ginny@from2to3.com.au': 'Footer "Sitemap" opens not found. On a phone the footer breaks: a second logo and menu button mid footer, quick links as a plain list, rating badge over Privacy Policy and Sitemap.',
    'info@slidemaster.com.au': 'Homepage, Our Solutions: "Go to portfolio" under Video Design opens not found (/solutions/explainer-video-design). The other portfolio links work.',
    'roslyn@stardecorgroup.com.au': 'Homepage: an old Google+ share button (closed 2019) and a 2016 date; the Pinterest icon opens not found; you found the site nowhere on Google.',
    'info@advanced-dermatology.com.au': 'Open advanced-dermatology.com.au/sitemap_index.xml, then post-sitemap.xml: lip-enhancement-fillers, hyperhidrosis and princess-filler are listed but open not found.',
    'jeff@spinefrequency.com.au': 'Paste spinefrequency.com.au/contact in the browser: not found. Four hidden Book Now buttons in the code point there (the visible Book Now goes to /bookings and works).',
    'andrew@acmconstructions.com.au': 'Open their sitemap (acmconstructions.com.au/sitemap_index.xml, then page-sitemap.xml): the house raising page is listed but opens not found. Homepage about 3.3 s to load (Krishna measured).',
    'enquiries@bosscoolrooms.com.au': 'Open the homepage on a phone: an eight field form comes first, long sales letter headings, a small broken image under the green button.',
    'hello@cheekii.com.au': 'Footer: "TERMS & CONDITIONS" opens not found (re-checked today).',
    'contactus@commercial.net.au': 'Homepage property tiles: "47-49 Planthurst Road, Carlton" and "6/53 Rhodes Street, Hillsdale" both open not found (re-checked today).',
    'hello@mksgroup.com.au': '"Learn more" under Business Mentoring opens not found (re-checked today). The other 7 work.',
    'info@talkhealththerapy.com.au': '"allied health practitioners" opens not found (re-checked today). The accessibility issue was seen by you on 23 Nov.',
    'team@hairandsoul.com.au': 'Open the homepage: "There has been a critical error on this website".',
    'info@arabelbow.com': 'The email address on the page is linked as a web page; tapping it opens not found.',
    'beans@roasterscoffee.ae': 'The text "www.roasterscoffee.ae" on the page is a link missing https://, so it opens not found.',
    'info@solaris-spa.com': 'Type https://www.solaris-spa.com: it sends you back to http and the browser shows "Not secure".',
    'admin@morgansudlow.com.au': 'Secure now. Homepage is plain text and a stock photo; Recently Sold is only in the menu; no testimonials anywhere.',
    'roslyn@stardecorgroup.com.au': 'The Pinterest link on the homepage opens a not found page on their own site.',
    'info@alltablesports.com.au': 'On a laptop: the "Man Cave Deal" offer opens not found.',
    'info@serpentinespringwater.com.au': 'The delivery email address on the page is linked as a web page; tapping it opens not found.'}


def kind(r):
    b = r.get('body', '')
    if r.get('kind') == 'appreciation':
        return 'Appreciation'
    if b.split('\n\n')[1].startswith('Just following up'):
        return 'Follow up'
    if 'behind the scenes' in b:
        return 'Hidden page'
    if 'map listing' in b or 'Facebook page' in b:
        return 'Listing link'
    return 'Question'


def says(r, k):
    p = [x for x in r.get('body', '').split('\n\n') if x.strip()]
    s = p[1] if k == 'Appreciation' else p[2]
    return s.replace('\n', ' ').replace('|', '/')


def how(e, k, x):
    if e in manual:
        return manual[e]
    if e in special:
        return special[e]
    if k == 'Appreciation':
        return 'Nothing to check: a compliment on something real on their homepage.'
    if not x:
        return ''
    rs = x['reason']
    u = re.search(r'-> \d+/\d+,? (https?://\S+?)(?: \||$)', rs)
    if rs.startswith('visible link'):
        t = re.search(r'"([^"]+)"', rs).group(1)
        dev = 'laptop only' if '(laptop)' in rs.split('|')[0] else ('phone only' if '(phone)' in rs.split('|')[0] else 'phone and laptop')
        return f'Homepage: tap "{t[:50]}" ({dev}). It opens a not found page' + (f': {u.group(1)}' if u else '') + '.'
    if rs.startswith('homepage shows'):
        return 'Just open the homepage: it shows an error page instead of the site.'
    if rs.startswith('site down'):
        return 'The address does not open at all.'
    if rs.startswith('not secure'):
        return 'Open the site: the browser shows "Not secure"; the https address does not work.'
    if 'listing' in rs or 'Facebook page or ad' in rs:
        m = re.search(r'\((https?://[^)]+)\)', rs)
        return f'Open {m.group(1) if m else "the listing link"} (their map listing or Facebook link): it says not found. The homepage works.'
    if rs.startswith('not visible'):
        m = re.search(r': (\S+) \(([^)]+)\)', rs)
        return f'Not visible to visitors. Paste {m.group(1)} in the browser: it opens not found, yet it is {m.group(2)}.'
    if x['verdict'] == 'fine':
        return 'Re-check today found nothing wrong: open it yourself before sending.'
    return rs[:140]


out = {'AU': [], 'AE': []}
cnt = {}
for e, st in items:
    r = rows.get(e)
    if not r:
        continue
    cc = r['country']
    k = kind(r)
    cnt[(cc, k)] = cnt.get((cc, k), 0) + 1
    x = proof.get(r['id'])
    dom = re.sub(r'^https?://(www\.)?', '', r.get('website') or web.get(e, '')).split('/')[0].lower()
    flag = ' ⚠️ check' if e in manual and st == 'Draft' else ''
    out[cc].append((['Follow up', 'Question', 'Listing link', 'Hidden page', 'Appreciation'].index(k), r['business'],
                    f"| {k} | {r['business']} | {e} | [{dom}](https://{dom}) | {says(r, k)} | {how(e, k, x).replace('|', '/')} | {st}{flag} |"))
lines = {}
n = 0
for cc in ('AU', 'AE'):
    lines[cc] = []
    for _, _, l in sorted(out[cc]):
        n += 1
        lines[cc].append(f"| {n} " + l)
tot = lambda cc, ks: sum(v for (c, k), v in cnt.items() if c == cc and k in ks)
Q = ('Question', 'Hidden page', 'Listing link', 'Follow up')
head = "| # | Type | Business | Email | Website | What the email says | How to find the issue | Status |\n|---|---|---|---|---|---|---|---|"
now = datetime.datetime.now().strftime('%H:%M')
md = f"""# Outreach, 26 November 2026

Internal working list. Lead data: keep it local, never commit or share. Made by Claude on 2026-11-26; statuses checked against Zoho at {now} IST.
Every draft below was **re-checked live this morning** (8 parallel workers). The method, email types and rules are the same as in `outreach-2026-11-23.md`.

## Today in numbers

| | Follow ups | Questions, hidden pages, listing links | Appreciation | Total |
|---|---|---|---|---|
| Australia | {tot('AU', ('Follow up',))} | {tot('AU', ('Question', 'Hidden page', 'Listing link'))} | {tot('AU', ('Appreciation',))} | **{len(lines['AU'])}** |
| UAE | {tot('AE', ('Follow up',))} | {tot('AE', ('Question', 'Hidden page', 'Listing link'))} | {tot('AE', ('Appreciation',))} | **{len(lines['AE'])}** |
| **All** | **{tot('AU', ('Follow up',)) + tot('AE', ('Follow up',))}** | **{tot('AU', ('Question', 'Hidden page', 'Listing link')) + tot('AE', ('Question', 'Hidden page', 'Listing link'))}** | **{tot('AU', ('Appreciation',)) + tot('AE', ('Appreciation',))}** | **{n}** |

Mix: about {round(100 * (tot('AU', Q) + tot('AE', Q)) / max(n, 1))}% questions and follow ups, {round(100 * (tot('AU', ('Appreciation',)) + tot('AE', ('Appreciation',))) / max(n, 1))}% appreciation. Australia's and the UAE's lists of leads with real problems are now nearly used up, which is why appreciation is a little over 25% today.

## How to use this list
1. In Zoho Mail, open **Drafts** and click the **AU** or **UAE** label.
2. Before sending a question, open the site and follow **How to find the issue** (about 30 seconds, phone first).
3. If you can see it, send. If not, delete the draft and tell Claude the number.
4. Rows marked ⚠️ **check** need a look by hand first.
5. After a batch, tell Claude **"sent"**: it records it, sets follow ups and labels the sent mail.

### Sending order and times (IST)
1. **Australia now, until about 11:30 IST** (17:00 Sydney; Perth until about 14:30). Follow ups first, then questions and hidden pages, appreciation last.
2. **UAE from 10:30 IST** (09:00 Dubai), best until 13:00.

## What changed since 23 Nov
- **7 drafts deleted because the owners fixed their sites:** DKM Accounting, P1 Studio, AJG Will Fix It, Karkafi Hair, Elephant Properties, Paul Sadler Swimland, Formost Solar.
- **Grampians Peaks** reworded as a hidden page note (the link is no longer visible, the dead page is still in the code).
- **5 follow ups** for the 23 Nov question emails, each problem re-proven this morning, with an offer to help (Cheekii, CPG South West, MKS Group, Talk Health Therapy, ProtectorAL ⚠️).
- **The House of Sole bounced** on 23 Nov (their mail server refused it): marked bounced, no follow up.
- **Xage** (followed up 23 Nov) now opens on the second try: they may be fixing it.
- **New today:** 11 proven issues and 6 local appreciation emails. Removed before drafting: a hotel chain, big brands, a franchise, foreign businesses, sites that moved to a new domain, a placeholder email address and a likely block.

## Australia
{head}
{chr(10).join(lines['AU'])}

## UAE
{head}
{chr(10).join(lines['AE'])}

## Replies so far
- **Two Sense Therapy** (23 Nov, business manager): thanks, the team will review. Reply suggested in the chat; marked replied, no follow up.
"""
p = pathlib.Path(r"E:\Aaurigo\website\New_website\doc\outreach\outreach-2026-11-26.md")
p.write_text(md, encoding='utf-8')
print(p, n, cnt)
