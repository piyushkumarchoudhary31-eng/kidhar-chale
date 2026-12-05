import asyncio,sys
from playwright.async_api import async_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
OUT=sys.argv[1] if len(sys.argv)>1 else 'before'
async def shot(pg,name,full=False):await pg.screenshot(path=f'{OUT}/{name}.png',full_page=full)
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for dev,vp in [('phone',{'width':390,'height':844}),('laptop',{'width':1366,'height':860})]:
            for scheme in ['light','dark']:
                if dev=='laptop' and scheme=='dark':continue
                c=await b.new_context(viewport=vp,device_scale_factor=1,color_scheme=scheme);pg=await c.new_page()
                await pg.goto(B);await pg.wait_for_timeout(2600)
                await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx')")
                t=f'{dev}-{scheme}'
                await shot(pg,t+'-0-tour')
                for sel in ['#kc-skip','.kc-tour .kc-x']:
                    if await pg.locator(sel).count():
                        try:await pg.locator(sel).first.click(timeout=1500)
                        except Exception:pass
                await pg.wait_for_timeout(500);await shot(pg,t+'-1-home')
                # quiz step 2
                ch=pg.locator('#w-fromq button:has-text("Delhi")').first
                if await ch.count():await ch.click();await pg.wait_for_timeout(1000);await shot(pg,t+'-2-quiz2')
                # know-where form
                if await pg.locator('#m-know').count():await pg.click('#m-know');await pg.wait_for_timeout(700);await shot(pg,t+'-3-form')
                # plan
                await pg.evaluate("()=>{const p=bgPlanQuick({from:'Delhi',stops:['Jaipur','Jodhpur'],nd:4,bud:7000,ppl:2});bgRenderPlan(p);bgShow('plan')}");await pg.wait_for_timeout(1300)
                await pg.evaluate("document.querySelector('#p-out').scrollIntoView()");await pg.wait_for_timeout(800);await shot(pg,t+'-4-plan')
                await pg.evaluate("document.querySelector('#p-out .day')&&document.querySelector('#p-out .day').scrollIntoView()");await pg.wait_for_timeout(600);await shot(pg,t+'-5-planday')
                for v in ['explore','go','city','fun']:
                    await pg.evaluate(f"bgShow('{v}')");await pg.evaluate("scrollTo(0,0)");await pg.wait_for_timeout(900);await shot(pg,f'{t}-6-{v}')
                # explore scrolled
                await pg.evaluate("bgShow('explore')");await pg.wait_for_timeout(500);await pg.evaluate("scrollTo(0,700)");await pg.wait_for_timeout(700);await shot(pg,t+'-7-explore2')
                # chat
                await pg.evaluate("kcChat.open('Jodhpur se Jaisalmer 3 din 5000 me')")
                for _ in range(40):
                    await pg.wait_for_timeout(250)
                    if await pg.locator('.kcc-plan').count():break
                await pg.wait_for_timeout(800);await shot(pg,t+'-8-chat');await pg.evaluate("kcChat.close()")
                # account sheet / any sheet: Tools card
                await pg.evaluate("bgShow('fun')");await pg.wait_for_timeout(400)
                det=pg.locator('#v-fun details summary').first
                if await det.count():
                    try:await det.click(timeout=2000);await pg.wait_for_timeout(700);await shot(pg,t+'-9-tools-open')
                    except Exception:pass
                # guide page
                await pg.goto(B+'places/jaisalmer.html');await pg.wait_for_timeout(1200);await shot(pg,t+'-g1-guide');await pg.evaluate("scrollTo(0,900)");await pg.wait_for_timeout(400);await shot(pg,t+'-g2-guide')
                await c.close()
        await b.close()
asyncio.run(m())
