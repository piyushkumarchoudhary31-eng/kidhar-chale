import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page(); errs=[];fired=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:(fired.append(d.message),asyncio.ensure_future(d.dismiss())))
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/'); await pg.wait_for_timeout(2500)
        await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx');localStorage.removeItem('kc_chat_mem')")
        await pg.evaluate("kcChat.open('<img src=x onerror=alert(1)> Jodhpur se <script>alert(2)</script> Jaisalmer 3 din 5000')")
        for _ in range(60):
            await pg.wait_for_timeout(250)
            if await pg.locator('.kcc-plan').count(): break
        imgs=await pg.evaluate("document.querySelectorAll('#kc-chat img').length")
        print('xss: images in chat',imgs,'dialogs',fired)
        # reload: remembered?
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/?ask='); await pg.wait_for_timeout(2200)
        await pg.evaluate("kcChat.open()"); await pg.wait_for_timeout(600)
        print('after reload, messages:',await pg.evaluate("document.querySelectorAll('.kcc-msg').length"),'| last:',(await pg.evaluate("[...document.querySelectorAll('.kcc-msg.bot')].pop().innerText"))[:90])
        # ?ask= deep link
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/?ask=best%20time%20for%20spiti'); await pg.wait_for_timeout(3000)
        print('deep link:',(await pg.evaluate("[...document.querySelectorAll('.kcc-msg.bot')].pop().innerText"))[:120])
        # Hindi UI
        await pg.evaluate("kcChat.close()"); 
        for sel in ['#kc-skip','.kc-tour .kc-x']:
            if await pg.locator(sel).count():
                try: await pg.locator(sel).first.click(timeout=1500)
                except Exception: pass
        hb=pg.locator('button:has-text("हिंदी")').first
        if await hb.count(): await hb.click(); await pg.wait_for_timeout(800)
        print('lang',await pg.evaluate("document.documentElement.lang"))
        await pg.evaluate("kcChat.open('जोधपुर से जैसलमेर 3 दिन 5000 में')")
        for _ in range(60):
            await pg.wait_for_timeout(250)
            if await pg.locator('.kcc-plan').count()>1 or (await pg.locator('.kcc-plan').count() and 'जैसलमेर' in (await pg.evaluate("document.querySelector('#kc-chat').innerText"))): break
        await pg.wait_for_timeout(800)
        print('hindi msg reply:',(await pg.evaluate("[...document.querySelectorAll('.kcc-msg.bot')].pop().innerText"))[:160].replace('\n',' | '))
        await pg.screenshot(path='chat/phone-hindi.png')
        print('errors',errs); await b.close()
asyncio.run(m())
