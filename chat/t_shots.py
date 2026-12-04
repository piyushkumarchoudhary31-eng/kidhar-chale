import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
async def plan(pg,msg):
    await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx');localStorage.removeItem('kc_chat_mem')")
    await pg.evaluate(f"kcChat.open({msg!r})")
    for _ in range(80):
        await pg.wait_for_timeout(250)
        if await pg.locator('.kcc-plan').count(): break
    await pg.wait_for_timeout(1200)
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        for name,vp,scheme in [('phone',{'width':390,'height':844},'light'),('laptop',{'width':1366,'height':820},'light'),('phone-dark',{'width':390,'height':844},'dark')]:
            c=await b.new_context(viewport=vp,device_scale_factor=1,color_scheme=scheme); pg=await c.new_page()
            pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(B); await pg.wait_for_timeout(2500)
            for sel in ['#kc-skip','.kc-tour .kc-x']:
                if await pg.locator(sel).count():
                    try: await pg.locator(sel).first.click(timeout=1500)
                    except Exception: pass
            await pg.wait_for_timeout(500)
            if name!='phone-dark': await pg.screenshot(path=f'chat/{name}-home.png')
            await plan(pg,'Delhi se Agra 2 din 3000, 11 dec')
            await pg.screenshot(path=f'chat/{name}-chat.png')
            ov=await pg.evaluate('document.documentElement.scrollWidth>innerWidth+1')
            print(name,'overflow' if ov else 'no overflow')
            await c.close()
        print('errors',errs); await b.close()
asyncio.run(m())
