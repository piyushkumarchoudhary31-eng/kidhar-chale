/* ===== PREMIUM LAYER: small motion helpers ===== */
(()=>{try{
const RM=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;

/* 1. segmented controls (Pick for me / I know where, Places / Weekend / Map / States…): a pill glides to the chosen option */
function segInit(seg){if(seg.__kcseg)return;seg.__kcseg=1;
  const ind=document.createElement('span');ind.className='kc-segind';ind.setAttribute('aria-hidden','true');seg.prepend(ind);
  let first=true;
  const place=()=>{const on=seg.querySelector('button[aria-selected="true"]');if(!on||!seg.offsetParent){return}
    const sr=seg.getBoundingClientRect(),br=on.getBoundingClientRect();if(!br.width)return;
    if(first||RM())ind.style.transition='none';
    ind.style.width=br.width+'px';ind.style.height=br.height+'px';ind.style.transform=`translate(${br.left-sr.left}px,${br.top-sr.top}px)`;
    if(first||RM()){ind.offsetWidth;ind.style.transition=''}first=false;seg.classList.add('kc-segon')};
  new MutationObserver(place).observe(seg,{subtree:true,attributes:true,attributeFilter:['aria-selected']});
  new ResizeObserver(()=>{first=true;place()}).observe(seg);
  place()}
const scanSegs=()=>document.querySelectorAll('.seg[role="tablist"],.seg').forEach(segInit);

/* 2. expandable sections open and close smoothly instead of jumping */
document.addEventListener('click',e=>{
  const sum=e.target.closest('details>summary');if(!sum||RM())return;
  const d=sum.parentElement;if(d.__kcanim||!d.closest('main,#app,body'))return;
  if(e.defaultPrevented)return;
  e.preventDefault();d.__kcanim=1;
  const start=d.offsetHeight;
  if(d.open){const end=sum.offsetHeight+(parseFloat(getComputedStyle(d).borderTopWidth)||0)*2;
    const a=d.animate({height:[start+'px',end+'px']},{duration:280,easing:'cubic-bezier(.65,0,.35,1)'});d.style.overflow='hidden';
    a.onfinish=()=>{d.open=false;d.style.overflow='';d.__kcanim=0}}
  else{d.style.overflow='hidden';d.style.height=start+'px';d.open=true;
    requestAnimationFrame(()=>{d.style.height='';const end=d.offsetHeight;
      const a=d.animate({height:[start+'px',end+'px']},{duration:380,easing:'cubic-bezier(.22,1,.36,1)'});
      a.onfinish=()=>{d.style.overflow='';d.__kcanim=0}})}
},true);

/* 3. the floating Ask button tucks away while you scroll down to read, and comes back when you scroll up */
let lastY=scrollY,tick=false;
addEventListener('scroll',()=>{if(tick)return;tick=true;requestAnimationFrame(()=>{tick=false;
  const f=document.getElementById('kc-chat-fab');if(!f)return;const y=scrollY,dy=y-lastY;
  if(dy>14&&y>200)f.classList.add('kc-tuck');else if(dy<-10||y<120)f.classList.remove('kc-tuck');
  if(Math.abs(dy)>10)lastY=y})},{passive:true});

/* 4. the “premium” mark in the hero line */
function heroMark(){const k=document.querySelector('.kc-kick');if(!k||k.querySelector('.kc-prem'))return;
  const s=document.createElement('span');s.className='kc-prem';s.textContent=document.documentElement.lang==='hi'?'प्रीमियम':'Premium';k.prepend(s)}

function boot(){scanSegs();heroMark();
  let q=0;new MutationObserver(()=>{if(q)return;q=requestAnimationFrame(()=>{q=0;scanSegs();heroMark()})}).observe(document.body,{childList:true,subtree:true})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else setTimeout(boot,0);
}catch(e){console.warn('premium layer off',e)}})();
