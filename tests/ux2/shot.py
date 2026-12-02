import sys
from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
tab,out=sys.argv[1],sys.argv[2]; dev=sys.argv[3] if len(sys.argv)>3 else 'iPhone SE'; scroll=int(sys.argv[4]) if len(sys.argv)>4 else 0
lang=sys.argv[5] if len(sys.argv)>5 else ''
with sync_playwright() as p:
    b=p.chromium.launch()
    kw=dict(**p.devices[dev]) if dev!='laptop' else dict(viewport={'width':1366,'height':768})
    c=b.new_context(**kw); init="try{localStorage.setItem('bg_toured','true')}catch(e){}"
    if lang: init+="try{localStorage.setItem('bg_uilang',JSON.stringify('%s'))}catch(e){}"%lang
    c.add_init_script(init); pg=c.new_page(); pg.goto(URL); pg.wait_for_timeout(2500)
    pg.evaluate(f"document.querySelector('nav.tabs button[data-v=\"{tab}\"]')?.click()"); pg.wait_for_timeout(1000)
    pg.evaluate(f"scrollTo(0,{scroll})"); pg.wait_for_timeout(500)
    pg.screenshot(path=out); b.close()
