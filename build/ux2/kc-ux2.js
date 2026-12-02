
/* ===== UX round 2 (2 Dec 2026): problems real visitors hit ===== */
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const isHi=()=>document.documentElement.lang==='hi';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');

/* ---------- 1. Phone Back button: go to the last tab / close the pop-up, never leave the site ---------- */
try{
  const views=$$('[id^="v-"]').map(e=>e.id.slice(2)).filter(v=>$('nav.tabs button[data-v="'+v+'"]')||['go','stay','money','city','fun','plan','explore'].includes(v));
  const R=history.replaceState.bind(history),P=history.pushState.bind(history);
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  const first=($('nav.tabs button[aria-selected="true"]')||{dataset:{}}).dataset.v||'plan';
  let gesture=0,popping=false,skipPop=false;const yBy={};
  ['pointerdown','keydown','touchstart'].forEach(t=>addEventListener(t,()=>{gesture=Date.now()},{capture:true,passive:true}));
  addEventListener('scroll',()=>{yBy[location.hash||'#']=scrollY},{passive:true});
  const viewOf=u=>{try{const x=new URL(u,location.href);if(x.pathname!==location.pathname||x.search!==location.search)return null;const v=x.hash.slice(1);return views.includes(v)?v:null}catch(e){return null}};
  history.replaceState=function(st,t,u){
    if(!popping&&u!=null&&Date.now()-gesture<1500){const v=viewOf(u);
      if(v&&('#'+v)!==location.hash){R(Object.assign({},history.state||{},{kcY:yBy[location.hash||'#']||0}),'',location.href);return P({kcTab:v},'',u)}}
    return R(st,t,u)};
  const overlay=()=>$$('.kc-sheet,.kc-tour').find(e=>!e.classList.contains('kc-out')&&e.isConnected);
  const closeOverlay=o=>{const x=o.querySelector('.kc-x,#kc-skip');if(x)x.click();else o.remove()};
  /* a pop-up opening gets its own Back step */
  new MutationObserver(ms=>{ms.forEach(m=>{
    m.addedNodes.forEach(n=>{if(n.nodeType===1&&n.matches&&n.matches('.kc-sheet,.kc-tour')&&!(history.state&&history.state.kcOv)){R(Object.assign({},history.state||{},{kcY:scrollY}),'',location.href);P({kcOv:1,kcY:scrollY},'',location.href)}});
    m.removedNodes.forEach(n=>{if(n.nodeType===1&&n.matches&&n.matches('.kc-sheet,.kc-tour')&&history.state&&history.state.kcOv&&!overlay()){skipPop=true;history.back()}});
  })}).observe(document.body,{childList:true});
  /* the first-visit tour is already open when this runs: give it a Back step on the first tap inside it */
  {const t0=overlay();if(t0)t0.addEventListener('pointerdown',()=>{if(t0.isConnected&&!(history.state&&history.state.kcOv)){R(Object.assign({},history.state||{},{kcY:scrollY}),'',location.href);P({kcOv:1,kcY:scrollY},'',location.href)}},{once:true,capture:true})}
  addEventListener('popstate',e=>{
    if(skipPop){skipPop=false;return}
    const o=overlay();if(o){closeOverlay(o);return}
    popping=true;const y=(e.state&&e.state.kcY)||0;
    if(!location.hash&&window.bgShow)bgShow(first);
    setTimeout(()=>{popping=false;window.scrollTo(0,y)},60);
  });
}catch(e){}

