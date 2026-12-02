/* ===== Instagram link in the footers ===== */
(()=>{const IG='https://www.instagram.com/piyush_choudhary_21/';
  const leg=document.querySelector('footer.foot .kc-legal');if(leg&&!leg.querySelector('.kc-ig'))leg.insertAdjacentHTML('beforeend',` · <a class="kc-ig" href="${IG}" target="_blank" rel="noopener">Instagram</a>`);
  const kf=document.querySelector('.kc-footer .kc-gcol ul');if(kf&&!kf.querySelector('.kc-ig'))kf.insertAdjacentHTML('beforeend',`<li><a class="kc-ig" href="${IG}" target="_blank" rel="noopener">Instagram</a></li>`);
})();
/* ===== small flow fixes: fill your home city for you and put the cursor where you need it next ===== */
(()=>{
  const $=s=>document.querySelector(s);
  const home=()=>{let w={},f={};try{w=JSON.parse(localStorage.getItem('bg_wiz')||'{}')}catch(_){}try{f=JSON.parse(localStorage.getItem('bg_finder')||'{}')}catch(_){}
    return String(w.from||($('#p-from')||{}).value||f.from||'').trim()};
  const set=(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))};
  const focus=el=>{if(el&&el.offsetParent){el.focus({preventScroll:true});el.scrollIntoView({block:'center',behavior:'smooth'})}};
  /* Tickets on a place card: the "From" box gets your home city, and the cursor goes to the next empty box */
  document.addEventListener('click',e=>{if(!e.target.closest('#x-list [data-tk],.kc-guide-tk'))return;setTimeout(()=>{const f=$('#t-from'),t=$('#t-to'),d=$('#t-date');if(!f||!t)return;
    const h=home();if(!f.value.trim()&&h&&h.toLowerCase()!==t.value.trim().toLowerCase())set(f,h);
    focus(!f.value.trim()?f:!d.value?d:null)},80)});
  /* "Open plan" after adding a place: show the form where the place went, fill your home city */
  document.addEventListener('click',e=>{const b=e.target.closest('.toast button');if(!b||!/Open plan/i.test(b.textContent))return;setTimeout(()=>{const to=$('#p-to');
    if(to&&!to.offsetParent){const k=$('#m-know');if(k)k.click()}const f=$('#p-from'),h=home();if(f&&!f.value.trim()&&h)set(f,h);
    setTimeout(()=>focus(f&&!f.value.trim()?f:$('#p-days')&&!$('#p-days').value?$('#p-days'):to),250)},60)});
  /* On the way: picking a town from the list moves on, like the other boxes */
  const next={'ow-from':'#ow-to','ow-to':'#ow-go'};
  Object.keys(next).forEach(id=>{const el=document.getElementById(id);if(!el)return;el.setAttribute('enterkeyhint','next');
    el.addEventListener('input',e=>{if(e.inputType==='insertReplacementText'||e.inputType===undefined&&e.isTrusted){const dl=el.list;if(dl&&[...dl.options].some(o=>o.value===el.value))setTimeout(()=>focus($(next[id])),40)}});
    el.addEventListener('keydown',e=>{if(e.key==='Enter'&&el.value.trim()){e.preventDefault();const n=$(next[id]);if(n.tagName==='BUTTON')n.click();else focus(n)}})});
  const ow=$('#ow-from');if(ow&&!ow.value.trim()){const h=home();if(h)ow.placeholder='e.g. '+h}
})();
/* ===== dates: no picking a day that has already gone ===== */
(()=>{const d=new Date(),t=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  ['#t-date','#s-in','#p-start','#w-start'].forEach(s=>{const el=document.querySelector(s);if(!el)return;el.min=t;if(el.value&&el.value<t){el.value=t;el.dispatchEvent(new Event('change',{bubbles:true}))}});
  document.addEventListener('focusin',e=>{const el=e.target;if(el&&el.classList&&el.classList.contains('kc-cal-d'))el.min=t});
})();

/* partner links carry rel="sponsored" once partner IDs are switched on (Google's rule for paid links) */
(()=>{const A=(window.KC_CONFIG&&KC_CONFIG.aff)||{};const hosts=[A.booking&&'booking.com',A.agoda&&'agoda.com'].filter(Boolean);if(!hosts.length)return;
  const mark=r=>(r.querySelectorAll?r:document).querySelectorAll('a[href]').forEach(a=>{if(hosts.some(h=>a.hostname.endsWith(h))&&!/sponsored/.test(a.rel))a.rel=(a.rel+' sponsored').trim()});
  mark(document);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{if(n.nodeType===1)mark(n)}))).observe(document.body,{childList:true,subtree:true})})();

/* ===== buttons that did nothing when a box was empty now say what is missing ===== */
(()=>{const $=s=>document.querySelector(s),hi=()=>document.documentElement.lang==='hi';
  const say=(el,en,h)=>{if(!el)return;const lab=el.closest('label')||el;let m=lab.nextElementSibling;
    if(!m||!m.classList.contains('kc-need')){m=document.createElement('p');m.className='kc-need';m.setAttribute('role','alert');lab.after(m)}
    m.textContent=hi()?h:en;el.setAttribute('aria-invalid','true');el.focus({preventScroll:true});el.scrollIntoView({block:'center',behavior:'smooth'});
    const off=()=>{m.remove();el.removeAttribute('aria-invalid');el.removeEventListener('input',off);el.removeEventListener('change',off)};el.addEventListener('input',off);el.addEventListener('change',off)};
  const checks={
    'm-add':()=>!+$('#m-amt').value&&[$('#m-amt'),'Type how much you spent, e.g. 80','कितना खर्च हुआ, लिखें — जैसे 80'],
    'g-add':()=>!$('#g-names').value.trim()?[$('#g-names'),'First write who is in the group, e.g. Piyush, Aman','पहले ग्रुप के नाम लिखें — जैसे Piyush, Aman']
      :!$('#g-who').value?[$('#g-who'),'Pick who paid','किसने पैसे दिए, चुनें']
      :!+$('#g-amt').value&&[$('#g-amt'),'Type the amount, e.g. 600','रकम लिखें — जैसे 600'],
    'c-ask':()=>!$('#c-any').value.trim()&&[$('#c-any'),'Type a place name first, e.g. Hampi','पहले जगह का नाम लिखें — जैसे Hampi']};
  document.addEventListener('click',e=>{const b=e.target.closest('#m-add,#g-add,#c-ask');if(!b)return;const r=checks[b.id]();if(r)say(...r)},true);
  document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target&&e.target.id==='c-any'){e.preventDefault();const b=$('#c-ask');if(b)b.click()}});
  /* footer "Keyboard" link: show the shortcuts instead of doing nothing */
  document.addEventListener('click',e=>{const b=e.target.closest('[data-kcf="keys"]');if(!b)return;let p=b.parentElement.querySelector('.kc-keys');
    if(p){p.remove();b.setAttribute('aria-expanded','false');return}
    p=document.createElement('p');p.className='kc-keys';p.innerHTML=hi()?'<kbd>1</kbd>–<kbd>5</kbd> से टैब बदलें · <kbd>/</kbd> से जगह खोजें':'Press <kbd>1</kbd>–<kbd>5</kbd> to switch tabs · <kbd>/</kbd> to search places';
    b.after(p);b.setAttribute('aria-expanded','true')});
})();
