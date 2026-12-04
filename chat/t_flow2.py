import asyncio,re,sys
sys.path.insert(0,'chat')
from t_flow import say,click_chip
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/'); await pg.wait_for_timeout(2500)
        await pg.evaluate("localStorage.removeItem('kc_chat_log');localStorage.removeItem('kc_chat_ctx');localStorage.setItem('kc_chat_mem',JSON.stringify({home:'Jodhpur',people:2}))")
        await pg.reload(); await pg.wait_for_timeout(2500); await pg.evaluate("kcChat.open()"); await pg.wait_for_timeout(500)
        await say(pg,'goa jana hai'); await say(pg,'Mumbai'); await say(pg,'3'); await say(pg,'5000')
        await say(pg,'new trip'); await say(pg,'Delhi se Agra 2 din 3000, 11 dec')
        await say(pg,'kitna kharcha lagega ladakh')
        await say(pg,'manali instead of agra')
        await pg.screenshot(path='chat/phone-flow2.png')
        print('ERRORS',errs); await b.close()
asyncio.run(m())
