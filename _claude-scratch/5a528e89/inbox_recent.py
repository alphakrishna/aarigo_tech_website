import sys, re, html
sys.path.insert(0, r"E:/Aaurigo/website/New_website/lead_generation_auto/outreach")
import zoho_drafts as z, httpx, datetime
tok = z.token()
c = httpx.Client(headers={"Authorization": f"Zoho-oauthtoken {tok}"}, timeout=60)
acc = z.account_id(c)
fs = c.get(f"{z.MAIL}/accounts/{acc}/folders").json()["data"]
inbox = [f for f in fs if f["folderName"].lower()=="inbox"][0]["folderId"]
ms = c.get(f"{z.MAIL}/accounts/{acc}/messages/view", params={"folderId":inbox,"limit":8}).json()["data"]
for m in ms:
    t = datetime.datetime.fromtimestamp(int(m["receivedTime"])/1000)
    print(t.strftime("%Y-%m-%d %H:%M"), "|", m.get("fromAddress"), "|", m.get("subject"))
    if t > datetime.datetime(2026,11,27,17,0) or "Detail Store" in m.get("subject",""):
        body = c.get(f"{z.MAIL}/accounts/{acc}/folders/{inbox}/messages/{m['messageId']}/content").json()["data"]["content"]
        txt = html.unescape(re.sub(r"<[^>]+>"," ",re.sub(r"(?is)<(style|script).*?</\1>","",body)))
        txt = re.sub(r"\s+"," ",txt)
        print("   >>", txt[:900])
