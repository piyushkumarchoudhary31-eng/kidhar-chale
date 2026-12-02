from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
O='/tmp/claude-0/-home-claude/1d6d6033-5f43-54b1-b899-79f6ed6e4a1f/scratchpad/probe/'
def tab(pg,t): pg.tap(f'nav.tabs button[data-v="{t}"]');pg.wait_for_timeout(700)
def cur(pg): return pg.evaluate("location.hash+' tab='+(document.querySelector('nav.tabs button[aria-selected=true]')||{}).dataset?.v+' y='+Math.round(scrollY)")
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
    pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.goto(URL);pg.wait_for_timeout(2500)
    print('pondy',pg.evaluate("kcFuzzy('pondy')"))
    print('start',cur(pg));tab(pg,'explore');pg.evaluate("scrollTo(0,1400)");pg.wait_for_timeout(400);print('explore scrolled',cur(pg))
    tab(pg,'go');tab(pg,'fun');print('fun',cur(pg))
    pg.go_back();pg.wait_for_timeout(500);print('back ->',pg.url[-20:],cur(pg))
    pg.go_back();pg.wait_for_timeout(500);print('back ->',pg.url[-20:],cur(pg))
    pg.go_back();pg.wait_for_timeout(500);print('back ->',pg.url[-20:],cur(pg))
    pg.go_forward();pg.wait_for_timeout(500);print('fwd ->',cur(pg))
    # cheat sheet jump and back
    y=pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(b=>/Cheat sheet/.test(b.innerText)&&b.offsetParent);b.scrollIntoView({block:'center'});return Math.round(scrollY)})()")
    pg.wait_for_timeout(300);pg.tap("text=📋 Cheat sheet >> nth=0");pg.wait_for_timeout(800);print('cheat ->',cur(pg),'was y',y)
    pg.go_back();pg.wait_for_timeout(600);print('back ->',cur(pg))
    # explore suggestions
    pg.evaluate("scrollTo(0,0)");pg.fill('#x-q','');pg.type('#x-q','jodpur',delay=30);pg.wait_for_timeout(900)
    print('sugg:',pg.evaluate("document.querySelector('#x-list').innerText.replace(/\\s+/g,' ').slice(0,200)"))
    pg.evaluate("document.querySelector('.kc-xsug').scrollIntoView({block:'center'})");pg.screenshot(path=O+'sugg.png')
    pg.tap('[data-xq="Jodhpur"]');pg.wait_for_timeout(900);print('after tap:',pg.evaluate("[...document.querySelectorAll('#x-list article h3')].slice(0,3).map(h=>h.innerText)"))
    pg.fill('#x-q','');pg.type('#x-q','जयपुर',delay=30);pg.wait_for_timeout(900);print('hindi:',pg.evaluate("document.querySelector('#x-list').innerText.replace(/\\s+/g,' ').slice(0,160)"))
    # planner
    tab(pg,'plan');pg.evaluate("(()=>{const t=document.querySelector('#p-to');if(t&&!t.offsetParent){document.querySelector('#m-know').click()}})()");pg.wait_for_timeout(400)
    pg.fill('#p-from','Jodhpur');pg.fill('#p-to','Jaipur');pg.fill('#p-days','');pg.fill('#p-budget','');pg.fill('#p-start','2025-03-01')
    pg.tap('#p-go');pg.wait_for_timeout(6000)
    print('note:',pg.evaluate("(document.getElementById('kc-pnote')||{}).innerText"),'| days',pg.input_value('#p-days'),'bud',pg.input_value('#p-budget'),'start',pg.input_value('#p-start'),'| plan:',pg.evaluate("(document.querySelector('#p-out h2,#p-out h3')||{}).innerText"))
    pg.evaluate("document.getElementById('kc-pnote').scrollIntoView({block:'center'})");pg.screenshot(path=O+'note.png')
    pg.fill('#p-from','जोधपुर');pg.fill('#p-to','जैसलमेर');pg.tap('#p-go');pg.wait_for_timeout(1500)
    print('hindi plan err:',pg.evaluate("document.getElementById('p-err').innerText.replace(/\\s+/g,' ')"))
    print('attrs',pg.evaluate("['p-from','x-q','gr-code'].map(i=>{const e=document.getElementById(i);return i+':'+e.getAttribute('autocorrect')+'/'+e.getAttribute('spellcheck')+'/'+e.getAttribute('autocapitalize')})"),'min',pg.evaluate("document.getElementById('t-date').min"))
    print('errs',errs);b.close()
