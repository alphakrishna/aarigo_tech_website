# 2026-11-26 (Krishna: UAE order is appreciation, then the issue, then help they can use). Writes uae-new.csv.
import json, csv, re
R = {r['email']: r for r in json.load(open('sites.json', encoding='utf-8'))}
SIGN = "Krishna Singh\nFounder, Aaurigo Tech\nwww.aaurigotech.com"
WHO = "We build fast, custom websites and do local and global SEO"
E = {
'info@finehomeint.com': ("Fine Home Real Estate",
 "Bringing verified developers, listings and an AI search together in one place is an ambitious idea, and it makes finding a home feel easier.",
 "One small thing I noticed behind the scenes: your Area Guide page, finehomeint.com/en/area-guide, now opens a page saying it couldn't be found, but it is still listed for search engines and it is in your top menu.",
 "Area guides are often how buyers first find an agency, because they search \"living in\" a community long before they search for a listing.",
 f"Something that could help: a guide for each community, with its own listings, set up to show in search and AI answers. {WHO}, so portals like yours are easy to find."),
'reemack@eim.ae': ("Silver Keys Real Estate",
 "Serving Dubai with the experience of a family business in Sharjah since 1997 is real trust, and \"we make you feel at home\" says it beautifully.",
 "One small thing I noticed: on your homepage, in the \"Finding Your Perfect 1 Bhk Flat on Rent\" section, the \"The valley\" link opens a page saying it couldn't be found.",
 "Someone looking for a flat in that community hits a dead end at exactly the moment they are interested.",
 f"Something that could help: a page for each community, with its own flats and a short guide, so renters searching for that area find you first. {WHO}."),
'info@thehealersclinic.com': ("The Healers' Clinic",
 "Bringing Ayurveda, homeopathy, physiotherapy and general medicine together under one roof, with a plan made for each person, is a rare and caring approach.",
 "One small thing I noticed: near the top of your homepage, the assessment button under \"When something keeps coming back\" opens a page saying it couldn't be found.",
 "It is the first step you offer new patients, so it is the most valuable button on the page.",
 f"Something that could help: a short online assessment that asks a few gentle questions and suggests the right consultation, then books it. {WHO}, so people looking for holistic care in Dubai find you."),
'info@noadentalclinic.com': ("Noa Dental Clinic",
 "Ethical dental care since 2005, with boutique clinics in JLT and Trade Centre, gives patients real confidence before they even book.",
 "One small thing I noticed: in the footer menu of your homepage, the \"NOA Dental Clinic in Dubai\" link opens a page saying it couldn't be found.",
 "Patients using the footer to find their way around land on a dead end, and that page name is exactly what people search for.",
 f"Something that could help: a page for each clinic, JLT and Trade Centre, with its own map, team and reviews, so you show up when people search \"dentist in JLT\". {WHO}."),
'info@youraddresscoffee.ae': ("Your Address Coffee",
 "More than 100 Google reviews and customers calling it a cozy haven for coffee lovers says everything, and congratulations on the UK opening.",
 "One small thing I noticed: on a phone, the \"Menu\" button in the drinks section of your homepage, next to your Iced Latte, opens a page saying it couldn't be found.",
 "Most people check a cafe's menu on their phone before they visit, so it is a key button to have working.",
 f"Something that could help as you grow into the UK: one fast website with a page and menu for each location, so locals in each city find you. {WHO}."),
'info@arabelbow.com': ("Arab Elbow Course",
 "A third edition under SECEC patronage, with a faculty like Professor Roger van Riet, shows how far the course has come.",
 "One small thing I noticed: near the bottom of your homepage, under \"For Course Registration & Sponsorship Enquiries\", your email address info@arabelbow.com is a link, and tapping it opens a page saying it couldn't be found instead of starting an email.",
 "With registrations open for March 2027, that is the one place a surgeon or sponsor goes to get in touch.",
 "Something that could help: an online registration form with payment, so delegates sign up in a minute and you see every registration in one list. We build fast, custom websites and web apps for events and professional organisations."),
'sales@caketoolstrading.com': ("Cake Tools UAE",
 "Everything a baker needs in one place, from chocolates to edible printing, with an excellent rating from your customers, is a great thing to have built.",
 "One small thing I noticed: on your homepage, right at the top under \"Cake Decorating Tools & Baking Supplies\", the \"SHOP CHRISTMAS\" button opens a page saying it couldn't be found.",
 "It is the first button shoppers see, and Christmas is one of your busiest seasons.",
 f"Something that could help: seasonal collections that are ready ahead of time and switch on by date, for Christmas, Eid and Ramadan. {WHO}, so bakers searching for supplies find your shop."),
'info@mactek.ae': ("Mactek",
 "\"Powering Connections\", from asset tracking to modular solutions, shows a company that thinks about the whole system, not just one product.",
 "One small thing I noticed: in your footer, under \"Explore\", the \"Services\" link opens a page saying it couldn't be found.",
 "Business buyers often check the services list before they make contact.",
 f"Something that could help: a page for each solution, with the problems it solves and real projects, so buyers searching for those solutions find you. {WHO}."),
'begin@aeformations.com': ("AE Formations",
 "\"Where to set up in UAE? Decide easily\" is exactly what a new founder hopes to hear, and your clients' words about an effortless setup back it up.",
 "One small thing I noticed: on your homepage, in the \"Your Partner in Success\" section, the \"About Us\" button opens a page saying it couldn't be found.",
 "People choosing a setup partner often want to know who is behind the firm before they reach out.",
 f"Something that could help: a short tool that asks a founder a few questions and suggests the right licence and emirate, then books a consultation with you. {WHO}.\n\nAnd if you meet founders who need a website or app for their new business, I would be grateful if you passed on my details: hello@aaurigotech.com."),
'info@atovee.com': ("Atovee Steel Constructions Contracting",
 "ISO certified, Dubai Municipality approved and trusted by more than 270 clients across the UAE: \"Engineered Confidence\" is earned.",
 "One small thing I noticed: in your top menu on a laptop, \"Services\" opens a page saying it couldn't be found.",
 "Contractors and developers comparing steel partners usually go straight to that page.",
 f"Something that could help: a page for each service, with photos from your own projects and factory, so people searching for structural steel in Dubai and Sharjah find you. {WHO}."),
'info@hairwavesbycharbel.com': ("Hairwaves by Charbel",
 "Charbel is one of the most prominent hair designers in the region, and the site captures that glamour beautifully.",
 "One small thing I noticed: on your homepage, the \"OUR Services\" title above your services list opens a page saying it couldn't be found.",
 "Clients who want to see your full list of services hit a dead end right there.",
 f"Something that could help: online booking where clients choose the service and stylist and pick a time, day or night. {WHO}, so people searching for a salon nearby find you."),
'info@kopytech.ae': ("Kopytech",
 "Fifteen years of printer service, seven technicians and a 2 hour response in Dubai is the kind of promise an office manager wants to read.",
 "One small thing I noticed: in your footer, under \"Quick Link\", the \"Our Services\" link opens a page saying it couldn't be found.",
 "It is one of the main ways visitors find your rental, repair and AMC pages.",
 f"Something that could help: a simple repair request where an office picks its printer and problem and gets a time slot, so your 2 hour promise starts with one tap. {WHO}."),
'info@topladies.ae': ("Top Spa & Beauty Centre",
 "Growing from a small shop of 10 beauticians in Khalifa City A in 2007 to a full spa, gym and pool for ladies is a lovely story.",
 "One small thing I noticed: in the services list on your homepage, near \"Moroccan Bath\", the \"Swimming Pool\" link opens a page saying it couldn't be found.",
 "Your site is set up to be found for \"ladies swimming pool in Abu Dhabi\", so that is exactly the page those visitors want.",
 f"Something that could help: a page for each service, with photos, prices and booking, so women searching for a ladies pool, gym or spa nearby find you. {WHO}."),
'info@croppers.ae': ("Croppers Gents & Kids Salon",
 "Two branches in Al Nahda and Al Qusais, with a promise of top notch stylists, makes a family haircut easy to plan.",
 "One small thing I noticed: in your top menu, the \"Book Now\" button opens a page saying it couldn't be found.",
 "It is the button that turns a visitor into a booking, so it is the most valuable one on the site.",
 f"Something that could help: online booking where parents choose the branch, the stylist and a time for the whole family. {WHO}, so families nearby find you."),
'info@starrysmileuae.com': ("Starry Smile Dental Centre",
 "\"Good dentistry starts with listening\" and \"Nervous about the dentist? Let's make it easier\" are some of the kindest words I have read on a clinic's website.",
 "One small thing I noticed: on your homepage, under \"A missing tooth shouldn't hold your smile back\", the \"Explore Our Dental Services\" button opens a page saying it couldn't be found.",
 "Someone thinking about an implant is ready to learn more at that exact moment.",
 f"Something that could help: a page for each treatment, implants, root canals and children's dentistry, so families searching in Al Furjan find the right one. {WHO}."),
'customercare@pearldentalclinics.com': ("Pearl Dental Clinic",
 "Multispeciality care, recognised by experts, with dental tourism for patients from abroad, is a lot of trust built into one clinic.",
 "One small thing I noticed: in your footer, the \"DENTAL CONSULTATION\" link opens a page saying it couldn't be found.",
 "A consultation is usually the first step for a new patient, so it is a key page to have working.",
 f"Something that could help: pages for international patients, in their own language, showing treatments, travel and stay. {WHO}, so patients find you in Dubai and abroad."),
'info.noya@theredwoodnursery.com': ("Redwood Montessori Nursery",
 "\"You're not choosing a nursery, you're making a life choice\" is a powerful line, and caring for children from 3 months to 6 years shows real depth.",
 "One small thing I noticed: on your homepage, under \"Maximise Their Early Learning At Home\", the \"VIEW PARENT HUB\" button opens a page saying it couldn't be found.",
 "Parents who want to continue learning at home hit a dead end right there.",
 "Something that could help: a private parent hub where each family sees their child's progress, photos and activities for home. We build fast, custom websites and web apps, and do local and global SEO, so parents nearby find you."),
'info@solaris-spa.com': ("Solaris Massage & Relaxation Center",
 "Eight massage rooms, a Moroccan bath and a hydrotherapy room on Airport Road, with booking by phone, WhatsApp or online, sounds like a real escape.",
 "One small thing I noticed: when I opened your website, my browser marked it as not secure. Even when I typed the secure https address, it sent me back to the unsecured version.",
 "When people book online, a \"not secure\" warning can make them stop before they finish.",
 f"Something that could help: we can set up the security certificate so every page opens securely. {WHO}, so people looking for a massage in Dubai find you."),
'info@ampcoreuae.com': ("Ampcore Electrical Fitting Contracting",
 "DEWA approved, ISO certified and serving the UAE since 2010, from fit outs to EV chargers: that is a strong record.",
 "One small thing I noticed: the link to your website on your map listing, ampcoreuae.com/site/home, opens a page saying it couldn't be found. Your homepage itself works well, so it looks like an old address.",
 "Customers who find you on the map often tap that link first.",
 f"Something that could help: a page for EV charger installation and each main service, set up to show for searches across Dubai. {WHO}."),
}
rows = []
for e, (biz, praise, issue, why, help_) in E.items():
    r = R[e]; ad = r.get('via_ad') == 'yes'
    opening = (f"I came across your ad and spent a few minutes on the {biz} website." if ad
               else f"I came across the {biz} website and spent a few minutes on it.")
    body = (f"Hi there,\n\n{opening} {praise}\n\n{issue}\n\n{why} Is that something you already know about?\n\n{help_}\n\n"
            f"If it would ever help, we would be glad to fix it and set this up for you. No obligation at all.\n\nKind regards,\n\n{SIGN}")
    rows.append({'email': r['email'], 'business': biz, 'subject': f"A note about the {biz} website", 'body': body})
# Elevation Fitness: site down (522), urgent template
rows.append({'email': 'info.jlt@elevationfitness.ae', 'business': 'Elevation Fitness',
             'subject': 'Urgent: the Elevation Fitness website is not opening', 'body':
 "Hi there,\n\nI tried to open the Elevation Fitness website today, and it shows only an error page saying the connection to your server timed out. It was the same when I tried again later.\n\n"
 "Anyone searching for a gym in JLT, or tapping your link from social media, sees that error instead of your classes and memberships.\n\n"
 "It usually means the server behind the site is not responding, often a hosting or renewal issue, and it is normally quick to fix once found.\n\n"
 "We build and look after fast websites and do local and global SEO. If it would help, we would be glad to check it and tell you exactly what is needed, before anything is changed.\n\nKind regards,\n\n" + SIGN})
for r in rows:
    for d in ("—", "–", " - "):
        assert d not in r['body'], (r['business'], d)
    assert not re.search(r"\bfree\b", r['body'], re.I), r['business']
with open('uae-new.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['email', 'business', 'subject', 'body']); w.writeheader(); w.writerows(rows)
print(len(rows), 'written')
