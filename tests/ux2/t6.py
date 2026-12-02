from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);pg=c.new_page();pg.goto(URL);pg.wait_for_timeout(2500)
    pg.tap('#kc-next');pg.wait_for_timeout(300);print('after Next state',pg.evaluate("JSON.stringify(history.state)"))
    pg.go_back();pg.wait_for_timeout(500);print('back -> tour',pg.evaluate("!!document.querySelector('.kc-tour')"),pg.url[-14:])
    pg.tap('nav.tabs button[data-v="fun"]');pg.wait_for_timeout(400);pg.go_back();pg.wait_for_timeout(500);print('tab back',pg.url[-14:])
    c2=b.new_context(**p.devices['iPhone SE']);q=c2.new_page();q.goto(URL);q.wait_for_timeout(2500);q.tap('#kc-skip');q.wait_for_timeout(500)
    print('skip -> state',q.evaluate("JSON.stringify(history.state)"),q.url[-14:],'tour',q.evaluate("!!document.querySelector('.kc-tour')"))
    q.tap('nav.tabs button[data-v="go"]');q.wait_for_timeout(400);q.go_back();q.wait_for_timeout(500);print('then tab back ->',q.url[-14:])
    b.close()
