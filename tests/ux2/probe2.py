import json,sys
from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
def ctx(p,b,**extra):
    c=b.new_context(**p.devices['iPhone SE'],**extra);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}");return c
def tab(pg,t): pg.evaluate(f"document.querySelector('nav.tabs button[data-v=\"{t}\"]').click()");pg.wait_for_timeout(700)
def cur(pg): return pg.evaluate("location.href.replace(location.origin,'')+' tab='+(document.querySelector('nav.tabs button[aria-selected=true]')||{}).dataset?.v+' sheets='+[...document.querySelectorAll('.kc-sheet,[role=dialog]')].filter(e=>e.offsetParent&&!e.hidden).length+' openDetails='+[...document.querySelectorAll('details[open]')].filter(e=>e.offsetParent).length")
with sync_playwright() as p:
    b=p.chromium.launch()
    mode=sys.argv[1]
    if mode=='back':
        c=ctx(p,b);pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2000)
        print('start',cur(pg));tab(pg,'go');tab(pg,'fun');print('after 2 tabs',cur(pg))
        pg.go_back();pg.wait_for_timeout(800);print('back1 ->',pg.url[:60])
        pg.goto(URL);pg.wait_for_timeout(2000);tab(pg,'explore')
        # open first place cheat sheet
        n=pg.evaluate("(()=>{const bs=[...document.querySelectorAll('button')].filter(b=>/Cheat sheet/.test(b.innerText)&&b.offsetParent);bs[0]&&bs[0].click();return bs.length})()")
        pg.wait_for_timeout(800);print('cheat btns',n,'after open',cur(pg))
        pg.go_back();pg.wait_for_timeout(800);print('back2 ->',pg.url[:60])
        pg.goto(URL);pg.wait_for_timeout(2000);tab(pg,'fun')
        pg.evaluate("(()=>{const d=[...document.querySelectorAll('details')].find(d=>d.offsetParent);d.open=true})()");pg.wait_for_timeout(300)
        print('drawer open',cur(pg));pg.go_back();pg.wait_for_timeout(800);print('back3 ->',pg.url[:60])
        # what opens sheets?
        pg.goto(URL);pg.wait_for_timeout(2000)
        print(pg.evaluate("[...document.querySelectorAll('[class*=sheet],[role=dialog]')].map(e=>e.className+'|'+(e.id||'')).slice(0,20)"))
    if mode=='plan':
        cases=[('Jodhpur','Jaipur','0','8000','1'),('Jodhpur','Jaipur','-3','8000','1'),('Jodhpur','Jaipur','200','8000','1'),
               ('Jodhpur','Jaipur','3','0','1'),('Jodhpur','Jaipur','3','300','1'),('Jodhpur','Jaipur','3','8000','0'),
               ('','Jaipur','3','8000','1'),('Jodhpur','','3','8000','1'),('Jodhpur','Jodhpur','3','8000','1'),
               ('Jodhpur','asdfgh','3','8000','1'),('jodhpur ',',,jaipur,, udaipur ,','4','8000','1'),
               ('Delhi','Jaipur, Agra, Varanasi, Goa, Manali, Leh, Ooty, Munnar, Shillong, Gangtok','3','8000','1'),
               ('जोधपुर','जयपुर','3','8000','1'),('London','Goa','5','30000','1'),('Jodhpur','Jaipur','3','','2'),
               ('Jodhpur','Jaipur','3','99999999','1'),('Jodhpur','Jaipur','2.5','8000','1.5')]
        c=ctx(p,b);pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto(URL);pg.wait_for_timeout(2000);tab(pg,'plan')
        pg.evaluate("(()=>{const t=document.querySelector('#p-to');if(t&&!t.offsetParent){const k=document.querySelector('#m-know');k&&k.click()}})()");pg.wait_for_timeout(500)
        print('form visible',pg.evaluate("!!document.querySelector('#p-to').offsetParent"))
        for cs in cases:
            pg.evaluate("""(v)=>{const ids=['p-from','p-to','p-days','p-budget','p-people'];ids.forEach((id,i)=>{const e=document.getElementById(id);e.value=v[i];e.dispatchEvent(new Event('input',{bubbles:true}))})}""",list(cs))
            errs.clear();pg.evaluate("document.getElementById('p-go').click()");pg.wait_for_timeout(4200)
            r=pg.evaluate("""()=>{const e=document.getElementById('p-err'),o=document.getElementById('p-out');const dl=[...document.querySelectorAll('.kc-dym,[class*=didyou],[role=alert]')].filter(x=>x.offsetParent).map(x=>x.innerText.slice(0,90));
            return {err:e&&e.offsetParent?e.innerText.slice(0,120):'',out:o&&o.offsetParent?o.innerText.replace(/\\s+/g,' ').slice(0,230):'',alerts:dl,inv:[...document.querySelectorAll('#p-form :invalid')].map(x=>x.id)}}""")
            print('\nCASE',cs,'\n  ',r,'\n  errs',errs)
    if mode=='reload':
        c=ctx(p,b);pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2000);tab(pg,'plan')
        pg.evaluate("(()=>{const t=document.querySelector('#p-to');if(t&&!t.offsetParent){document.querySelector('#m-know').click()}})()");pg.wait_for_timeout(400)
        pg.fill('#p-from','Jodhpur');pg.fill('#p-to','Jaipur');pg.fill('#p-days','3');pg.fill('#p-budget','8000');pg.click('#p-go');pg.wait_for_timeout(4500)
        print('plan shown',pg.evaluate("!!document.getElementById('p-out').offsetParent"),cur(pg))
        tab(pg,'go');pg.reload();pg.wait_for_timeout(2500);print('after reload',cur(pg))
        tab(pg,'plan');print('plan after reload',pg.evaluate("(document.getElementById('p-out').offsetParent?document.getElementById('p-out').innerText.slice(0,80):'none')"))
        # offline
        pg.wait_for_timeout(1500);print('sw',pg.evaluate("navigator.serviceWorker&&navigator.serviceWorker.controller?'controlled':'no'"))
        c.set_offline(True);
        try: pg.reload();pg.wait_for_timeout(2500);print('offline reload ok, title',pg.title(),cur(pg))
        except Exception as e: print('offline reload failed',str(e)[:120])
        # double tap make plan
        c.set_offline(False)
    if mode=='search':
        c=ctx(p,b);pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2000);tab(pg,'explore')
        for q in ['jodh','jodpur','Jaisalmir','udaipur ','UDAIPUR','manali kasol','जयपुर','goa beach','pondy','xyzq']:
            pg.fill('#x-q','');pg.type('#x-q',q,delay=20);pg.wait_for_timeout(700)
            r=pg.evaluate("""()=>{const cards=[...document.querySelectorAll('#x-list .place, #x-list article, #x-list > *')].filter(e=>e.offsetParent);return cards.length+' | '+cards.slice(0,3).map(c=>(c.querySelector('h3,h4,b')||c).innerText.split('\\n')[0]).join(' ; ')+' | '+((document.querySelector('#x-empty,.empty')||{}).innerText||'').slice(0,80)}""")
            print(repr(q),r)
    b.close()
