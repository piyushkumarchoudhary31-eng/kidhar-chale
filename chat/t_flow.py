import asyncio,sys,re
from playwright.async_api import async_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
async def say(pg,t,wait=900):
    await pg.fill('#kcc-text',t); await pg.press('#kcc-text','Enter')
    for _ in range(200):
        await pg.wait_for_timeout(250)
        if not await pg.locator('.kcc-typing').count(): break
    await pg.wait_for_timeout(wait)
    last=await pg.evaluate("(()=>{const m=[...document.querySelectorAll('.kcc-msg.bot')].pop();return m?m.innerText:''})()")
    chips=await pg.evaluate("[...document.querySelectorAll('.kcc-sugg .kcc-chip')].map(b=>b.textContent).join(' | ')")
    print(f'\n>> {t}\n'+re.sub(r'\n+','\n',last)[:900]+f'\n[chips] {chips}')
async def click_chip(pg,text):
    await pg.locator('.kcc-chip,.kcc-card button',has_text=text).last.click()
    for _ in range(200):
        await pg.wait_for_timeout(250)
        if not await pg.locator('.kcc-typing').count(): break
    await pg.wait_for_timeout(900)
    last=await pg.evaluate("(()=>{const m=[...document.querySelectorAll('.kcc-msg.bot')].pop();return m?m.innerText:''})()")
    print(f'\n>> [tap] {text}\n'+re.sub(r'\n+','\n',last)[:900])
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1)
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(B); await pg.wait_for_timeout(2500)
        await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx');localStorage.removeItem('kc_chat_mem')")
        await pg.reload(); await pg.wait_for_timeout(2500)
        # A: from the hero box
        await pg.fill('#kc-ask-in','Jodhpur se Jaisalmer 3 din 5000 me'); await pg.press('#kc-ask-in','Enter')
        for _ in range(60):
            await pg.wait_for_timeout(250)
            if await pg.locator('.kcc-plan').count(): break
        print('A plan card:', re.sub(r'\n+','\n',await pg.evaluate("(document.querySelector('.kcc-plan')||{}).innerText||'none'"))[:700])
        await pg.screenshot(path='chat/phone-a.png')
        await say(pg,'make it cheaper'); await say(pg,'1 din aur'); await say(pg,'add Barmer')
        await say(pg,'share')
        # D: route order
        await say(pg,'new trip'); await say(pg,'delhi to manali and kasol 5 days 8000 2 people'); await click_chip(pg,'Use the cheaper order')
        await pg.screenshot(path='chat/phone-d.png')
        # B: ideas
        await say(pg,'new trip'); await say(pg,'Weekend trip from Delhi under 4000'); await pg.screenshot(path='chat/phone-b.png')
        await click_chip(pg,'Plan this trip')
        # C: state ideas
        await say(pg,'new trip'); await say(pg,'Himachal 5 days in March from Delhi under 8000')
        # E: Q&A
        await say(pg,'Best time to visit Leh?'); await say(pg,'what to see in agra'); await say(pg,'kitna kharcha lagega ladakh')
        # F: slot filling
        await say(pg,'new trip'); await say(pg,'goa jana hai'); await say(pg,'Mumbai'); await say(pg,'3'); await say(pg,'5000')
        # G: closed day (11 Dec 2026 is a Friday)
        await say(pg,'new trip'); await say(pg,'Delhi se Agra 2 din 3000, 11 dec')
        await say(pg,'blah blah qwerty')
        print('\nERRORS',errs)
        await b.close()
asyncio.run(m())
