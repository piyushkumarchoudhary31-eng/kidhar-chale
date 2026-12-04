"""Trust edits to the hand-made pages in gh-pages: About, Privacy, Terms. Safe to run once; asserts if text moved."""
import sys
sys.path.insert(0, '/home/claude/work/srcbranch/places')
R = '/home/claude/kidhar-chale/'
IG_DM = 'https://ig.me/m/piyush_choudhary_21'
GH = 'https://github.com/piyushkumarchoudhary31-eng/kidhar-chale/issues'

def edit(f, pairs):
    s = open(R + f).read()
    for a, b in pairs:
        if b in s and a not in s: continue  # already done
        assert s.count(a) == 1, (f, a[:70], s.count(a)); s = s.replace(a, b)
    open(R + f, 'w').write(s); print('edited', f)

# guides for places Piyush has been (same list as the badge in make_pages.py)
import importlib.util, re, json, unicodedata
def slug(s):
    s = unicodedata.normalize('NFD', s.replace('&', ' and ')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
src = open('/home/claude/work/srcbranch/places/make_pages.py').read()
block = src[src.find('BEEN = {'):src.find('def byline')]
ns = {}; exec(block, ns); BEEN = ns['BEEN']
order = ['Jodhpur', 'Amritsar'] + sorted(k for k in BEEN if k not in ('Jodhpur', 'Amritsar'))
links = ''.join(f'<li><a href="places/{slug(n)}.html">{n}</a></li>' for n in order)

edit('about.html', [
    ('<p class="lede">I made Kidhar Chale? because I wanted one place that tells a student exactly how to go somewhere, where to sleep and what it will really cost. So I built it, and kept it free.</p>',
     '<p class="lede">I made Kidhar Chale? because I wanted one place that tells a student how to get somewhere, where to sleep and roughly what it will cost. So I built it, and kept it free.</p>'),
    ('India is big, and I plan to see all of it, then the world.</p></section>',
     'India is big, and I plan to see all of it, then the world.</p></section>\n\n'
     '<section class="card" id="been"><h2>Guides for places I have been</h2>\n'
     '<p>These guides carry a <b>🎒 Piyush has been here</b> badge, because I have travelled there myself. Every other guide is built from public sources and the same cost rules.</p>\n'
     f'<ul class="beenlist">{links}</ul></section>'),
    ('<li><b>Free for everyone.</b> No sign-up and no ads. Your plans stay on your own phone.</li>',
     '<li><b>Free for everyone.</b> No ads, and no sign-up needed. Your plans stay on your phone unless you choose to sign in.</li>'),
    ('<li><b>Real costs.</b> Plans use government buses, sleeper trains, dorms and dhabas, because that is how students actually travel.</li>',
     '<li><b>Student costs.</b> Plans use government buses, sleeper trains, dorms and dhabas, because that is how students actually travel. Here is <a href="how-costs-work.html">how I work out costs</a>.</li>'),
    ('a.href="' + GH + '"', 'a.href="' + IG_DM + '"'),
    ('<a href="about.html">About</a> · <a href="privacy.html">Privacy</a>',
     '<a href="about.html">About</a> · <a href="how-costs-work.html">How costs work</a> · <a href="privacy.html">Privacy</a>'),
])
edit('privacy.html', [
    ('<p class="muted">Last updated: 28 November 2026</p>', '<p class="muted">Last updated: 4 December 2026</p>'),
    (f'<p>Questions or a problem? Write to us on <a href="{GH}" rel="noopener">GitHub</a>.</p>',
     f'<p>Questions or a problem? Message Piyush on Instagram at <a href="{IG_DM}" target="_blank" rel="noopener">@piyush_choudhary_21</a>, or write on <a href="{GH}" rel="noopener">GitHub</a>.</p>'),
])
edit('terms.html', [
    ('<p class="muted">Last updated: 28 November 2026</p>', '<p class="muted">Last updated: 4 December 2026</p>'),
    (f'<p>Questions or a problem? Write to us on <a href="{GH}" rel="noopener">GitHub</a>.</p>',
     f'<p>Questions or a problem? Message Piyush on Instagram at <a href="{IG_DM}" target="_blank" rel="noopener">@piyush_choudhary_21</a>, or write on <a href="{GH}" rel="noopener">GitHub</a>.</p>'),
])
