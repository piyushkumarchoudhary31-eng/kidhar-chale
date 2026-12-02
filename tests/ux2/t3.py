from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(**p.devices['iPhone SE']);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
    pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.goto(URL);pg.wait_for_timeout(2500)
    for q in ['jodpur','Jaisalmir','pondy','dilli','जोधपुर','जयपुर','जैसलमेर','उदयपुर','आगरा','दिल्ली','मनाली','ऋषिकेश','शिमला','गोवा','मुंबई','वाराणसी','कसोल','Hampii','Rishikes','Darjiling','xyzq','Manalli','Udaypur','Gokarana','Mcleodganj']:
        print(q,'->',pg.evaluate("q=>kcFuzzy(q)",q))
    print('errs',errs)
    b.close()
