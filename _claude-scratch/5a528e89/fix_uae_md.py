# 2026-11-26: run after cards_25.py. Cleans the UAE table for the new UAE order and adds what to check in the praise.
import re, pathlib, csv, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent / "uae"))
p = pathlib.Path(r"E:\Aaurigo\website\New_website\doc\outreach\outreach-2026-11-26.md")
t = p.read_text(encoding="utf-8")
t = t.replace("**One small thing I noticed behind the scenes: ", "**").replace("**One small thing I noticed: ", "**")
for a, b in (('"Their Partner in Success"', '"Your Partner in Success"'),
             ('"Finding Their Perfect 1 Bhk', '"Finding Your Perfect 1 Bhk'),
             ("hold their smile back", "hold your smile back"),
             ("their homepage, next to their Iced Latte,", "their homepage, next to their Iced Latte")):
    t = t.replace(a, b)
# correct the outcome on rows that are not a missing page
fixes = {
    "Elevation Fitness": "**🔴 Urgent, site down: open the homepage** → error 522, connection to their server timed out",
    "Viking Real Estate": "**🔴 Open the homepage** → \"Account Suspended\" page instead of their listings",
    "Solaris Massage & Relaxation Center": "**Type https://www.solaris-spa.com** → it sends you back to http and the browser shows \"Not secure\"",
}
lines = t.split("\n")
for i, l in enumerate(lines):
    for biz, cell in fixes.items():
        if l.startswith("| ") and f"**{biz}**" in l:
            parts = l.split(" | ")
            parts[-1] = cell + " |"
            lines[i] = " | ".join(parts)
t = "\n".join(lines)
# praise and help lines from the rewritten UAE emails
S = pathlib.Path(__file__).parent / "uae" / "uae-new.csv"
if S.exists():
    for r in csv.DictReader(open(S, encoding="utf-8")):
        paras = r["body"].split("\n\n")
        praise = re.sub(r"^I came across.*?(?:website\.|on it\.) ", "", paras[1]) if len(paras) > 1 else ""
        helpp = next((x for x in paras if x.startswith("Something that could help")), "")
        helpp = helpp.replace("Something that could help: ", "").split(". We build")[0].split(". We can")[0]
        extra = (f"<br><sub>**Praise to check:** {praise}</sub>" if praise and "Urgent" not in r["subject"] else "")
        extra += (f"<br><sub>**Help offered:** {helpp}</sub>" if helpp else "")
        lines = t.split("\n")
        for i, l in enumerate(lines):
            if l.startswith("| ") and f"**{r['business']}**" in l and "Praise to check" not in l and extra:
                lines[i] = l[:-2] + extra + " |"
        t = "\n".join(lines)
p.write_text(t, encoding="utf-8")
print("fixed")

# 2026-11-26: capitalise the first word of each issue cell
import re as _re
_t=p.read_text(encoding="utf-8"); p.write_text(_re.sub(r"(\| \*\*)([a-z])", lambda m: m.group(1)+m.group(2).upper(), _t), encoding="utf-8")
