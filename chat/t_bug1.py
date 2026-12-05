import asyncio,re,sys
sys.argv=['x']
from playwright.async_api import async_playwright
async def say(pg,t):
    await pg.fill('#kcc-text',t); await pg.press('#kcc-text','Enter')
    for _ in range(120):
        await pg.wait_for_timeout(250)
        if not await pg.locator('.kcc-typing').count(): break
    await pg.wait_for_timeout(700)
    last=await pg.evaluate("[...document.querySelectorAll('.kcc-msg.bot')].pop().innerText")
    chips=await pg.evaluate("[...document.querySelectorAll('.kcc-sugg .kcc-chip')].map(b=>b.textContent).join(' | ')")
    print('>>',t,'\n  ',re.sub(r'\s+',' ',last)[:260],'\n   [',chips,']')
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page()
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/'); await pg.wait_for_timeout(2500)
        for case in [['new trip','Delhi','🏠 I start from Delhi','📍 ','5','budget 5000'],['new trip','Delhi','📍 I want to go to Delhi','Jaipur','3','4000'],['new trip','I want to go to Delhi','from Delhi'],['Delhi se Delhi 3 din 4000']]:
            await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx');localStorage.setItem('kc_chat_mem',JSON.stringify({home:'Delhi'}))")
            await pg.reload(); await pg.wait_for_timeout(2200); await pg.evaluate("kcChat.open()"); await pg.wait_for_timeout(400)
            print('=== case',case)
            for t in case:
                if t[:1] in '🏠📍':
                    loc=pg.locator('.kcc-sugg .kcc-chip',has_text=t[2:].strip() or None).first if t[2:].strip() else pg.locator('.kcc-sugg .kcc-chip').first
                    lbl=await loc.text_content(); await loc.click()
                    for _ in range(120):
                        await pg.wait_for_timeout(250)
                        if not await pg.locator('.kcc-typing').count(): break
                    await pg.wait_for_timeout(700)
                    print('>> [tap]',lbl,'\n  ',re.sub(r'\s+',' ',await pg.evaluate("[...document.querySelectorAll('.kcc-msg.bot')].pop().innerText"))[:260],'\n   [',await pg.evaluate("[...document.querySelectorAll('.kcc-sugg .kcc-chip')].map(b=>b.textContent).join(' | ')"),']')
                else: await say(pg,t)
        await b.close()
asyncio.run(m())
