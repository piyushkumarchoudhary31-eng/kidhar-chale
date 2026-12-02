# Layout / tap-size / overlap / input-attribute probe across tabs, sizes, language, theme
import json,sys
from playwright.sync_api import sync_playwright
URL='http://localhost:8791/kidhar-chale/'
TABS=['explore','plan','go','city','fun']
JS=r'''(tab)=>{
const R=[];const vis=e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return false;const cs=getComputedStyle(e);if(cs.visibility==='hidden'||cs.opacity==='0')return false;return e.offsetParent!==null||cs.position==='fixed'};
const nm=e=>(e.id?'#'+e.id:'')+'.'+[...e.classList].slice(0,2).join('.')+' "'+(e.innerText||e.value||e.getAttribute('aria-label')||'').trim().slice(0,30).replace(/\s+/g,' ')+'"';
const W=innerWidth;
if(document.documentElement.scrollWidth>W+1)R.push(['overflow',document.documentElement.scrollWidth-W]);
// wide elements
for(const e of document.querySelectorAll('body *')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.right>W+2&&getComputedStyle(e).position!=='fixed'){let p=e.parentElement,ok=false;while(p){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden'){ok=true;break}p=p.parentElement}if(!ok)R.push(['offscreen',nm(e),Math.round(r.right-W)])}}
// tap targets
const coarse=matchMedia('(pointer:coarse)').matches;
for(const e of document.querySelectorAll('button,a[href],[role=button],input,select,summary,label[for]')){if(!vis(e))continue;const r=e.getBoundingClientRect();
 if(e.tagName==='A'&&e.closest('p,li')&&getComputedStyle(e).display==='inline')continue;
 if(e.type==='checkbox'||e.type==='radio'||e.type==='hidden')continue;
 if(coarse&&(r.height<32||r.width<32))R.push(['small',nm(e),Math.round(r.width)+'x'+Math.round(r.height)])}
// clipped text
for(const e of document.querySelectorAll('button,a,h1,h2,h3,h4,b,strong,span,p,label,small,div')){if(!vis(e)||e.children.length>2)continue;const cs=getComputedStyle(e);if((cs.overflow.includes('hidden')||cs.textOverflow==='ellipsis')&&e.scrollWidth>e.clientWidth+2&&e.innerText.trim())R.push(['clipped',nm(e),e.scrollWidth-e.clientWidth])}
// nameless controls
for(const e of document.querySelectorAll('button,a[href]')){if(!vis(e))continue;const t=(e.innerText||'').trim()||e.getAttribute('aria-label')||e.title||(e.querySelector('img[alt]')||{}).alt;if(!t)R.push(['noname',e.outerHTML.slice(0,90)])}
for(const e of document.querySelectorAll('input,select,textarea')){if(!vis(e)||['hidden','button','submit'].includes(e.type))continue;const has=e.labels&&e.labels.length||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.title;if(!has)R.push(['nolabel',nm(e),e.placeholder||''])}
for(const e of document.querySelectorAll('img')){if(vis(e)&&!e.hasAttribute('alt'))R.push(['noalt',e.src.slice(-50)])}
// overlapping fixed bars
const fixed=[...document.querySelectorAll('body *')].filter(e=>{const p=getComputedStyle(e).position;return(p==='fixed'||p==='sticky')&&vis(e)});
return {R,fixed:fixed.map(e=>nm(e)+' '+JSON.stringify(e.getBoundingClientRect().toJSON?{t:Math.round(e.getBoundingClientRect().top),b:Math.round(e.getBoundingClientRect().bottom)}:0))}}'''
BOTTOM=r'''()=>{scrollTo(0,document.documentElement.scrollHeight);return new Promise(r=>setTimeout(()=>{
const nav=document.querySelector('nav.tabs');const nb=nav&&getComputedStyle(nav).position==='fixed'?nav.getBoundingClientRect().top:innerHeight;
const c=[...document.querySelectorAll('button,a[href],input,select,summary')].filter(e=>e.offsetParent&&!e.closest('nav.tabs'));
const bad=c.filter(e=>{const r=e.getBoundingClientRect();return r.bottom>nb+1&&r.top<innerHeight&&getComputedStyle(e).position!=='fixed'&&!e.closest('[style*="position: fixed"]')});
r(bad.map(e=>(e.id||e.className||e.tagName)+' "'+(e.innerText||'').slice(0,25)+'" top '+Math.round(e.getBoundingClientRect().top)+' navtop '+Math.round(nb)))},400))}'''
def run(p,label,ctxkw,lang=None):
    b=p.chromium.launch();c=b.new_context(**ctxkw)
    init="try{localStorage.setItem('bg_toured','true')}catch(e){}"
    if lang: init+=f"try{{localStorage.setItem('bg_uilang',JSON.stringify('{lang}'))}}catch(e){{}}"
    c.add_init_script(init);pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
    pg.goto(URL);pg.wait_for_timeout(2500)
    out={}
    for t in TABS:
        pg.evaluate(f"(()=>{{const b=document.querySelector('nav.tabs button[data-v=\"{t}\"]')||document.querySelector('[data-v=\"{t}\"]');b&&b.click()}})()");pg.wait_for_timeout(900)
        pg.evaluate("scrollTo(0,0)");pg.wait_for_timeout(200)
        r=pg.evaluate(JS,t);bot=pg.evaluate(BOTTOM)
        out[t]={'issues':r['R'],'underNav':bot}
    print('=====',label,'errors',errs)
    for t,v in out.items():
        from collections import Counter
        kinds=Counter(i[0] for i in v['issues'])
        print('--',t,dict(kinds),'underNav:',v['underNav'][:3])
        seen=set()
        for i in v['issues']:
            k=(i[0],i[1] if len(i)>1 else '')
            if k in seen: continue
            seen.add(k)
            if len(seen)>25: break
            print('   ',i)
    c.close();b.close()
with sync_playwright() as p:
    d=p.devices
    cfg=sys.argv[1] if len(sys.argv)>1 else 'all'
    sets={'se':('iPhone SE',dict(**d['iPhone SE'])),
          '320':('320 touch',dict(viewport={'width':320,'height':640},is_mobile=True,has_touch=True,device_scale_factor=2)),
          'hi':('iPhone SE hindi dark',dict(**d['iPhone SE'],color_scheme='dark')),
          'land':('iPhone 13 landscape',dict(**d['iPhone 13 landscape'])),
          'lap':('laptop 1366',dict(viewport={'width':1366,'height':768}))}
    for k,(lab,kw) in sets.items():
        if cfg!='all' and k!=cfg: continue
        run(p,lab,kw,'hi' if k=='hi' else None)
