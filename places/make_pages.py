"""Build a static guide page for every place, a page per state/country, a places index, and the sitemap."""
import json, math, re, unicodedata, html, os, shutil
from collections import defaultdict
S = '/home/claude/work/'
R = '/home/claude/kidhar-chale/'
U = 'https://piyushkumarchoudhary31-eng.github.io/kidhar-chale/'
TODAY = '2026-12-04'
TODAY_TXT = '4 Dec 2026'
P = json.load(open(S + 'places.json'))
CO = {}
for l in open(S + 'coords.txt'):
    n, a, b = l.strip().split('|'); CO[n] = (float(a), float(b))
SIGHTS = json.load(open(S + 'seo/sights.json'))
STATEINFO = {x['n']: x for x in json.load(open(S + 'seo/states.json'))}
_enf = open(S + 'know/enforce.js').read()
def _tbl(name):
    m = re.search(r'const ' + name + r'=\{(.*?)\};', _enf, re.S); d = {}
    for k, v in re.findall(r"(?:'([^']+)'|(\w+)):'((?:[^'\\]|\\.)*)'", m.group(1)) if False else []: pass
    for mm in re.finditer(r"(?:'([^']+)'|([a-z ]+)):'((?:[^'\\]|\\.)*)'", m.group(1)): d[(mm.group(1) or mm.group(2)).strip()] = mm.group(3)
    return d
STN = _tbl('KC_STN'); BUSS = _tbl('KC_BUS')
BUSS['delhi'] = 'Kashmere Gate ISBT for Himachal, Punjab, J&K and the Uttarakhand hills; Anand Vihar for UP and Kumaon; Sarai Kale Khan or Bikaner House for Rajasthan'
AUTHOR = {'@type': 'Person', 'name': 'Piyush Choudhary', 'url': 'https://piyushkumarchoudhary31-eng.github.io/kidhar-chale/about.html', 'sameAs': ['https://www.instagram.com/Piyush_Choudhary_21/']}
IG_DM = 'https://ig.me/m/piyush_choudhary_21'
# Places Piyush has told us he has travelled to (or lived in). Only these get the badge.
BEEN = {n: '🎒 Piyush has been here' for n in ['Rishikesh', 'Haridwar', 'Jaipur', 'Chittorgarh', 'Bundi', 'Mount Abu', 'Mathura', 'Vrindavan', 'Jaisalmer',
        'Bikaner', 'Manali', 'Kasol', 'Leh', 'Ajmer', 'Pushkar', 'Chandigarh', 'Vaishno Devi', 'Srinagar', 'Sambhar Lake', 'Osian', 'Ranakpur',
        'Kumbhalgarh', 'Menal', 'Mussoorie']}
BEEN.update({'Jodhpur': '🏠 Piyush’s home city', 'Amritsar': '🏠 Piyush has lived here'})
def byline(root, been=''):
    b = f' · <a class="been" href="{root}about.html#been">{been}</a>' if been else ''
    return f'<p class="byline">By <a href="{root}about.html">Piyush Choudhary</a> · updated {TODAY_TXT}{b} · <a href="{root}how-costs-work.html">how I work out costs</a></p>'
def fixline(root, place):
    return (f'<p class="fixit">Spotted a wrong price, timing or route? <a class="kc-fix" data-place="{E(place)}" href="{IG_DM}" target="_blank" rel="noopener">Tell me on Instagram</a> '
            'and I will fix it for the next traveller.</p>')
def webpage(url, name, typ='WebPage'): return {'@type': typ, '@id': url + '#page', 'url': url, 'name': name, 'inLanguage': 'en-IN', 'dateModified': TODAY, 'author': AUTHOR, 'isPartOf': {'@type': 'WebSite', 'name': 'Kidhar Chale?', 'url': U}}
def fee_txt(f):
    f = str(f or '')
    return f.split(' · ')[0] if f else ''
def _clock(x):
    h, m = map(int, x.split(':')); ap = 'am' if h < 12 or h == 24 else 'pm'; h12 = h % 12 or 12
    return f'{h12}{":%02d" % m if m else ""} {ap}'
def _dur(mins):
    h, m = divmod(abs(mins), 60)
    if not h: return f'{m} min'
    return (f'{h}' + ('½' if m == 30 else '') + (' hr' if h == 1 and m != 30 else ' hrs')) if m in (0, 30) else f'{h} hr {m} min'
def _sun(x):
    m = re.fullmatch(r'(sr|ss)([+-]\d+)?', x); base = 'sunrise' if m.group(1) == 'sr' else 'sunset'; off = int(m.group(2) or 0)
    return base if not off else f'{_dur(off)} {"before" if off < 0 else "after"} {base}'
def tt_txt(t):
    try:
        a, b = t[0]
        if (a, b) == ('00:00', '24:00'): return 'Open 24 hours'
        if (a, b) == ('sr', 'ss'): return 'Sunrise to sunset'
        f = lambda x: _sun(x) if x[:2] in ('sr', 'ss') else _clock(x)
        return f'{f(a)} to {f(b)}'
    except Exception: return ''
PLANS = {x['n']: x for x in json.load(open(S + 'pages/plans.json')) if 'plan' in x}
MS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
TAG = {'u': 'Underrated', 'r': 'Remote', 'b': 'Beaches', 'm': 'Mountains', 's': 'Snow', 't': 'Treks', 'l': 'Lakes', 'w': 'Waterfalls', 'd': 'Desert',
       'h': 'Heritage', 'p': 'Spiritual', 'f': 'Wildlife', 'i': 'Islands', 'k': 'Backpacker hub'}
