import asyncio,json,sys,time
from playwright.async_api import async_playwright
B='http://127.0.0.1:8791/kidhar-chale/'
STATE,DEV=sys.argv[1],sys.argv[2]
OUT=f'/tmp/claude-0/-home-claude/1d6d6033-5f43-54b1-b899-79f6ed6e4a1f/scratchpad/clicks/{DEV}-{STATE}.jsonl'
SETUP={
 'explore':"bgShow('explore')",
 'plan-pick':"bgShow('plan')",
 'plan-know':"bgShow('plan');document.querySelector('#m-know')&&document.querySelector('#m-know').click()",
 'plan-made':"bgShow('plan');document.querySelector('#m-know')&&document.querySelector('#m-know').click();document.querySelector('#p-start').value='2026-12-20';bgRenderPlan(bgPlanQuick({from:'Jodhpur',stops:['Delhi'],nd:5,bud:8000,ppl:1}))",
 'go':"bgShow('go')",
 'city':"bgShow('city')",
 'fun':"bgShow('fun')",
}
# visible things a visitor can tap; header/nav/footer only in the explore run
CAND="""(state)=>{const sel='a[href],button,[role=tab],summary,label.check,.kc-fold>h3';
 const inScope=e=>{if(e.closest('footer,.foot,header.top,nav.tabs,.kc-top,.kc-side'))return state==='explore';return true};
 const out=[];const seen={};
 document.querySelectorAll(sel).forEach(e=>{if(!e.offsetParent&&getComputedStyle(e).position!=='fixed')return;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return;if(!inScope(e))return;if(e.disabled)return;
   const sig=[e.tagName,(e.getAttribute('aria-label')||e.textContent||'').trim().replace(/\\s+/g,' ').slice(0,60),e.getAttribute('href')||'',e.id||''].join('|');seen[sig]=(seen[sig]||0)+1;out.push({sig,n:seen[sig]})});return out}"""
FIND="""([state,sig,n])=>{const sel='a[href],button,[role=tab],summary,label.check,.kc-fold>h3';let k=0;
 for(const e of document.querySelectorAll(sel)){if(!e.offsetParent&&getComputedStyle(e).position!=='fixed')continue;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
   const s=[e.tagName,(e.getAttribute('aria-label')||e.textContent||'').trim().replace(/\\s+/g,' ').slice(0,60),e.getAttribute('href')||'',e.id||''].join('|');if(s===sig&&++k===n){e.setAttribute('data-qa','x');return true}}return false}"""
SNAP="""()=>{const top=[...document.querySelectorAll('h1,h2,h3,.dayhead,.eyebrow,legend,label,.card')].find(e=>{const r=e.getBoundingClientRect();return r.top>=-4&&r.top<innerHeight*0.6&&e.offsetParent&&e.textContent.trim()});
 return{y:Math.round(scrollY),tab:document.body.dataset.kcTab||'',url:location.href.replace(location.origin,''),sheets:[...document.querySelectorAll('.kc-sheet,.kc-tour,[role=dialog]')].filter(e=>e.offsetParent&&!e.hidden).length,
  open:document.querySelectorAll('details[open],.kc-fold.kc-open').length,top:top?top.textContent.trim().replace(/\\s+/g,' ').slice(0,60):'',vh:innerHeight,mut:window.__m||0,focus:(document.activeElement&&(document.activeElement.id||document.activeElement.tagName))||''}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    kw=dict(**p.devices['iPhone 13']) if DEV=='phone' else dict(viewport={'width':1366,'height':860})
    async def mk():
      c=await b.new_context(**kw);await c.add_init_script("try{localStorage.setItem('bg_toured','true')}catch(e){}")
      async def h(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return await r.continue_()
        return await r.abort()
      await c.route('**/*',h);return c
    async def ready(c):
      pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
      await pg.goto(B,wait_until='load');await pg.wait_for_timeout(900);await pg.evaluate(SETUP[STATE]);await pg.wait_for_timeout(700)
      return pg,errs
    c=await mk();pg,_=await ready(c);cands=await pg.evaluate(CAND,STATE);await c.close()
    f=open(OUT,'w');t0=time.time()
    for cd in cands:
      c=await mk();pg,errs=await ready(c)
      ok=await pg.evaluate(FIND,[STATE,cd['sig'],cd['n']])
      if not ok:f.write(json.dumps({'sig':cd['sig'],'n':cd['n'],'res':'not found on reload'})+'\n');await c.close();continue
      el=pg.locator('[data-qa=x]')
      try:await el.scroll_into_view_if_needed(timeout=2000)
      except Exception:pass
      await pg.wait_for_timeout(150)
      await pg.evaluate("window.__m=0;new MutationObserver(m=>window.__m+=m.length).observe(document.body,{subtree:true,childList:true,attributes:true,characterData:true})")
      before=await pg.evaluate(SNAP);popups=[]
      href=await pg.evaluate("()=>{const e=document.querySelector('[data-qa=x]');return e&&e.href?{href:e.href,target:e.target||''}:null}")
      c.on('page',lambda np:popups.append(np))
      try:await el.click(timeout=2500)
      except Exception as e:
        f.write(json.dumps({'sig':cd['sig'],'n':cd['n'],'res':'click failed: '+str(e)[:120]})+'\n');await c.close();continue
      await pg.wait_for_timeout(900)
      try:after=await pg.evaluate(SNAP)
      except Exception:after={'url':pg.url.replace('http://127.0.0.1:8791',''),'y':0,'tab':'','sheets':0,'open':0,'top':'','vh':0,'mut':0,'focus':''}
      pop=[np.url for np in popups]
      f.write(json.dumps({'sig':cd['sig'],'n':cd['n'],'before':before,'after':after,'popups':pop,'href':href,'errs':errs})+'\n');f.flush()
      await c.close()
    print(STATE,DEV,len(cands),'clicks',round(time.time()-t0),'s')
    await b.close()
asyncio.run(main())