/* ---------- 2. Place names: typos, nicknames and Hindi spelling ---------- */
const DEV={'अ':'a','आ':'a','इ':'i','ई':'i','उ':'u','ऊ':'u','ऋ':'ri','ए':'e','ऐ':'ai','ओ':'o','औ':'au','ऑ':'o'};
const MAT={'ा':'a','ि':'i','ी':'i','ु':'u','ू':'u','ृ':'ri','े':'e','ै':'ai','ो':'o','ौ':'au','ॉ':'o','ॅ':'e'};
const CON={'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'n','च':'ch','छ':'chh','ज':'j','झ':'jh','ञ':'n','ट':'t','ठ':'th','ड':'d','ढ':'dh','ण':'n','त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','ळ':'l','व':'v','श':'sh','ष':'sh','स':'s','ह':'h'};
const NUK={'क':'q','ख':'kh','ग':'g','ज':'z','ड':'r','ढ':'rh','फ':'f'};
const hasDev=s=>/[ऀ-ॿ]/.test(s);
function translit(word,drop){const S=[];const ch=[...word.normalize('NFC')];
  for(let i=0;i<ch.length;i++){const c=ch[i];
    if(CON[c]){let r=CON[c];if(ch[i+1]==='़'){r=NUK[c]||r;i++}S.push({c:r,v:'a',inh:true,co:''})}
    else if(c==='ऩ'){S.push({c:'n',v:'a',inh:true,co:''})}
    else if(c==='्'){if(S.length){S[S.length-1].v='';S[S.length-1].inh=false}}
    else if(MAT[c]){if(S.length){S[S.length-1].v=MAT[c];S[S.length-1].inh=false}}
    else if(DEV[c]){S.push({c:'',v:DEV[c],inh:false,co:''})}
    else if(c==='ं'||c==='ँ'){if(S.length){const nx=CON[ch[i+1]]||'';S[S.length-1].co+=/^(p|b|m)/.test(nx)?'m':'n'}}
    else if(c==='ः'){if(S.length)S[S.length-1].co+='h'}
    else if(/\s/.test(c)){S.push({c:' ',v:'',inh:false,co:''})}
  }
  if(drop){const n=S.length;if(n>1&&S[n-1].inh)S[n-1].v='';
    for(let i=n-2;i>=1;i--){const s=S[i],pv=S[i-1],nx=S[i+1];if(s.inh&&s.v&&(pv.v||pv.co)&&nx.c&&nx.c!==' '&&nx.v){s.v='';i--}}}
  return S.map(s=>s.c+s.v+s.co).join('')}
const nz=s=>String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z]/g,'').replace(/aa/g,'a').replace(/ee/g,'i').replace(/oo/g,'u').replace(/w/g,'v').replace(/ph/g,'f').replace(/(.)\1/g,'$1');
const lev=(a,b,lim)=>{const m=a.length,n=b.length;if(Math.abs(m-n)>lim)return 99;let pr=Array.from({length:n+1},(_,j)=>j);for(let i=1;i<=m;i++){const cu=[i];let mn=i;for(let j=1;j<=n;j++){cu[j]=Math.min(pr[j]+1,cu[j-1]+1,pr[j-1]+(a[i-1]===b[j-1]?0:1));if(cu[j]<mn)mn=cu[j]}if(mn>lim)return 99;pr=cu}return pr[n]};
const HAND={dilli:'Delhi',dili:'Delhi',bambai:'Mumbai',kolkata:'Kolkata',kalkata:'Kolkata',banaras:'Varanasi',kashi:'Varanasi',bengaluru:'Bengaluru',bangalor:'Bengaluru',madras:'Chennai',pondy:'Puducherry',pondi:'Puducherry',kanyakumari:'Kanyakumari',prayagraj:'Prayagraj',ilahabad:'Prayagraj',allahabad:'Prayagraj',gurgaon:'Gurugram'};
let NAMES=null;
function names(){if(NAMES)return NAMES;const seen=new Map();
  (window.bgPlaces||[]).forEach(x=>{const k=nz(x.n);if(k&&!seen.has(k))seen.set(k,x.n)});
  (window.bgPlaceNames?bgPlaceNames():[]).forEach(n=>{const k=nz(n);if(k&&!seen.has(k))seen.set(k,n)});
  NAMES=[...seen.entries()];return NAMES}