TAGE = {'u': '💎', 'r': '🛖', 'b': '🏖', 'm': '🏔', 's': '❄️', 't': '🥾', 'l': '🏞', 'w': '💧', 'd': '🐪', 'h': '🏛', 'p': '🛕', 'f': '🐅', 'i': '🏝', 'k': '🎒'}
REGN = {'N': 'North India and the Himalaya', 'NE': 'Northeast India and Sikkim', 'E': 'East India', 'W': 'West India', 'S': 'South India', 'C': 'Central India', 'I': 'Indian islands',
        'XSA': 'Nepal, Bhutan, Sri Lanka and neighbours', 'XSE': 'Southeast Asia', 'XEA': 'East Asia', 'XME': 'Middle East and Central Asia', 'XEU': 'Europe', 'XAF': 'Africa', 'XAM': 'The Americas', 'XOC': 'Australia and the Pacific'}
E = lambda s: html.escape(str(s), quote=True)
_vj = open(S + 'visa/kc-visa.js').read()
VISA = {m[0]: (m[1], m[2]) for m in re.findall(r"(\b[A-Z]{2,8}):\['([NFAEV])','((?:[^'\\]|\\.)*)'\]", _vj)}
for c in re.search(r"\[([^\]]*)\]\.forEach\(c=>V\[c\]=V\.SCHENGEN\)", _vj).group(1).replace("'", '').split(','): VISA[c.strip()] = VISA['SCHENGEN']
VCAT = {'N': 'No visa needed', 'F': 'Visa-free', 'A': 'Visa on arrival', 'E': 'Apply online before you go (e-visa or ETA)', 'V': 'Visa needed'}
_ix = open('/home/claude/standalone/index.html').read()
_ct = re.search(r"const CTRY=\{(.*?)\};", _ix, re.S).group(1)
CODE = {}
for part in re.findall(r"'([^']*)'", _ct):
    for x in re.split(r' (?=[A-Z]{2,3}:)', part):
        c, n = x.split(':', 1); CODE[n] = c


def slug(s):
    s = unicodedata.normalize('NFD', s.replace('&', ' and ')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def months(best):
    out = []
    for part in best.split(','):
        a, _, b = part.partition('-'); a = int(a); b = int(b or a)
        out.append(MS[a - 1] + ('–' + MS[b - 1] if b != a else ''))
    return ', '.join(out)


def km(a, b):
    R_ = 6371; la1, lo1, la2, lo2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    d = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_ * math.asin(math.sqrt(d))


def cost_txt(c, abroad):
    if abroad:
        return ['₹ Cheap (under ₹2,500 a day)', '₹₹ Moderate (₹2,500–5,000 a day)', '₹₹₹ Pricey (over ₹5,000 a day)'][c - 1]
    return ['₹ Cheap: dorms, buses and dhabas', '₹₹ Moderate: a mix of dorms, homestays and shared cabs', '₹₹₹ Pricier: fewer budget beds and more cab rides'][c - 1]


inr = lambda n: '₹' + indian(round(n))


def indian(n):
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts) + ',' + tail


for p in P:
    p['slug'] = slug(p['n']); p['abroad'] = p['reg'].startswith('X'); p['ss'] = slug(p['state']) + '-places'
seen = defaultdict(list)
for p in P: seen[p['slug']].append(p)
for k, v in seen.items():
    if len(v) > 1:
        for p in v: p['slug'] = slug(p['n'] + ' ' + p['state'])
assert len({p['slug'] for p in P}) == len(P)
by_state = defaultdict(list)
for p in P: by_state[p['state']].append(p)
state_reg = {p['state']: p['reg'] for p in P}

