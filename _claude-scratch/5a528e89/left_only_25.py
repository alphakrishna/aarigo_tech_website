# 2026-11-25 (Krishna: remove those who are sent): after make_outreach_md_25.py, keep only unsent rows,
# renumber them, and replace the day summary with a sent / left table.
import re, collections, pathlib
p = pathlib.Path(r"E:\Aaurigo\website\New_website\doc\outreach\outreach-2026-11-26.md")
lines = p.read_text(encoding='utf-8').split('\n')
cc, cnt, out, n = None, collections.Counter(), [], 0
for l in lines:
    if l.startswith('## Australia'):
        cc = 'AU'; out.append('## Australia, left to send'); continue
    if l.startswith('## UAE'):
        cc = 'UAE'; out.append('## UAE, left to send'); continue
    if l.startswith('## '):
        cc = None
    m = re.match(r'\| (\d+) \| ([^|]+) \|.*\| (Sent|Draft)[^|]*\|$', l)
    if m and cc:
        cnt[(cc, m.group(3), m.group(2).strip())] += 1
        if m.group(3) == 'Sent':
            continue
        n += 1
        l = re.sub(r'^\| \d+ ', f'| {n} ', l)
    out.append(l)
txt = '\n'.join(out)
types = ['Follow up', 'Question', 'Listing link', 'Hidden page', 'Appreciation']
rows = []
for c in ('AU', 'UAE'):
    s = sum(v for (a, st, k), v in cnt.items() if a == c and st == 'Sent')
    left = sum(v for (a, st, k), v in cnt.items() if a == c and st == 'Draft')
    detail = ', '.join(f"{k} {cnt[(c, 'Draft', k)]}" for k in types if cnt[(c, 'Draft', k)])
    rows.append(f"| {'Australia' if c == 'AU' else 'UAE'} | {s} | **{left}** | {detail or 'nothing left'} |")
summary = ("## Status\n\nSent emails are removed from the tables below; every send is recorded in `leads.db` and `sent_log.csv`.\n\n"
           "| | Sent today | Left | Left by type |\n|---|---|---|---|\n" + '\n'.join(rows) +
           f"\n| **All** | **{sum(v for (a, st, k), v in cnt.items() if st == 'Sent')}** | **{n}** | |\n")
txt = re.sub(r'## Today in numbers\n.*?(?=\n## How to use this list)', summary, txt, flags=re.S)
p.write_text(txt, encoding='utf-8')
print('left', n, dict(cnt))
