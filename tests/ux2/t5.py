from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch()
    for dev in ['iPhone SE','laptop']:
        kw=dict(**p.devices[dev]) if dev!='laptop' else dict(viewport={'width':1366,'height':768})
        c=b.new_context(**kw);pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto(URL);pg.wait_for_timeout(2500)
        print(dev,'tour open',pg.evaluate("!!document.querySelector('.kc-tour')"),pg.evaluate("JSON.stringify(history.state)"))
        pg.go_back();pg.wait_for_timeout(500);print(' back -> url',pg.url[-16:],'tour',pg.evaluate("!!document.querySelector('.kc-tour')"))
        # tour closed by Skip: history should not leave a dead step
        c2=b.new_context(**kw);pg2=c2.new_page();pg2.goto(URL);pg2.wait_for_timeout(2500);pg2.click('#kc-skip');pg2.wait_for_timeout(500)
        print(' skip -> state',pg2.evaluate("JSON.stringify(history.state)"),'len',pg2.evaluate("history.length"))
        # laptop/phone tab nav + back
        sel='nav.tabs button[data-v="fun"]'
        pg2.click(sel);pg2.wait_for_timeout(500);pg2.go_back();pg2.wait_for_timeout(500);print(' tab then back ->',pg2.evaluate("location.hash"),pg2.url[-14:])
        print(' errs',errs);c.close();c2.close()
    b.close()
