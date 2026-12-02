import json,re
from playwright.sync_api import sync_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(**p.devices['iPhone 13']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
  pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  for page in ['places/jaipur.html','places/weekend-trips-from-delhi.html','places/rajasthan-places.html','places/best-places-in-december.html','places/index.html','about.html','student-savings.html']:
    pg.goto(B+page);pg.wait_for_timeout(500)
    links=pg.evaluate("[...document.querySelectorAll('a[href]')].filter(a=>a.href.startsWith(location.origin)).map(a=>({t:a.textContent.trim().slice(0,30),h:a.getAttribute('href')}))")
    apps=[l for l in links if re.search(r'(\.\./|^)\?|#plan|index\.html\?|^\.\./$|^\./$|^/kidhar-chale/\?',l['h'])]
    print('==',page,len(links),'internal links; links into the planner:',[(l['t'],l['h']) for l in apps][:6])
  # follow planner links and see where they land
  for page,sel in [('places/jaipur.html','a[href*="?to="],a[href*="?from="]'),('places/weekend-trips-from-delhi.html','a.plan-s')]:
    pg.goto(B+page);pg.wait_for_timeout(400)
    h=pg.evaluate(f"(()=>{{const a=document.querySelector('{sel}');return a?a.getAttribute('href')+' | '+a.textContent.trim():null}})()")
    if not h:print(page,'no planner link');continue
    pg.click(sel);pg.wait_for_timeout(2000)
    print(page,'->',h,'=> landed',pg.url.replace(B,''),'| tab',pg.evaluate("document.body.dataset.kcTab"),'| form',pg.evaluate("['p-from','p-to','p-days'].map(i=>document.querySelector('#'+i).value)"),'| form visible',pg.evaluate("!!document.querySelector('#p-form').offsetParent"),'| scrollY',pg.evaluate("scrollY"),'| top',pg.evaluate("(()=>{const e=[...document.querySelectorAll('h1,h2,h3,label')].find(e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.top<300&&e.offsetParent});return e?e.textContent.trim().slice(0,50):''})()"))
  print('errors',errs);b.close()