HEAD = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#B5431C">
<meta property="og:type" content="article"><meta property="og:site_name" content="Kidhar Chale?"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}icon-192.png" type="image/png"><link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders:wght@700;800&family=Instrument+Sans:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="{root}assets/page.css">
<script type="application/ld+json">{ld}</script>
</head><body><div class="wrap">
<header class="top"><a class="brand" href="{root}"><i>?</i><span>Kidhar Chale<b>?</b></span></a><a class="cta-s" href="{root}#plan">Plan a trip</a></header>
'''
FOOT = '''<footer class="foot"><p><a href="{root}">Trip planner</a> · <a href="{root}places/">All 1,000 places</a> · <a href="{root}places/solo-trip-in-india.html">Solo trips</a> · <a href="{root}places/cheapest-hill-stations-in-india.html">Cheap hill stations</a> · <a href="{root}places/offbeat-places-in-india.html">Offbeat places</a> · <a href="{root}student-savings.html">Student savings</a> · <a href="{root}passes-and-permits.html">Passes and permits</a> · <a href="{root}about.html">About</a> · <a href="{root}how-costs-work.html">How costs work</a> · <a href="{root}privacy.html">Privacy</a> · <a href="{root}terms.html">Terms</a> · <a href="https://www.instagram.com/piyush_choudhary_21/" target="_blank" rel="noopener">Instagram</a></p>
<p class="muted">Prices and timings are typical estimates and change often. Always check before you book or travel.</p></footer>
</div><script src="{root}assets/config.js"></script><script src="{root}assets/photo.js" defer></script><script src="{root}assets/fix.js" defer></script></body></html>
'''


OG = U + 'og-image.png'
IDEAS = '<section><h2>More trip ideas</h2><p class="links"><a href="solo-trip-in-india.html">Best places for a solo trip in India</a> · <a href="cheapest-hill-stations-in-india.html">Cheapest hill stations in India</a> · <a href="offbeat-places-in-india.html">Offbeat and underrated places in India</a> · <a href="places-to-visit-in-summer-in-india.html">Summer</a> · <a href="places-to-visit-in-monsoon-in-india.html">Monsoon</a> · <a href="places-to-visit-in-winter-in-india.html">Winter</a></p></section>\n'
NOINDEX_MIN = 5  # country pages with fewer places than this are kept out of Google (too thin)
def noindex(h): return h.replace('<link rel="canonical"', '<meta name="robots" content="noindex,follow">\n<link rel="canonical"', 1)
HI = {'Andaman & Nicobar': 'अंडमान और निकोबार', 'Andhra Pradesh': 'आंध्र प्रदेश', 'Arunachal Pradesh': 'अरुणाचल प्रदेश', 'Assam': 'असम', 'Bihar': 'बिहार', 'Chandigarh': 'चंडीगढ़', 'Chhattisgarh': 'छत्तीसगढ़', 'Dadra & Nagar Haveli and Daman & Diu': 'दादरा और नगर हवेली और दमन और दीव', 'Delhi': 'दिल्ली', 'Goa': 'गोवा', 'Gujarat': 'गुजरात', 'Haryana': 'हरियाणा', 'Himachal Pradesh': 'हिमाचल प्रदेश', 'Jammu & Kashmir': 'जम्मू और कश्मीर', 'Jharkhand': 'झारखंड', 'Karnataka': 'कर्नाटक', 'Kerala': 'केरल', 'Ladakh': 'लद्दाख', 'Lakshadweep': 'लक्षद्वीप', 'Madhya Pradesh': 'मध्य प्रदेश', 'Maharashtra': 'महाराष्ट्र', 'Manipur': 'मणिपुर', 'Meghalaya': 'मेघालय', 'Mizoram': 'मिज़ोरम', 'Nagaland': 'नागालैंड', 'Odisha': 'ओडिशा', 'Puducherry': 'पुदुचेरी', 'Punjab': 'पंजाब', 'Rajasthan': 'राजस्थान', 'Sikkim': 'सिक्किम', 'Tamil Nadu': 'तमिलनाडु', 'Telangana': 'तेलंगाना', 'Tripura': 'त्रिपुरा', 'Uttar Pradesh': 'उत्तर प्रदेश', 'Uttarakhand': 'उत्तराखंड', 'West Bengal': 'पश्चिम बंगाल'}


def page(p):
    root = '../'
    url = f'{U}places/{p["slug"]}.html'
    ab = p['abroad']
    if ab:
        title = f'{p["n"]} on a Budget: Best Time, Cost, How to Reach | Kidhar Chale?'
        if len(title) > 62: title = f'{p["n"]} on a Budget: Best Time, Cost, How to Reach'
        if len(title) > 62: title = f'{p["n"]} on a Budget: Best Time and Cost'
    else:  # match what people search: "<place> tourist places", "<place> trip plan", "<place> trip budget"
        title = f'{p["n"]} Tourist Places, Trip Plan & Budget | Kidhar Chale?'
        if len(title) > 62: title = f'{p["n"]} Tourist Places, Trip Plan & Budget'
        if len(title) > 62: title = f'{p["n"]} Trip Plan & Budget'
    if len(title) > 62: title = f'{p["n"]} Budget Travel Guide'
    desc = f'{p["why"]} Best time: {months(p["best"])}. {p["reach"]}.'
    if len(desc) < 110: desc += ' ' + ('Daily cost and a sample budget.' if PLANS.get(p['n']) else 'Daily cost and how to plan it.')
    if len(desc) > 158: desc = desc[:155].rsplit(' ', 1)[0] + '…'
    c = CO.get(p['n'])
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'TouristDestination', 'name': p['n'], 'description': p['why'], 'url': url,
         'containedInPlace': {'@type': 'Country' if ab else 'State', 'name': p['state']},
         **({'geo': {'@type': 'GeoCoordinates', 'latitude': c[0], 'longitude': c[1]}} if c else {}),
         'touristType': [TAG[t] for t in p['tags'] if t in TAG]},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Kidhar Chale?', 'item': U},
            {'@type': 'ListItem', 'position': 2, 'name': 'Places', 'item': U + 'places/'},
            {'@type': 'ListItem', 'position': 3, 'name': p['state'], 'item': f'{U}places/{p["ss"]}.html'},
            {'@type': 'ListItem', 'position': 4, 'name': p['n'], 'item': url}]}, webpage(url, title)]}
    pl = PLANS.get(p['n'])
    faq = [(f'When is the best time to visit {p["n"]}?', f'{months(p["best"])}. ' + ('These months have the best weather for a budget trip.' if not ab else 'These months have the best weather; flights are usually cheaper outside school holidays.')),
           (f'How do I reach {p["n"]}?', p['reach'] + '.' if not p['reach'].endswith('.') else p['reach']),
           (f'How much does a trip to {p["n"]} cost?', (f'About {inr(pl["plan"]["sum"])} per person for {len(pl["plan"]["days"])} days from {pl["from"]} on a tight budget, with government buses or sleeper trains, dorm beds and local food. ' if pl else '') + 'Day to day it is ' + (lambda t: t[0].lower() + t[1:])(cost_txt(p['cost'], ab).split(' ', 1)[1]) + '. Real trips usually cost 20 to 40 percent more.')]
    sg = [x for x in SIGHTS if x['c'].lower() == p['n'].lower()]
    if sg and not ab:
        top = [x['n'] for x in sg][:6]
        faq.insert(1, (f'What are the main tourist places in {p["n"]}?', ('The main sights are ' + ', '.join(top[:-1]) + ' and ' + top[-1] if len(top) > 1 else 'The main sight is ' + top[0]) + '. Timings and entry fees for each are listed on this page.'))
    v = VISA.get(CODE.get(p['state'], ''))
    if ab and v: faq.append((f'Do Indians need a visa for {p["state"]}?', f'{VCAT[v[0]]}. {v[1]} Checked November 2026; rules change often, so confirm on the official site before you book.'))
    ld['@graph'].append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
    h = HEAD.format(og=OG, title=E(title), desc=E(desc), url=url, U=U, root=root, ld=json.dumps(ld, ensure_ascii=False))
    h += f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{root}places/">Places</a> › <a href="{p["ss"]}.html">{E(p["state"])}</a> › <span>{E(p["n"])}</span></nav>\n<main>\n'
    h += f'<div class="kc-ph kc-ph-wait" data-ph="{E(p["n"])}|{E(p["state"])}" aria-hidden="true"></div>\n'
    h += f'<h1>{E(p["n"])}{"" if ab else " trip plan and budget"}</h1>{byline(root, BEEN.get(p["n"], "") if not ab else "")}<p class="lede">{E(p["why"])}</p>\n'
    h += '<p class="tags">' + ''.join(f'<span>{TAGE.get(t, "")} {TAG[t]}</span>' for t in p['tags'] if t in TAG) + (f'<span>🌏 {E(p["state"])}</span>' if ab else f'<span>📍 {E(p["state"])}</span>') + '</p>\n'
    h += '<section class="card facts"><dl>'
    h += f'<div><dt>Best time</dt><dd>{months(p["best"])}</dd></div>'
    h += f'<div><dt>How to get there</dt><dd>{E(p["reach"])}</dd></div>'
    h += f'<div><dt>Daily cost</dt><dd>{cost_txt(p["cost"], ab)}</dd></div>'
    if c: h += f'<div><dt>On the map</dt><dd><a href="https://www.google.com/maps/search/?api=1&amp;query={c[0]},{c[1]}" target="_blank" rel="noopener">Google Maps</a> · <a href="https://www.openstreetmap.org/?mlat={c[0]}&amp;mlon={c[1]}#map=11/{c[0]}/{c[1]}" target="_blank" rel="noopener">OpenStreetMap</a></dd></div>'
    h += '</dl><div class="kc-real" data-place="' + E(p['n']) + '"></div></section>\n'
    if sg and not ab:
        h += f'<section class="card"><h2>Tourist places in {E(p["n"])}</h2><ul class="sights">' + ''.join(
            f'<li><b>{E(x["n"])}</b>' + (f' <span>{E(tt_txt(x.get("t")))}</span>' if tt_txt(x.get('t')) else '') + (f'<small>{E(fee_txt(x.get("fee")))}</small>' if fee_txt(x.get('fee')) else '') + '</li>' for x in sg) + '</ul><p class="muted">Timings and fees are the latest we have. They change, so confirm at the gate or on the official site.</p></section>\n'
    k = p['n'].lower()
    arr = [x for x in [('By train', STN.get(k)), ('By bus', BUSS.get(k))] if x[1]]
    if arr and not ab:
        h += f'<section class="card"><h2>Arriving in {E(p["n"])}</h2><dl>' + ''.join(f'<div><dt>{a}</dt><dd>{E(b[0].upper() + b[1:])}</dd></div>' for a, b in arr) + '</dl></section>\n'
    if pl:
        d = pl['plan']['days']; n = len(d)
        h += f'<section class="card"><h2>Sample budget from {E(pl["from"])}</h2>'
        h += f'<p class="big">about {inr(pl["plan"]["sum"])} <small>per person, {n} days</small></p>'
        h += '<p>Worked out by the site’s planner for a tight budget: government buses or sleeper trains, dorm beds and local food. Real trips usually cost 20 to 40 percent more, and travel times on mountain roads can be much longer.</p>'
        h += '<ol class="outline">' + ''.join(f'<li><b>Day {x["day"]}</b> {E(x["city"])}{(" · sleep in " + E(x["stay"]["city"])) if x["stay"].get("price") else ""}</li>' for x in d) + '</ol>'
        h += f'<p><a class="btn" href="{root}?to={E(p["n"])}&amp;from={E(pl["from"])}&amp;days={n}#plan">Make the full day-by-day plan</a> <a class="btn alt" href="{root}?to={E(p["n"])}#plan">Plan from my city</a></p></section>\n'
    else:
        h += f'<section class="card"><h2>Plan this trip</h2><p>Make a day-by-day plan with buses, trains, beds and estimated costs, starting from your city.</p><p><a class="btn" href="{root}?to={E(p["n"])}#plan">Plan a trip to {E(p["n"])}</a></p></section>\n'
    h += '<section class="faq"><h2>Quick answers</h2>' + ''.join(f'<h3>{E(q)}</h3><p>{E(a)}</p>' for q, a in faq) + '</section>\n'
    h += fixline(root, p['n']) + '\n'
    # nearby
    if c:
        near = sorted([(km(c, CO[q['n']]), q) for q in P if q is not p and q['n'] in CO], key=lambda x: x[0])
        near = [x for x in near if x[0] <= 220][:6]
    else:
        near = [(0, q) for q in by_state[p['state']] if q is not p][:6]
    if near:
        h += f'<section><h2>{"Nearby" if c else "More in " + E(p["state"])}</h2><ul class="near">' + ''.join(
            f'<li><a href="{q["slug"]}.html"><b>{E(q["n"])}</b><span>{E(q["why"])}</span>{f"<small>{round(dk)} km away</small>" if c else ""}</a></li>' for dk, q in near) + '</ul></section>\n'
    w = p['n'].replace(' ', '_')
    h += f'<section><h2>Read more</h2><p class="links"><a href="https://en.wikipedia.org/w/index.php?search={E(p["n"])}+{E(p["state"])}" target="_blank" rel="noopener">Wikipedia</a> · <a href="https://en.wikivoyage.org/w/index.php?search={E(p["n"])}" target="_blank" rel="noopener">Wikivoyage</a> · <a href="https://www.google.com/search?q={E(p["n"])}+{E(p["state"])}&amp;tbm=isch" target="_blank" rel="noopener">Photos</a></p></section>\n'
    h += '</main>\n' + FOOT.format(root=root)
    if ab: h = noindex(h)
    return h


def state_page(state, lst):
    root = '../'; ss = slug(state) + '-places'; ab = lst[0]['abroad']
    url = f'{U}places/{ss}.html'
    if ab:
        title = f'{len(lst)} Budget Places to Visit in {state} | Kidhar Chale?'
        if len(title) > 62: title = f'{len(lst)} Budget Places to Visit in {state}'
    else:  # people search "<state> tourist places"
        title = f'{state} Tourist Places: {len(lst)} Budget Places to Visit | Kidhar Chale?'
        if len(title) > 62: title = f'{state} Tourist Places: {len(lst)} Budget Places to Visit'
        if len(title) > 62: title = f'{state} Tourist Places on a Budget'
        if len(title) > 62: title = f'{state} on a Budget'
    desc = f'{len(lst)} places in {state} for budget travellers, with the best time to go, how to reach and daily cost: ' + ', '.join(p['n'] for p in lst[:6]) + ' and more.'
    if len(desc) > 158: desc = desc[:155].rsplit(' ', 1)[0] + '…'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'ItemList', 'name': f'Places to visit in {state}', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': f'{U}places/{p["slug"]}.html', 'name': p['n']} for i, p in enumerate(lst)]},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Kidhar Chale?', 'item': U}, {'@type': 'ListItem', 'position': 2, 'name': 'Places', 'item': U + 'places/'}, {'@type': 'ListItem', 'position': 3, 'name': state, 'item': url}]},
        webpage(url, title, 'CollectionPage')]}
    h = HEAD.format(og=f'{U}places/og/{ss}.png', title=E(title), desc=E(desc), url=url, U=U, root=root, ld=json.dumps(ld, ensure_ascii=False))
    h += f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{root}places/">Places</a> › <span>{E(state)}</span></nav>\n<main>\n'
    si = STATEINFO.get(state)
    h += (f'<h1>Budget places in {E(state)}</h1>' if ab else f'<h1>Tourist places in {E(state)} on a budget</h1>') + byline(root) + f'<p class="lede">{E(si["intro"]) + " " if si else ""}{len(lst)} places picked for students and budget travellers, sorted with the cheapest first.</p>\n'
    if state in HI: h += f'<p class="muted" lang="hi">{E(HI[state])} में घूमने की जगह · {E(state)} me ghumne ki jagah</p>\n'
    mc = defaultdict(int)
    for q in lst:
        for part in q['best'].split(','):
            a, _, b = part.partition('-'); a = int(a); b = int(b or a); rng = range(a, b + 1) if b >= a else list(range(a, 13)) + list(range(1, b + 1))
            for m in rng: mc[m] += 1
    topm = [MS[m - 1] for m, _ in sorted(mc.items(), key=lambda x: -x[1])[:3]]
    cheap = [q['n'] for q in sorted(lst, key=lambda x: (x['cost'], x['n']))[:3]]
    if si:
        li = lambda a: '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in a) + '</ul>'
        h += '<section class="card stinfo"><div class="cols">' + f'<div><h2>Best time</h2><p>{E(si["best"])}</p><h2>Capital</h2><p>{E(si["cap"])}</p></div>' + f'<div><h2>Must-eat</h2>{li(si["food"])}</div><div><h2>Must-do</h2>{li(si["must"])}</div><div><h2>Bring home</h2>{li(si["buy"])}</div><div><h2>Festivals</h2>{li(si["fest"])}</div>' + (f'<div><h2>Cafés</h2><p>{E(si["cafes"])}</p></div>' if si.get('cafes') else '') + '</div></section>\n'
    elif ab:
        v = VISA.get(CODE.get(state, ''))
        h += '<section class="card stinfo"><div class="cols">' + (f'<div><h2>Visa for Indians</h2><p>{VCAT[v[0]]}. {E(v[1])} Checked November 2026; confirm on the official site.</p></div>' if v else '') + f'<div><h2>Most places are best in</h2><p>{", ".join(topm)}</p></div><div><h2>Cheapest to start with</h2><p>{E(", ".join(cheap))}</p></div></div></section>\n'
    h += '<ul class="near grid">'
    for p in sorted(lst, key=lambda x: (x['cost'], x['n'])):
        h += f'<li><a href="{p["slug"]}.html"><b>{E(p["n"])}</b><span>{E(p["why"])}</span><small>Best {months(p["best"])} · {"₹" * p["cost"]}</small></a></li>'
    h += '</ul>\n</main>\n' + FOOT.format(root=root)
    if ab and len(lst) < NOINDEX_MIN: h = noindex(h)
    return h


MONTHS_FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def in_month(best, m):
    for part in best.split(','):
        a, _, b = part.partition('-'); a = int(a); b = int(b or a)
        if (a <= b and a <= m <= b) or (a > b and (m >= a or m <= b)): return True
    return False
def li_place(q, extra=''):
    return f'<li><a href="{q["slug"]}.html"><b>{E(q["n"])}</b><span>{E(q["why"])}</span><small>{extra}Best {months(q["best"])} · {"₹" * q["cost"]}</small></a></li>'
def month_page(m):
    name = MONTHS_FULL[m - 1]; sl = f'best-places-in-{name.lower()}'; url = f'{U}places/{sl}.html'
    ind = [q for q in P if not q['abroad'] and in_month(q['best'], m)]; abr = [q for q in P if q['abroad'] and in_month(q['best'], m)]
    title = f'Best Places to Visit in {name} in India on a Budget'
    desc = f'{len(ind)} places in India that are at their best in {name}, cheapest first, with how to reach and daily cost. Plus {len(abr)} budget trips abroad.'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'ItemList', 'name': f'Budget places to visit in {name}', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'{U}places/{q["slug"]}.html', 'name': q['n']} for i, q in enumerate(sorted(ind, key=lambda x: (x['cost'], x['n']))[:50])]},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Kidhar Chale?', 'item': U}, {'@type': 'ListItem', 'position': 2, 'name': 'Places', 'item': U + 'places/'}, {'@type': 'ListItem', 'position': 3, 'name': name, 'item': url}]}, webpage(url, title, 'CollectionPage')]}
    h = HEAD.format(og=OG, title=E(title), desc=E(desc), url=url, U=U, root='../', ld=json.dumps(ld, ensure_ascii=False))
    h += f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../places/">Places</a> › <span>{name}</span></nav>\n<main>\n<h1>Best places to visit in {name} in India</h1>{byline("../")}'
    h += f'<p class="lede">{len(ind)} places in India are at their best in {name}. They are grouped by region and sorted with the cheapest first. "Best" months come from typical weather; check road and pass status before you go.</p>\n'
    groups = defaultdict(list)
    for q in ind: groups[q['reg']].append(q)
    for reg in ['N', 'NE', 'E', 'W', 'S', 'C', 'I']:
        if groups.get(reg): h += f'<section><h2>{REGN[reg]} <small>{len(groups[reg])}</small></h2><ul class="near grid">' + ''.join(li_place(q) for q in sorted(groups[reg], key=lambda x: (x['cost'], x['n']))) + '</ul></section>\n'
    h += IDEAS
    if abr: h += f'<section><h2>Abroad in {name} <small>{len(abr)}</small></h2><ul class="near grid">' + ''.join(li_place(q, E(q['state']) + ' · ') for q in sorted(abr, key=lambda x: (x['cost'], x['n']))[:24]) + '</ul></section>\n'
    h += '<section><h2>Other months</h2><p class="links">' + ' · '.join(f'<a href="best-places-in-{x.lower()}.html">{x}</a>' for x in MONTHS_FULL if x != name) + '</p></section>\n'
    h += '</main>\n' + FOOT.format(root='../')
    return sl, h
WEEKEND_FROM = ['Delhi', 'Mumbai', 'Bengaluru', 'Kolkata', 'Chennai', 'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Jodhpur', 'Chandigarh', 'Lucknow']
CITYCO = {'Delhi': (28.6139, 77.209), 'Mumbai': (19.076, 72.8777), 'Bengaluru': (12.9716, 77.5946), 'Kolkata': (22.5726, 88.3639), 'Chennai': (13.0827, 80.2707), 'Hyderabad': (17.385, 78.4867), 'Pune': (18.5204, 73.8567), 'Ahmedabad': (23.0225, 72.5714), 'Jaipur': (26.9124, 75.7873), 'Jodhpur': (26.2389, 73.0243), 'Chandigarh': (30.7333, 76.7794), 'Lucknow': (26.8467, 80.9462)}
def weekend_page(city):
    c = CITYCO[city]; sl = f'weekend-trips-from-{slug(city)}'; url = f'{U}places/{sl}.html'
    hills = lambda q: any(t in q['tags'] for t in 'ms')
    rows = []
    for q in P:
        if q['abroad'] or q['n'] not in CO or q['n'].lower() == city.lower(): continue
        d = km(c, CO[q['n']]); road = d * (1.4 if hills(q) else 1.2)
        if 40 <= road <= 420: rows.append((road, road / (30 if hills(q) else 45), q))
    rows.sort(key=lambda x: (x[2]['cost'], x[0]))
    title = f'Weekend Getaways from {city} on a Budget ({len(rows)} Places)'
    desc = f'{len(rows)} budget weekend trips within about 400 km of {city}, with road distance, travel time, best months and daily cost. Plan any of them free.'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'ItemList', 'name': f'Weekend trips from {city}', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'{U}places/{q["slug"]}.html', 'name': q['n']} for i, (_, _, q) in enumerate(rows[:50])]},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Kidhar Chale?', 'item': U}, {'@type': 'ListItem', 'position': 2, 'name': 'Places', 'item': U + 'places/'}, {'@type': 'ListItem', 'position': 3, 'name': f'Weekend trips from {city}', 'item': url}]}, webpage(url, title, 'CollectionPage')]}
    h = HEAD.format(og=OG, title=E(title), desc=E(desc), url=url, U=U, root='../', ld=json.dumps(ld, ensure_ascii=False))
    h += f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../places/">Places</a> › <span>Weekend trips from {E(city)}</span></nav>\n<main>\n<h1>Weekend getaways from {E(city)} on a budget</h1>{byline("../")}'
    h += f'<p class="lede">{len(rows)} places within about 400 km by road, cheapest first. Distances and times are estimates for the road; mountain roads are slower. Tap "Plan" to get buses, trains, beds and a day-by-day budget from {E(city)}.</p>\n<ul class="near grid">'
    for road, hrs, q in rows:
        h += f'<li><a href="{q["slug"]}.html"><b>{E(q["n"])}</b><span>{E(q["why"])}</span><small>~{round(road / 10) * 10} km · ~{max(1, round(hrs * 2) / 2):g} h · best {months(q["best"])} · {"₹" * q["cost"]}</small></a> <a class="plan-s" href="../?from={E(city)}&amp;to={E(q["n"])}&amp;days=2#plan">Plan</a></li>'
    h += '</ul>\n' + IDEAS + '<section><h2>Weekend trips from other cities</h2><p class="links">' + ' · '.join(f'<a href="weekend-trips-from-{slug(x)}.html">{x}</a>' for x in WEEKEND_FROM if x != city) + '</p></section>\n'
    h += '</main>\n' + FOOT.format(root='../')
    return sl, h
def index_page():
    root = '../'; url = f'{U}places/'
    title = '1,000 Budget Travel Guides: India and Abroad | Kidhar Chale?'
    desc = 'Every place on Kidhar Chale?: 643 in India and 357 abroad, with the best time to go, how to reach and daily cost, grouped by state and country.'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'All places', 'url': url}
    h = HEAD.format(og=OG, title=E(title), desc=E(desc), url=url, U=U, root=root, ld=json.dumps(ld))
    h += '<main>\n<h1>All 1,000 places</h1><p class="lede">643 places in India and 357 abroad. Pick a state or country, a month, or a weekend trip from your city.</p>\n'
    h += '<section><h2>Where to go by month</h2><p class="links">' + ' · '.join(f'<a href="best-places-in-{x.lower()}.html">{x}</a>' for x in MONTHS_FULL) + '</p></section>\n'
    h += IDEAS
    h += '<section><h2>Weekend trips from your city</h2><p class="links">' + ' · '.join(f'<a href="weekend-trips-from-{slug(x)}.html">{x}</a>' for x in WEEKEND_FROM) + '</p></section>\n'
    groups = defaultdict(list)
    for st, lst in by_state.items(): groups[state_reg[st]].append((st, lst))
    for reg in ['N', 'NE', 'E', 'W', 'S', 'C', 'I', 'XSA', 'XSE', 'XEA', 'XME', 'XEU', 'XAF', 'XAM', 'XOC']:
        if reg not in groups: continue
        h += f'<section><h2>{REGN[reg]}</h2><ul class="states">' + ''.join(
            f'<li><a href="{slug(st)}-places.html">{E(st)} <small>{len(lst)}</small></a></li>' for st, lst in sorted(groups[reg], key=lambda x: -len(x[1]))) + '</ul></section>\n'
    h += '</main>\n' + FOOT.format(root=root)
    return h



# Topic hubs: built from the same place data, aimed at low-competition searches found in keyword research (Dec 2026)
METROS = {'Delhi', 'Old Delhi', 'Mumbai', 'Pune', 'Bengaluru', 'Chennai', 'Malana'}
def topic_page(sl, title, h1, desc, lede, items, faq, tips=None, crumb=None):
    url = f'{U}places/{sl}.html'
    items = sorted(items, key=lambda x: (x['cost'], x['n']))
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'ItemList', 'name': h1, 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'{U}places/{q["slug"]}.html', 'name': q['n']} for i, q in enumerate(items[:50])]},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Kidhar Chale?', 'item': U}, {'@type': 'ListItem', 'position': 2, 'name': 'Places', 'item': U + 'places/'}, {'@type': 'ListItem', 'position': 3, 'name': crumb or h1, 'item': url}]},
        webpage(url, title, 'CollectionPage'),
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]}
    h = HEAD.format(og=OG, title=E(title), desc=E(desc), url=url, U=U, root='../', ld=json.dumps(ld, ensure_ascii=False))
    h += f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../places/">Places</a> › <span>{E(crumb or h1)}</span></nav>\n<main>\n<h1>{E(h1)}</h1>{byline("../")}<p class="lede">{E(lede)}</p>\n'
    if tips: h += '<section class="card"><h2>' + E(tips[0]) + '</h2><ul>' + ''.join(f'<li>{t}</li>' for t in tips[1]) + '</ul></section>\n'
    groups = defaultdict(list)
    for q in items: groups[q['reg']].append(q)
    for reg in ['N', 'NE', 'E', 'W', 'S', 'C', 'I']:
        if groups.get(reg): h += f'<section><h2>{REGN[reg]} <small>{len(groups[reg])}</small></h2><ul class="near grid">' + ''.join(li_place(q, E(q['state']) + ' · ') for q in groups[reg]) + '</ul></section>\n'
    h += '<section class="faq"><h2>Quick answers</h2>' + ''.join(f'<h3>{E(q)}</h3><p>{E(a)}</p>' for q, a in faq) + '</section>\n'
    h += IDEAS.replace(f'<a href="{sl}.html">', '<a aria-current="page" href="' + sl + '.html">')
    h += '<section><h2>Where to go by month</h2><p class="links">' + ' · '.join(f'<a href="best-places-in-{x.lower()}.html">{x}</a>' for x in MONTHS_FULL) + '</p></section>\n'
    h += '</main>\n' + FOOT.format(root='../')
    return sl, h
def topics():
    IN = [q for q in P if not q['abroad']]
    out_ = []
    solo = [q for q in IN if 'k' in q['tags'] and q['n'] not in METROS]
    ch = [q['n'] for q in sorted(solo, key=lambda x: (x['cost'], x['n']))[:5]]
    pd = [PLANS[q['n']]['plan']['sum'] / len(PLANS[q['n']]['plan']['days']) for q in solo if q['n'] in PLANS]
    pd = sorted(pd); pd = [round(pd[0] / 50) * 50, round(pd[-1] / 50) * 50]
    out_.append(topic_page('solo-trip-in-india', 'Best Places for a Solo Trip in India on a Budget', 'Best places for a solo trip in India',
        f'{len(solo)} budget places in India that are easy for a first solo trip: backpacker towns with hostel dorms, cheap food and other travellers. Cost, best time, how to reach.',
        f'These {len(solo)} places are busy backpacker towns: plenty of hostel dorms, cheap food, buses or trains that run every day, and lots of other people travelling alone. Cheapest first.',
        solo,
        [('Which places in India are good for a first solo trip?', 'Towns with lots of other backpackers and hostel dorms are the easiest: ' + ', '.join(ch) + ' are among the cheapest on this list.'),
         ('How much does a solo trip in India cost?', f'Our sample budgets for these places, from a nearby city on the tightest budget (dorm beds, government buses or sleeper trains, local food), come to about {inr(min(pd))}–{inr(max(pd))} per person a day, travel included. Real trips usually cost 20 to 40 percent more. Open any place for its sample budget.'),
         ('What is the emergency number in India?', '112 is the single emergency number for police, fire and ambulance across India.')],
        ('Tips for travelling alone', ['Book a dorm bed in a hostel for the first night so you arrive with somewhere to go.', 'Try to reach a new town in daylight, and share your live location with someone at home.', 'Keep a photo of your ID on your phone and a paper copy in your bag; some areas also need a permit (see <a href="../passes-and-permits.html">passes and permits</a>).', 'Save 112, the all-India emergency number.', 'Use <a href="../#plan">the planner</a> to see buses, trains, beds and the total cost before you go.']),
        'Solo trips'))
    hill = [q for q in IN if 'm' in q['tags'] and q['cost'] <= 2]
    out_.append(topic_page('cheapest-hill-stations-in-india', 'Cheapest Hill Stations in India: Budget Mountain Trips', 'Cheapest hill stations in India',
        f'{len(hill)} hill stations and mountain towns in India for a cheap trip, sorted cheapest first, with best months, how to reach and daily cost.',
        f'{len(hill)} hill stations and mountain towns, sorted with the cheapest first (₹ = dorms, buses and dhabas). Check road and pass status before you go in winter and the monsoon.',
        hill,
        [('Which is the cheapest hill station in India?', 'The cheapest are the ones you can reach by government bus and where dorms or homestays are common: ' + ', '.join(q['n'] for q in sorted(hill, key=lambda x: (x['cost'], x['n']))[:5]) + ' are among the cheapest on this list.'),
         ('When should I go to a hill station on a budget?', 'Outside May–June and long weekends, when rooms are cheaper. Many high places are snowbound or have closed passes in winter, so check the best months on each page.')], None, 'Cheap hill stations'))
    off = [q for q in IN if 'u' in q['tags']]
    out_.append(topic_page('offbeat-places-in-india', 'Offbeat and Underrated Places in India on a Budget', 'Offbeat and underrated places in India',
        f'{len(off)} offbeat, underrated places in India away from the crowds, with best time, how to reach and daily cost. Cheapest first, grouped by region.',
        f'{len(off)} places most travellers skip, grouped by region and sorted with the cheapest first. Many are remote: buses can be few, so plan the last leg before you go.',
        off,
        [('What are some underrated places in India?', 'A few from this list: ' + ', '.join(q['n'] for q in sorted(off, key=lambda x: (x['cost'], x['n']))[:6]) + '.'),
         ('Are offbeat places more expensive?', 'Daily costs are often lower, but getting there can take longer and may need a shared jeep or taxi for the last part.')], None, 'Offbeat places'))
    seasons = [('summer', 'Summer', [4, 5, 6], 'April to June', 'Plains get very hot from April to June, so this list leans to the hills, the Northeast and high valleys that open for the season.'),
               ('monsoon', 'Monsoon', [7, 8, 9], 'July to September', 'From July to September rain closes some mountain roads and beaches, but waterfalls, the Western Ghats and rain-shadow places like Ladakh and Spiti are at their best.'),
               ('winter', 'Winter', [12, 1, 2], 'December to February', 'From December to February the desert, the plains, the beaches and the south are pleasant, while many high places are snowbound.')]
    for key, nm, ms, span, intro in seasons:
        lst = [q for q in IN if sum(in_month(q['best'], m) for m in ms) >= 2]
        out_.append(topic_page(f'places-to-visit-in-{key}-in-india', f'Places to Visit in {nm} in India on a Budget', f'Places to visit in {key} in India',
            f'{len(lst)} budget places in India that are at their best in {key} ({span}), cheapest first, with how to reach and daily cost.',
            f'{len(lst)} places in India that are good for at least two of the months from {span}, grouped by region and sorted with the cheapest first. {intro}',
            lst,
            [(f'Which are the best places to visit in {key} in India on a budget?', 'Some of the cheapest on this list: ' + ', '.join(q['n'] for q in sorted(lst, key=lambda x: (x['cost'], x['n']))[:6]) + '.'),
             (f'How are these {key} places chosen?', f'Each place has typical best months from its weather. A place is listed here if at least two of the months from {span} are among them. Check the weather and road status before you go.')],
            None, f'{nm} trips'))
    return out_

out = R + 'places/'
if os.path.isdir(out):
    for f in os.listdir(out):
        if f.endswith('.html'): os.remove(out + f)
os.makedirs(out, exist_ok=True)
for p in P: open(out + p['slug'] + '.html', 'w').write(page(p))
for st, lst in by_state.items(): open(out + slug(st) + '-places.html', 'w').write(state_page(st, lst))
assert not set(slug(s) + '-places' for s in by_state) & set(p['slug'] for p in P), 'state slug clashes with a place slug'
open(out + 'index.html', 'w').write(index_page())
EXTRA = []
for m in range(1, 13):
    sl, h = month_page(m); open(out + sl + '.html', 'w').write(h); EXTRA.append(sl)
for cty in WEEKEND_FROM:
    sl, h = weekend_page(cty); open(out + sl + '.html', 'w').write(h); EXTRA.append(sl)
for sl, h in topics(): open(out + sl + '.html', 'w').write(h); EXTRA.append(sl)
# sitemap
urls = [(U, '1.0', 'weekly'), (U + 'places/', '0.8', 'weekly')] + [(f'{U}places/{slug(st)}-places.html', '0.6', 'monthly') for st, lst in by_state.items() if not (lst[0]['abroad'] and len(lst) < NOINDEX_MIN)] + [(f'{U}places/{p["slug"]}.html', '0.7', 'monthly') for p in P if not p['abroad']]
urls += [(f'{U}places/{x}.html', '0.7', 'monthly') for x in EXTRA]
urls += [(U + x, '0.4', 'monthly') for x in ['student-savings.html', 'passes-and-permits.html', 'about.html', 'how-costs-work.html']] + [(U + x, '0.2', 'yearly') for x in ['privacy.html', 'terms.html']]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{f}</changefreq><priority>{pr}</priority></url>\n' for u, pr, f in urls) + '</urlset>\n'
open(R + 'sitemap.xml', 'w').write(sm)
json.dump({p['n']: p['slug'] for p in P}, open(S + 'pages/slugs.json', 'w'), ensure_ascii=False)
print('pages', len(P), 'state pages', len(by_state), 'sitemap urls', len(urls))
