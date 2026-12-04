import asyncio,json
from playwright.async_api import async_playwright
TESTS=["Jodhpur se Jaisalmer 3 din 5000 me","Himachal 5 days in March from Delhi under 8000","Weekend trip from Delhi under 4000",
"Offbeat places in December from Mumbai, 4 days, 10k","Best time to visit Leh?","What to see in Varanasi?",
"Jodhpur se 3 din, 5000 me, pahad","delhi to manali and kasol 5 days 8000 2 people","budget 5000 3 din jaipur udaipur",
"mujhe goa jana hai 4 din ke liye mumbai se 6000 total for 2 of us","I live in Pune. Planning a solo trek trip in July for a week, cheap",
"जोधपुर से जैसलमेर 3 दिन 5000 में","rishikesh haridwar mussoorie 4 nights from dilli","15 dec se 5 din kerala 12k","manali instead of shimla",
"add kasol","remove kasol","make it cheaper","1 din aur","from bangalore coorg ooty 5 days 9000 only bus no night travel veg",
"how to reach spiti","is kasol safe for solo girls","kitna kharcha lagega ladakh","northeast 7 days 20000 from kolkata in october",
"Day 1: Amber Fort, Hawa Mahal. Day 2: Pushkar lake and Brahma temple. Day 3: Ajmer Sharif dargah then back. Loved this Rajasthan loop from Jaipur, cost me around 6k! #travel #rajasthan"]
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8791/kidhar-chale/'); await pg.wait_for_timeout(2500)
        print('kcChat:',await pg.evaluate('typeof kcChat'), errs)
        for t in TESTS:
            r=await pg.evaluate("t=>{const o=kcChat.parse(t);delete o.raw;Object.keys(o).forEach(k=>{if(o[k]===undefined||(Array.isArray(o[k])&&!o[k].length)||(o[k]&&typeof o[k]==='object'&&!Array.isArray(o[k])&&!Object.keys(o[k]).length))delete o[k]});return JSON.stringify(o)}",t)
            print('•',t[:70],'\n   ',r)
        await b.close()
asyncio.run(m())
