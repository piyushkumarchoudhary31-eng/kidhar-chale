from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
    pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(3000);pg.reload();pg.wait_for_timeout(3000)
    print('sw',pg.evaluate("navigator.serviceWorker.controller?'controlled':'no'"))
    c.set_offline(True)
    for u in [URL,URL+'#fun',URL+'places/jaipur.html',URL+'places/kasol.html',URL+'privacy.html']:
        try: pg.goto(u);pg.wait_for_timeout(1500);print('offline',u[-25:],'->',pg.title()[:50],'| errs' )
        except Exception as e: print('offline FAIL',u[-25:],str(e)[:80])
    b.close()
