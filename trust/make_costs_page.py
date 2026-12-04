"""Build how-costs-work.html: how the site works out costs, where facts come from, what it can't promise.
Uses the live about.html as the template for the page head and footer. Run csp.py afterwards."""
import json, re, html
R = '/home/claude/kidhar-chale/'
U = 'https://piyushkumarchoudhary31-eng.github.io/kidhar-chale/'
TODAY, TODAY_TXT = '2026-12-04', '4 Dec 2026'
IG_DM = 'https://ig.me/m/piyush_choudhary_21'
tpl = open(R + 'about.html').read()
head = tpl[:tpl.find('<main>')]
foot = tpl[tpl.find('</main>'):]
foot = re.sub(r'<script>if\(!\(window\.KC_CONFIG.*?</script>', '', foot, flags=re.S)

title = 'How Kidhar Chale? Works Out Trip Costs'
desc = 'How Kidhar Chale? works out bus fares, bed prices and food costs for its budget trip plans, where its facts come from, and what it cannot promise.'
url = U + 'how-costs-work.html'
ld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': TODAY,
     'author': {'@type': 'Person', 'name': 'Piyush Choudhary', 'url': U + 'about.html', 'sameAs': ['https://www.instagram.com/Piyush_Choudhary_21/']},
     'isPartOf': {'@type': 'WebSite', 'name': 'Kidhar Chale?', 'url': U}},
    {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': U},
        {'@type': 'ListItem', 'position': 2, 'name': 'How costs work', 'item': url}]}]}

E = lambda s: html.escape(s, quote=True)
h = head
h = re.sub(r'<title>.*?</title>', f'<title>{E(title)} | Kidhar Chale?</title>', h, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">', h)
h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h)
h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(title)} | Kidhar Chale?">', h)
h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(desc)}">', h)
h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
h = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', h, flags=re.S)
h = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', h)  # csp.py adds a fresh one

ROWS = [
    ('Government bus', 'Road distance × about ₹1.2 a km on the plains, ₹1.4 when hills are involved, ₹1.9 between two mountain places', 'At least ₹60'),
    ('Private sleeper or Volvo bus', 'Road distance × about ₹1.8 to ₹2.4 a km', 'At least ₹250'),
    ('Sleeper-class train', 'About ₹0.5 a km plus ₹60. Not used in the hills or on routes with no direct line', 'At least ₹120'),
    ('Shared jeep or taxi', 'About ₹2.5 a km, only for trips under 300 km', 'At least ₹120'),
    ('Bed for the night', 'Dorm bed ₹350, dharamshala or gurudwara sarai ₹150, homestay ₹550, hostel private room ₹650', 'Tight-budget prices'),
    ('Food', 'Breakfast ₹60, lunch ₹120, dinner ₹150 at dhabas and local places', 'About ₹330 a day'),
    ('Entry tickets', 'The Indian ticket price for the main sights, where the site has it', 'Shown on each guide'),
]
rows = ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in ROWS)

h += f'''<main>
<p class="crumbs"><a href="./">Home</a> › How costs work</p>
<h1>How I work out costs</h1>
<p class="byline">By <a href="about.html">Piyush Choudhary</a> · updated {TODAY_TXT}</p>
<p class="lede">Every price on Kidhar Chale? is an estimate made with a few simple rules. It is not a live booking price. Here is how it works, so you know how far to trust it.</p>

<section class="card"><h2>Who is behind this</h2>
<p>Just me, Piyush, a B.Com student from Jodhpur who travels by bus. Kidhar Chale? is not a travel company or an agency. Nobody pays to be listed, there are no paid reviews and no ads.</p>
<p>The guides with a <b>🎒 Piyush has been here</b> badge are places I have travelled to myself. The rest are built from public sources and the same cost rules, and they get better when travellers tell me what they really paid.</p></section>

<section class="card"><h2>The rules behind a budget</h2>
<p>The planner works out the road distance between two places from the map (straight-line distance, plus 20 to 120 percent for bends and hill roads). Then it uses these tight-budget rates, rounded to the nearest ₹10:</p>
<div class="tblwrap"><table class="costs-tbl"><thead><tr><th scope="col">What</th><th scope="col">How it is worked out</th><th scope="col">Floor</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted">If you pick a more comfortable style in the planner (private rooms, AC trains, hotels), it uses higher rates of the same kind.</p></section>

<section class="card"><h2>Where the facts come from</h2>
<ul class="tips">
<li><b>Places:</b> what each place is like, its best months and how to reach it come from Wikipedia, Wikivoyage and OpenStreetMap, plus my own trips for the places I have been.</li>
<li><b>Timings and tickets:</b> opening hours and entry fees for the main sights come from official and public sources. They change, so each guide asks you to confirm at the gate.</li>
<li><b>Weather, maps and money:</b> live weather from Open-Meteo, maps from OpenStreetMap, exchange rates from Exchange Rate API.</li>
<li><b>Visas:</b> rules for Indian passports were checked in November 2026. Always confirm on the country’s official site.</li>
</ul></section>

<section class="card"><h2>What the site can’t promise</h2>
<ul class="tips">
<li><b>Real trips usually cost 20 to 40 percent more</b> than the planner’s tight-budget number. Snacks, autos, water and small tips add up.</li>
<li><b>Festivals, long weekends and peak season</b> push up bus and bed prices, sometimes a lot.</li>
<li><b>Mountain roads are slower</b> than any map says, and landslides or snow can close them.</li>
<li><b>Always check the official source</b> before you book, pay or travel.</li>
</ul></section>

<section class="card"><h2>What “updated” means</h2>
<p>The date on each guide is the day that page was last rebuilt with the newest data. It does not mean I visited the place that day.</p></section>

<section class="card"><h2>How the site makes money</h2>
<p>Right now, it doesn’t. If hotel partner links (like Booking.com or Agoda) are added later, they will be marked next to the link, you will pay the same price, and they will never change which places or stays the site suggests.</p></section>

<section class="card"><h2>Found a mistake?</h2>
<p>If a price, timing or route is wrong, tell me. Every fix helps the next traveller.</p>
<p><a class="btn" href="{IG_DM}" target="_blank" rel="noopener">Message me on Instagram</a> <a class="btn alt" href="./#plan">Plan a trip</a></p></section>
'''
h += foot
open(R + 'how-costs-work.html', 'w').write(h)
print('ok', len(h))
