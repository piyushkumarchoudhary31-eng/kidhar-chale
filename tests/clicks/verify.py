from playwright.sync_api import sync_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
with sync_playwright() as p:
  b=p.chromium.launch()
  for dev in ['phone','laptop']:
    kw=dict(**p.devices['iPhone 13']) if dev=='phone' else dict(viewport={'width':1366,'height':860})
    c=b.new_context(**kw);c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}");c.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
    pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B);pg.wait_for_timeout(1200)
    for v,bid in [('fun','#m-add'),('fun','#g-add'),('city','#c-ask')]:
      pg.evaluate(f"bgShow('{v}')");pg.wait_for_timeout(300);pg.click(bid);pg.wait_for_timeout(400)
      print(dev,bid,'->',pg.evaluate("[...document.querySelectorAll('.kc-need')].filter(m=>m.offsetParent).map(m=>m.textContent).join(' / ')"),'| focus',pg.evaluate("document.activeElement.id"))
    pg.evaluate("bgShow('fun')");pg.wait_for_timeout(300);pg.fill('#g-names','Piyush, Aman');pg.wait_for_timeout(200);pg.click('#g-add');pg.wait_for_timeout(300)
    print(dev,'g-add after names ->',pg.evaluate("[...document.querySelectorAll('.kc-need')].map(m=>m.textContent).join(' / ')"))
    pg.evaluate("bgShow('city')");pg.fill('#c-any','Hampi');pg.click('#c-ask');pg.wait_for_timeout(500)
    print(dev,'show info Hampi ->',pg.evaluate("document.querySelector('#c-ans').innerText.slice(0,60)").replace('\n',' '),'| hints left',pg.evaluate("document.querySelectorAll('.kc-need').length"))
    if dev=='laptop':
      pg.evaluate("bgShow('explore')");k=pg.locator('[data-kcf=keys]');k.scroll_into_view_if_needed();k.click();pg.wait_for_timeout(300)
      print('keys ->',pg.evaluate("(document.querySelector('.kc-keys')||{}).textContent"))
      for t in ['Places','Weekend trips','Map','States','Money and split','Buses, trains, flights','Plan a trip','Pick for me','See an example','Right now near me']:
        pg.evaluate("bgShow('explore')");pg.wait_for_timeout(200)
        btn=pg.locator('.kc-footer button',has_text=t).first;btn.scroll_into_view_if_needed();btn.click();pg.wait_for_timeout(1000)
        r=pg.evaluate("""()=>{const v=[...document.querySelectorAll('main section[id^=v-]')].filter(s=>!s.hidden&&s.offsetParent).map(s=>s.id);
          const seg=document.querySelector('#v-explore > .seg button[aria-pressed=true],#v-explore > .seg button.on,#v-explore > .seg [aria-selected=true]');
          const h=[...document.querySelectorAll('h2,h3')].filter(h=>{const r=h.getBoundingClientRect();return r.top>60&&r.top<700&&h.offsetParent}).slice(0,2).map(h=>h.textContent.trim().slice(0,40));
          return {y:Math.round(scrollY),views:v.join(','),seg:seg&&seg.textContent.trim(),headings:h}}""")
        print('laptop footer',t,'->',r)
    print(dev,'errors',errs)
    c.close()
  b.close()
