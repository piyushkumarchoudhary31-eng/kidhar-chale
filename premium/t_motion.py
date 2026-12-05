import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda x:errs.append(x.text) if x.type=='error' and 'net::' not in x.text and 'Failed to load' not in x.text and 'Content Security' not in x.text else None)
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('#kc-skip')&&document.querySelector('#kc-skip').click()"); await pg.wait_for_timeout(400)
        geo="""(()=>{const s=document.querySelector('#kc-pa>.seg'),i=s.querySelector('.kc-segind'),on=s.querySelector('[aria-selected=true]');const a=i.getBoundingClientRect(),b=on.getBoundingClientRect();return [on.id,Math.round(a.left-b.left),Math.round(a.width-b.width),Math.round(a.height-b.height),s.classList.contains('kc-segon')]})()"""
        print('seg start',await pg.evaluate(geo))
        await pg.click('#m-know'); await pg.wait_for_timeout(120); print('seg mid  ',await pg.evaluate(geo)); await pg.wait_for_timeout(600); print('seg end  ',await pg.evaluate(geo))
        await pg.click('#m-pick'); await pg.wait_for_timeout(700); print('seg back ',await pg.evaluate(geo))
        # explore seg
        await pg.evaluate("bgShow('explore')"); await pg.wait_for_timeout(700)
        print('explore seg ind:',await pg.evaluate("(()=>{const s=document.querySelector('#v-explore>.seg');if(!s)return 'none';const i=s.querySelector('.kc-segind'),on=s.querySelector('[aria-selected=true]');return i&&on?Math.round(i.getBoundingClientRect().left-on.getBoundingClientRect().left):'no ind'})()"))
        # details
        await pg.evaluate("bgShow('fun')"); await pg.wait_for_timeout(800)
        await pg.evaluate("(()=>{const d=document.querySelector('details.paycity');let f=d.closest('.kc-fold');if(f&&!f.classList.contains('kc-open'))f.querySelector('h3').click()})()"); await pg.wait_for_timeout(700)
        n=await pg.evaluate("document.querySelectorAll('details.paycity').length"); print('paycity sections:',n)
        if n:
            d=pg.locator('details.paycity').first; sm=d.locator('summary').first
            await d.scroll_into_view_if_needed(); await pg.wait_for_timeout(400)
            s0=await d.evaluate("e=>e.open")
            await sm.click(); await pg.wait_for_timeout(100); mid=await d.evaluate("e=>e.offsetHeight")
            await pg.wait_for_timeout(500); s1=await d.evaluate("e=>[e.open,e.offsetHeight,e.style.height]")
            await sm.click(); await pg.wait_for_timeout(450); s2=await d.evaluate("e=>[e.open,e.offsetHeight]")
            print('details: start open',s0,'| 100ms in h',mid,'| after open',s1,'| after close',s2)
        # fab tuck
        await pg.evaluate("bgShow('city')"); await pg.wait_for_timeout(600)
        await pg.mouse.wheel(0,900); await pg.wait_for_timeout(600); t1=await pg.evaluate("document.querySelector('#kc-chat-fab').classList.contains('kc-tuck')")
        await pg.mouse.wheel(0,-300); await pg.wait_for_timeout(600); t2=await pg.evaluate("document.querySelector('#kc-chat-fab').classList.contains('kc-tuck')")
        print('fab tucked on scroll down:',t1,'back on scroll up:',not t2)
        # chat open/close
        await pg.evaluate("kcChat.open()"); await pg.wait_for_timeout(500); await pg.click('#kc-chat .kc-x'); await pg.wait_for_timeout(50)
        print('chat closing class:',await pg.evaluate("!!document.querySelector('.kcc.kcc-out')")); await pg.wait_for_timeout(400); print('chat removed:',await pg.evaluate("!document.querySelector('.kcc')"))
        print('errors',errs); await b.close()
asyncio.run(m())
