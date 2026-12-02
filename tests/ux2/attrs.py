from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
    pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2500)
    print(pg.evaluate("""[...document.querySelectorAll('input[type=text],input:not([type]),input[type=search],textarea')].map(e=>e.id+' ac='+e.getAttribute('autocomplete')+' corr='+e.getAttribute('autocorrect')+' cap='+e.getAttribute('autocapitalize')+' spell='+e.getAttribute('spellcheck')+' enter='+e.getAttribute('enterkeyhint')).join('\\n')"""))
    # error visibility
    pg.evaluate("document.querySelector('nav.tabs button[data-v=plan]').click()");pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const t=document.querySelector('#p-to');if(t&&!t.offsetParent){document.querySelector('#m-know').click()}})()");pg.wait_for_timeout(400)
    pg.fill('#p-from','Jodhpur');pg.fill('#p-to','Jaipur');pg.fill('#p-days','3');
    pg.evaluate("document.getElementById('p-go').scrollIntoView({block:'end'})");pg.tap('#p-go');pg.wait_for_timeout(1500)
    print('err rect',pg.evaluate("JSON.stringify(document.getElementById('p-err').getBoundingClientRect())"),'vh',pg.evaluate('innerHeight'))
    pg.screenshot(path='/tmp/claude-0/-home-claude/1d6d6033-5f43-54b1-b899-79f6ed6e4a1f/scratchpad/probe/err.png')
    pg.fill('#p-budget','8000');pg.fill('#p-start','2024-01-05');pg.tap('#p-go');pg.wait_for_timeout(6000)
    print('past date ->',pg.evaluate("document.getElementById('p-err').hidden?'':document.getElementById('p-err').innerText"),'|',pg.evaluate("document.getElementById('p-out').innerText.slice(0,200).replace(/\\s+/g,' ')"))
    b.close()