window.kcFuzzy=q=>{q=String(q||'').trim();if(!q)return[];const out=new Map();const add=(n,d)=>{if(n&&(!out.has(n)||out.get(n)>d))out.set(n,d)};
  try{(window.bgFindPlace?bgFindPlace(q):[]).forEach(r=>{if(r.sc<=1)add(r.p.n,r.sc*0.1)})}catch(e){}
  const dev=hasDev(q);const vs=dev?[...new Set([translit(q,true),translit(q,false)])]:[q];
  vs.forEach(v=>{const k=nz(v);if(!k)return;if(HAND[k])add(HAND[k],0);
    const L=k.length,lim=(L<=4?1:L<=7?2:3)+(dev?1:0);
    names().forEach(([nk,n])=>{if(L>=4&&nk.startsWith(k)){add(n,0.5+Math.min(1,(nk.length-L)/10));return}const d=lev(k,nk,lim);if(d<=lim)add(n,d)})});
  const res=[],canon=new Set();[...out.entries()].sort((a,b)=>a[1]-b[1]||a[0].length-b[0].length).forEach(([n])=>{if(res.length>=5)return;let c=n;try{const f=window.bgFindPlace?bgFindPlace(n):[];if(f[0]&&f[0].sc<=1)c=f[0].p.n}catch(e){}if(canon.has(c))return;canon.add(c);res.push(n)});return res};

/* Explore: an empty search now suggests the place you meant */
const xl=$('#x-list');
if(xl)new MutationObserver(()=>{const rx=xl.querySelector('#x-relax'),qi=$('#x-q');if(!rx||!qi||xl.querySelector('.kc-xsug'))return;const q=qi.value.trim();if(!q)return;
  const filt=($('#x-reg')&&$('#x-reg').value!=='all')||($('#x-now')&&$('#x-now').getAttribute('aria-pressed')==='true')||($('#x-cheap')&&$('#x-cheap').getAttribute('aria-pressed')==='true');
  let sug=kcFuzzy(q);if(q.split(/[\s,]+/).length>1)q.split(/[\s,]+/).forEach(w=>kcFuzzy(w).slice(0,2).forEach(s=>{if(!sug.includes(s))sug.push(s)}));
  sug=sug.filter(s=>nz(s)!==nz(q)||filt).slice(0,3);
  const exact=sug.length&&nz(sug[0])===nz(q);
  const card=rx.closest('.card')||rx.parentElement;const hi=isHi();
  card.classList.add('kc-xsug');
  card.innerHTML=exact&&filt?`<p>${hi?`“${esc(q)}” आपके चुने फ़िल्टर की वजह से छिपा है।`:`“${esc(q)}” is hidden by the filters you picked.`}</p>`
    :`<p>${hi?`“${esc(q)}” नाम की कोई जगह नहीं मिली${filt?' (इन फ़िल्टर के साथ)':''}।`:`No place called “${esc(q)}”${filt?' with these filters':''}.`}</p>`+
     (sug.length?`<p class="sub">${hi?'क्या आप ये ढूँढ रहे थे?':'Did you mean:'}</p><div class="row kc-sugrow">${sug.map(s=>`<button type="button" class="small" data-xq="${esc(s)}">${esc(s)}</button>`).join('')}</div>`
       :`<p class="sub">${hi?'स्पेलिंग देखें, या पास का कोई शहर लिखें।':'Check the spelling, or try a nearby town.'}</p>`);
  if(!filt)rx.textContent=hi?'खोज साफ़ करें':'Clear search';card.appendChild(rx);
  card.querySelectorAll('[data-xq]').forEach(b=>b.onclick=()=>{qi.value=b.dataset.xq;qi.dispatchEvent(new Event('input',{bubbles:true}))});
}).observe(xl,{childList:true});

