# 2026-11-26 (Krishna: the list should not copy the email; say exactly where the issue is, under which section,
# what the business does, which industry, and other essential info). Rebuilds the left-to-send part of
# doc/outreach/outreach-2026-11-26.md as one briefing card per email. Run after make_outreach_md_25.py.
import csv, glob, html, json, pathlib, re, sqlite3, sys, datetime
OUT = pathlib.Path(r"E:\Aaurigo\website\New_website\lead_generation_auto\outreach")
sys.path.insert(0, str(OUT))
import httpx
import zoho_drafts as z
sys.path.insert(0, str(pathlib.Path(__file__).parent))

body = {}
for f in sorted(glob.glob(str(OUT / 'batch-*.csv')), key=lambda p: pathlib.Path(p).stat().st_mtime):
    if f.endswith('-candidates.csv') or '-checked-' in f:
        continue
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if r.get('email') and r.get('body'):
            body[r['email'].lower()] = r
web = {}
for f in glob.glob(str(OUT / 'batch-2026-11-2*-candidates.csv')):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        web.setdefault(r['email'].lower(), r)
proof = {}
for f in sorted(glob.glob(str(OUT / 'strict-2026-11-2*.json'))):
    if re.search(r'-\d+\.json$', f) or '-test' in f:
        continue
    for x in json.load(open(f, encoding='utf-8')):
        proof[x['id']] = x   # later files win (today's re-check)
db = sqlite3.connect(OUT.parent / 'google_gemini' / 'leads.db')
info = {str(r[0]): r for r in db.execute("select id, name, city, state, country, category, niche, source from business")}

with httpx.Client(headers={"Authorization": "Zoho-oauthtoken " + z.token()}, timeout=30) as c:
    acc = z.account_id(c)
    base = f"{z.MAIL}/accounts/{acc}"
    d = [x for x in c.get(f"{base}/folders").json()['data'] if x['folderType'] == 'Drafts'][0]['folderId']
    dr = c.get(f"{base}/messages/view", params={'folderId': d, 'limit': 200}).json().get('data', [])
drafts = [re.sub(r'.*<|>.*', '', html.unescape(m.get('toAddress', ''))).strip('" ').lower() for m in dr]

# the exact-place notes already written for the list (special and manual dicts in make_outreach_md_25.py)
src = open(pathlib.Path(__file__).parent / 'make_outreach_md_25.py', encoding='utf-8').read()
notes = {}
for seg in (src[src.index('manual = {'):src.index('\ndef ', src.index('special = {'))],):
    for k, v in re.findall(r"'([^']+@[^']+)':\s*'((?:[^'\\]|\\.)*)'", seg):
        notes.setdefault(k.lower(), v.replace("\\'", "'"))
loc = {r['email']: r for r in json.load(open(OUT / 'locate-2026-11-26.json', encoding='utf-8'))} if (OUT / 'locate-2026-11-26.json').exists() else {}

STOP = re.compile(r'skip to|cookie|cart|menu|search|login|sign in|©|copyright', re.I)


def what_they_do(hero):
    t = re.sub(r'\s+', ' ', hero or '')
    sents = re.split(r'(?<=[.!?])\s+', t)
    good = [s for s in sents if 40 <= len(s) <= 220 and not STOP.search(s) and re.search(r'\b(we|our|is a|specialis|provid|offer|help)', s, re.I)]
    s = good[0] if good else ''
    return s[:200]


def kind(r):
    b = r['body']
    p = [x for x in b.split('\n\n') if x.strip()]
    if r.get('kind') == 'appreciation':
        return 'Appreciation'
    if len(p) > 1 and p[1].startswith('Just following up'):
        return 'Follow up'
    if 'behind the scenes' in b:
        return 'Hidden page'
    if 'map listing' in b or 'Facebook page' in b:
        return 'Listing link'
    return 'Question'


