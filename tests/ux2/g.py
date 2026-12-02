from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('http://localhost:8791/kidhar-chale/');pg.wait_for_timeout(2000)
    print(pg.evaluate("[typeof kcUnknownPlaces, typeof placeInfo, typeof show, typeof load, typeof renderPlan]"))
    print(pg.evaluate("JSON.stringify((bgFindPlace('pondy')||[]).slice(0,3).map(x=>x.p.n+':'+x.sc))"), pg.evaluate("JSON.stringify((bgFindPlace('jodpur')||[]).slice(0,3).map(x=>x.p.n+':'+x.sc))"),pg.evaluate("JSON.stringify((bgFindPlace('bombay')||[]).slice(0,3).map(x=>x.p.n))"))
    print(pg.evaluate("bgPlaceNames().length"), pg.evaluate("bgPlaces.length"))
    b.close()
