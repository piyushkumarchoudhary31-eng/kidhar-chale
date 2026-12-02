from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
    pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2000)
    pg.evaluate("document.querySelector('nav.tabs button[data-v=plan]').click()");pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const t=document.querySelector('#p-to');if(t&&!t.offsetParent){document.querySelector('#m-know').click()}})()");pg.wait_for_timeout(400)
    pg.fill('#p-from','Jodhpur');pg.fill('#p-to','Jaipur');pg.fill('#p-days','3');pg.fill('#p-budget','8000');pg.click('#p-go');pg.wait_for_timeout(8000);print('err',pg.evaluate("document.getElementById('p-err').innerText"),pg.evaluate("document.getElementById('p-err').hidden"))
    print('keys',pg.evaluate("Object.keys(localStorage).map(k=>k+':'+localStorage.getItem(k).length)"))
    print('title',pg.evaluate("(document.querySelector('#p-out h2,#p-out h3')||{}).innerText"))
    pg.reload();pg.wait_for_timeout(3000)
    print('keys2',pg.evaluate("Object.keys(localStorage).map(k=>k+':'+localStorage.getItem(k).length)"))
    print('title2',pg.evaluate("(document.querySelector('#p-out h2,#p-out h3')||{}).innerText"), pg.evaluate("location.hash"))
    b.close()