def angle(r, k):
    b = r['body'].lower()
    pitch = any(w in b for w in ('that is exactly what we', 'this is exactly the work we', 'that is the kind of work we', 'that is what we do', 'this is exactly what we'))
    case = re.search(r'case-study-([a-z-]+)', b)
    if k == 'Appreciation':
        praise = [x for x in r['body'].split('\n\n') if 'really enjoyed' in x or 'it is beautiful' in x or 'fantastic' in x]
        line = r['body'].split('\n\n')[1] if len(r['body'].split('\n\n')) > 1 else ''
        m = re.search(r'enjoyed it\. (.*)', line)
        return 'Warm praise' + (f': "{m.group(1)[:120]}..."' if m else '') + ' Then an offer of a few ideas.'
    a = 'Question, then a soft offer to help.'
    if pitch:
        a = 'Question plus pitch for a rebuild' + (f', case study {case.group(1).replace("-", " ").title()}' if case else '') + '.'
    if 'not secure' in b:
        a = 'Security warning question. ' + a
    return a


def issue(e, r, k):
    paras = [x for x in r['body'].split('\n\n') if x.strip()]
    lead = next((x for x in paras if ' opens a page saying' in x and not x.startswith('When I tapped')), '')
    x0 = proof.get(r['id'], {})
    dead = re.search(r'-> \d+/\d+, (\S+)', x0.get('reason', ''))
    if e in notes and not notes[e].startswith('CHECK'):
        return notes[e]
    if lead and k == 'Question':
        where = lead.split(' opens a page saying')[0]
        where = re.sub(r'\byour\b', 'their', where); where = re.sub(r'\bYour\b', 'Their', where)
        return where[0].upper() + where[1:] + ' opens not found' + (f' ({dead.group(1).rstrip("|").strip()})' if dead else '') + '.' + (' ' + notes[e] if e in notes else '')
    if e in notes:
        return notes[e]
    x = proof.get(r['id'], {})
    rs = x.get('reason', '')
    if k == 'Appreciation':
        return 'None claimed; nothing to check.'
    m = re.match(r'not visible to customers.*?: (\S+) \(([^)]+)\)', rs)
    if m:
        return f'Not visible on the page: {m.group(1)} opens not found, but it is {m.group(2)}. Paste the address in a browser to see it.'
    m = re.match(r'the website link on their ([^(]+) \((\S+)\)', rs)
    if m:
        return f'Not on the site: the link on their {m.group(1).strip()} ({m.group(2)}) opens not found. Their homepage works.'
    if rs.startswith('not secure'):
        return 'Open the site: the browser shows "Not secure"; the https address does not work.'
    if rs.startswith('homepage shows') or rs.startswith('site down'):
        return 'Open the homepage: it shows an error page instead of the site.'
    m = re.match(r'visible link opens a page not found: "([^"]+)" \(([^)]+)\) -> \d+/\d+, (\S+)', rs)
    if m:
        return f'Homepage: tap "{m.group(1)[:50]}" ({m.group(2)}). It opens not found ({m.group(3)}).'
    return rs[:160]