/* ---------- 3. Planner form: grey example numbers, past dates, half days ---------- */
const today=()=>iso(new Date());
function note(html){let n=$('#kc-pnote');const err=$('#p-err');if(!html){if(n)n.remove();return}
  if(!n){n=document.createElement('p');n.id='kc-pnote';n.className='kc-pnote';n.setAttribute('role','status');if(err)err.insertAdjacentElement('afterend',n);else return}
  n.innerHTML=html}
document.addEventListener('click',e=>{if(!e.target.closest||!e.target.closest('#p-go'))return;
  const hi=isHi(),used=[];const d=$('#p-days'),b=$('#p-budget'),pp=$('#p-people'),st=$('#p-start');
  if(d){if(d.value.trim()===''&&d.placeholder){d.value=parseInt(d.placeholder)||5;used.push(hi?`${d.value} दिन`:`${d.value} days`)}else if(d.value&&+d.value>0&&+d.value!==Math.round(+d.value))d.value=Math.max(1,Math.round(+d.value))}
  if(b&&b.value.trim()===''&&b.placeholder){b.value=parseInt(String(b.placeholder).replace(/\D/g,''))||8000;used.push('₹'+(+b.value).toLocaleString('en-IN'))}
  if(pp){const v=+pp.value;if(!(v>=1))pp.value=1;else if(v!==Math.round(v))pp.value=Math.round(v)}
  let past=false;if(st&&st.value&&st.value<today()){st.value=today();past=true;st.dispatchEvent(new Event('change',{bubbles:true}))}
  const msg=[];
  if(used.length)msg.push(hi?`बॉक्स खाली थे, इसलिए ${used.join(' और ')} मान लिए। बदलना हो तो बदलकर फिर से “Make my plan” दबाएँ।`:`Those boxes were empty, so we used ${used.join(' and ')}. Change them and tap Make my plan again if you like.`);
  if(past)msg.push(hi?'शुरू होने की तारीख़ निकल चुकी थी, इसलिए प्लान आज से शुरू होता है।':'Your start date had already passed, so the plan starts today.');
  note(msg.length?'ℹ️ '+msg.map(esc).join(' '):'');
},true);
/* no past dates in any date box */
function minDates(){const t=today();['#p-start','#w-start','#t-date','#s-in'].forEach(s=>{const e=$(s);if(!e)return;e.min=t;if(!e._kcmin){e._kcmin=1;e.addEventListener('change',()=>{if(e.value&&e.value<e.min){e.value=e.min;e.dispatchEvent(new Event('input',{bubbles:true}))}})}})}
minDates();document.addEventListener('visibilitychange',()=>{if(!document.hidden)minDates()});

/* ---------- 4. Keyboards: no autocorrect on place names, capitals where they belong ---------- */
const PLACE=['#kf-from','#x-q','#wk-city','#p-from','#p-to','#w-from','#t-from','#t-to','#ow-from','#ow-to','#s-city','#c-any','#kc-vq','#sf-from','#sf-to','#ps-city'];
PLACE.forEach(s=>{const e=$(s);if(!e)return;e.setAttribute('autocorrect','off');e.setAttribute('spellcheck','false');if(!e.getAttribute('autocapitalize'))e.setAttribute('autocapitalize','words');e.setAttribute('autocomplete','off')});
['#g-names','#gr-name','#gr-mem','#em-name','#em-who'].forEach(s=>{const e=$(s);if(e){e.setAttribute('autocapitalize','words');e.setAttribute('autocorrect','off');e.setAttribute('spellcheck','false')}});
['#gr-code','#gr-upd'].forEach(s=>{const e=$(s);if(e){e.setAttribute('autocapitalize','characters');e.setAttribute('autocorrect','off');e.setAttribute('spellcheck','false')}});
const xq=$('#x-q');if(xq){xq.setAttribute('enterkeyhint','search');if(xq.type==='text')xq.setAttribute('inputmode','search')}
/* laptop: scrolling the page over a number box no longer changes the number */
document.addEventListener('wheel',e=>{const t=e.target;if(t&&t.type==='number'&&t===document.activeElement)t.blur()},{passive:true});
})();