cards = {'AU': [], 'AE': []}
for e in drafts:
    r = body.get(e)
    if not r:
        continue
    i = info.get(r['id'])
    cc = r.get('country') or (i[4] if i else '')
    k = kind(r)
    w = web.get(e, {})
    site = re.sub(r'^https?://(www\.)?', '', w.get('website') or r.get('website', '')).split('/')[0].lower()
    ind = (i[5] or i[6] or '').replace('_', ' ').strip().capitalize() if i else ''
    place = ', '.join(x for x in ((i[2] if i else ''), (i[3] if i else '')) if x and x != (i[2] if i else None)) if i else ''
    place = ', '.join(dict.fromkeys(x for x in ((i[2] if i else ''), (i[3] if i else '')) if x)) if i else ''
    found = ('Meta ad' if i and 'Meta' in (i[7] or '') else 'maps listing') if i else ''
    does = what_they_do(proof.get(r['id'], {}).get('hero', ''))
    order = ['Follow up', 'Question', 'Listing link', 'Hidden page', 'Appreciation'].index(k)
    flag = ' ⚠️ check by hand first' if e in notes and notes[e].startswith('CHECK') else ''
    # 2026-11-26 (Krishna: still confusing): grouped by type, three short columns per row
    cell = lambda s: str(s).replace('|', '/').replace('\n', ' ')
    def short_issue(s):
        s = re.sub(r'\s*\((?:https?://|/)[^)]*\)', '', s)          # drop long web addresses
        s = re.sub(r'\bopens not found\b', 'is broken', s)
        s = s.replace('In their ', '').replace('On their homepage, ', '').replace('Homepage: tap ', '')
        return (s[0].upper() + s[1:]) if s else s
    # 2026-11-26 (Krishna: less time validating; business section, exact issue section, website matters more than email)
    x0 = proof.get(r['id'], {})
    rs = x0.get('reason', '')
    dead = (re.search(r'-> \d+/\d+, (\S+)', rs) or re.search(r': (https?://\S+) \(', rs) or re.search(r'\((https?://[^)]+)\)', rs))
    dead = dead.group(1).rstrip('|').strip() if dead else ''
    home = f"https://{site}"
    check = f"**Site:** {home}"   # 2026-11-26 (Krishna: put the URL, not a link)
    if dead and k != 'Appreciation':
        check += f"<br>**Broken:** {dead}"
    def arrow(s):
        s = re.sub(r'\s*\((?:https?://|/)[^)]*\)', '', s).rstrip('.')
        s = s.replace(' opens not found', '').replace(' is broken', '')
        s = re.sub(r'^(In|On) (their|the) ', '', s)
        s = re.sub(r', the ', ' → ', s, count=1)
        s = re.sub(r', "', ' → "', s, count=1)
        return (s[0].upper() + s[1:]) if s else s
    if k == 'Appreciation':
        ps = [x for x in r['body'].split('\n\n') if x.strip()]
        praise = ''
        for i_, x in enumerate(ps):
            if 'enjoyed it' in x or 'it is beautiful' in x or 'it is fantastic' in x:
                after = x.split('enjoyed it.')[-1].strip() if 'enjoyed it.' in x else ''
                praise = after or (ps[i_ + 1] if i_ + 1 < len(ps) else '')
                break
        issue_cell = f"**Nothing to check.** We praise: {cell(praise[:200])}"
    elif k == 'Hidden page':
        how = re.search(r'\((hidden link[^)]*|listed in [^)]+)\)', rs)
        how = how.group(1) if how else 'listed for search engines'
        how = 'linked in their homepage code' if how.startswith('hidden link') else how.replace('listed in', 'listed in their')
        issue_cell = f"**Not on screen:** open the **Broken** address → page not found<br><sub>It is {cell(how)}, so search engines and AI tools still find it.</sub>"
    elif k == 'Follow up':
        issue_cell = f"**Follow up:** {arrow(issue(e, r, k))} → still not found"
    else:
        main = arrow(issue(e, r, k))
        issue_cell = f"**{cell(main)}** → page not found" if 'CHECK' not in main else f"⚠️ {cell(main)}"
        if 'pitch' in angle(r, k).lower():
            issue_cell += "<br><sub>Email also pitches a rebuild</sub>"
    group = {'Follow up': 'Follow ups', 'Question': 'Broken links and errors', 'Listing link': 'Broken links and errors',
             'Hidden page': 'Hidden pages (search engines only)', 'Appreciation': 'Appreciation'}[k]
    biz = f"**{cell(r['business'])}**{flag}<br>{cell(ind) or ''}{(' · ' + cell(place)) if place else ''}"
    if does:
        biz += f"<br><sub>{cell(does[:110])}</sub>"
    cards[cc if cc in cards else 'AU'].append((order, r['business'], group, f"| {biz} | {check} | {issue_cell} |"))
n = 0
parts = []
GROUPS = ['Follow ups', 'Broken links and errors', 'Hidden pages (search engines only)', 'Appreciation']
for cc, title in (('AU', 'Australia'), ('AE', 'UAE')):
    parts.append(f"## {title}, left to send ({len(cards[cc])})\n")
    for g in GROUPS:
        items = sorted(x for x in cards[cc] if x[2] == g)
        if not items:
            continue
        col = 'What we praise' if g == 'Appreciation' else 'Issue, exactly where'
        parts.append(f"### {g} ({len(items)})\n\n| # | Business | Addresses to check | {col} |\n|---|---|---|---|")
        for _, _, _, row in items:
            n += 1
            parts.append(f"| {n} " + row)
        parts.append('')
p = pathlib.Path(r"E:\Aaurigo\website\New_website\doc\outreach\outreach-2026-11-26.md")
t = p.read_text(encoding='utf-8')
head = t[:t.index('## Australia')] if '## Australia' in t else t
tail = t[t.index('## Replies so far'):] if '## Replies so far' in t else ''
p.write_text(head + '\n'.join(parts) + '\n' + tail, encoding='utf-8')
print(n, 'cards')
