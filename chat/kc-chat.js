/* ===== TRIP CHAT: plan a trip by typing (or saying) it like you'd tell a friend.
   English, Hindi and Hinglish. Works with no AI at all: it understands the message itself and drives the
   site's own planner. When AI is switched on (inside Claude, or the Gemini key on the backend) the plans
   come from AI through the same planner button. Ideas borrowed from Agoda's AI Assistant, Google Canvas,
   Layla, Mindtrip, ixigo TARA, MakeMyTrip Myra and Fortrip: see trust/ and the status doc. ===== */
(()=>{try{
if(window.kcChat)return;
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const inr=n=>'₹'+Math.round(+n||0).toLocaleString('en-IN');
const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const MNL=['January','February','March','April','May','June','July','August','September','October','November','December'];
const pad=n=>String(n).padStart(2,'0'),iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const today=()=>{const d=new Date();d.setHours(0,0,0,0);return d};
const addD=(d,n)=>{const x=new Date(d);x.setDate(x.getDate()+n);return x};
const PL=()=>window.bgPlaces?Object.values(window.bgPlaces):[];
const SIGHTS=()=>window.bgSights?Object.values(window.bgSights):[];
const placeObj=n=>PL().find(p=>p.n.toLowerCase()===String(n||'').toLowerCase());
const hasMonth=(p,m)=>p&&p.ms&&(p.ms.has?p.ms.has(m):Array.isArray(p.ms)&&p.ms.includes(m));
const bestTxt=p=>{const m=String(p&&p.best||'').match(/^(\d+)-(\d+)$/);return m?MN[m[1]-1]+' to '+MN[m[2]-1]:''};
const TAG={u:'💎 Underrated',m:'🏔 Mountains',b:'🏖 Beaches',s:'❄️ Snow',t:'🥾 Treks',l:'🏞 Lakes',w:'💧 Waterfalls',d:'🐪 Desert',h:'🏛 Heritage',p:'🛕 Spiritual',f:'🐅 Wildlife',r:'🛖 Remote',i:'🏝 Islands',k:'🎒 Backpacker vibe',A:'🌏 Abroad'};
const COSTTXT=['','Cheap: dorms, buses and dhabas','Medium: a mix of budget stays and some paid sights','Pricier: fewer budget beds, more paid transport'];

/* ---------- memory (like Agoda: it remembers you and the trip so far) ---------- */
const MEM=LS.get('kc_chat_mem',{});           // home, people, style, veg
let CTX=LS.get('kc_chat_ctx',{});             // the trip being talked about
let LOG=LS.get('kc_chat_log',[]);             // [{me, h}]
const saveAll=()=>{LS.set('kc_chat_mem',MEM);LS.set('kc_chat_ctx',CTX);LOG=LOG.slice(-40);LS.set('kc_chat_log',LOG)};

/* ---------- understanding a message ---------- */
const DEVNUM=s=>s.replace(/[०-९]/g,d=>'०१२३४५६७८९'.indexOf(d));
const NUMW={one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,eleven:11,twelve:12,ek:1,teen:3,char:4,chaar:4,paanch:5,panch:5,chhe:6,chhah:6,saat:7,aath:8,nau:9,das:10,'एक':1,'दो':2,'तीन':3,'चार':4,'पांच':5,'पाँच':5,'छह':6,'सात':7,'आठ':8,'नौ':9,'दस':10,couple:2,few:3};
const NUMRE='(\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|ek|do|teen|chaar|char|paanch|panch|chhe|chhah|saat|aath|nau|das|एक|दो|तीन|चार|पांच|पाँच|छह|सात|आठ|नौ|दस|a couple of|couple of|a few|few)';
const toNum=w=>{w=String(w).replace(/^a /,'').replace(/ of$/,'');return /^\d+$/.test(w)?+w:(w==='do'?2:NUMW[w]||0)};
const MONTHW=[['jan','january','janvari','जनवरी'],['feb','february','farvari','फरवरी'],['mar','march','मार्च'],['apr','april','aprail','अप्रैल'],['may','मई'],['jun','june','जून'],['jul','july','julai','जुलाई'],['aug','august','agast','अगस्त'],['sep','sept','september','सितंबर','सितम्बर'],['oct','october','aktubar','अक्टूबर'],['nov','november','navambar','नवंबर','नवम्बर'],['dec','december','disambar','दिसंबर','दिसम्बर']];
const SEASON=[[/\b(summer|garmi|garmiyon)\b|गर्मी/,5],[/\b(monsoon|barish|baarish|rain(s|y)?)\b|बारिश/,7],[/\b(winter|sardi|sardiyon|thand)\b|सर्दी|ठंड/,12]];
const VIBES=[
  ['m',/\b(mountains?|hills?|hill ?stations?|pahad|pahaad|pahadon|pahado|himalaya[ns]?)\b|पहाड़|पहाड/],['b',/\b(beach(es)?|sea|samundar|samandar|coast(al)?)\b|समुद्र|बीच/],
  ['s',/\b(snow|snowfall|barf|baraf|ice)\b|बर्फ/],['t',/\b(treks?|trekking|hikes?|hiking)\b|ट्रेक/],['l',/\b(lakes?|jheel)\b|झील/],
  ['w',/\b(waterfalls?|jharna|jharne|falls)\b|झरना/],['d',/\b(desert|registan|dunes?|sand)\b|रेगिस्तान/],['h',/\b(heritage|forts?|palaces?|history|historical|kila|qila|mahal)\b|किला|महल/],
  ['p',/\b(spiritual|temples?|mandir|pilgrimage|darshan|dham|religious|ashram|yatra|teerth|tirth)\b|मंदिर|धाम|तीर्थ/],['f',/\b(wildlife|safari|tigers?|jungle|national park)\b|जंगल/],
  ['r',/\b(remote|quiet|peaceful|shant|sukoon)\b/],['u',/\b(offbeat|off-beat|underrated|hidden|unexplored|less crowded|kam bheed|no crowd|lesser known)\b/],
  ['i',/\b(islands?|andaman|lakshadweep)\b/],['k',/\b(backpack(er|ing)?|hostel vibe|cafes?|party)\b/],['A',/\b(abroad|international|foreign|videsh|outside india)\b|विदेश/]];
const STOP=new Set(('i me my we us our you your want wanna would like to go going visit visiting see seeing plan planning trip trips tour travel travelling traveling for from in on at of the a an and or with without under within budget days day nights night '+
  'people person persons friends friend cheap cheapest best time month months how reach get what where when which is are am be can could should please help make give tell show me also only just around near nearby place places '+
  'some any good nice cool want need this that next last week weekend long total each per around about more less much many trip. hi hello hey namaste thanks thank ok okay yes no '+
  'mujhe muje mujhko hume humein humko hum mera meri mere apna se sey tak me mein mai mei ka ki ke ko aur ya bhi din dino raat jana jaana jaana hai hain he tha ghumna ghoomna ghumne ghoomne chalna chalo chal chalein kahan kaha kahaan kab kaise kitna kitne kitni kharcha kharch paise paisa rupay rupaye rupees log logo dost doston sath saath akela akele '+
  'karo kar karna do de dedo batao bata bataiye chahiye chahta chahti wala wali wale agle agla is iss us uss mahine mahina hafte hafta koi kuch acha accha achha badiya sasta sasti jagah jagah jagahein ghum aana aao '+
  'bus buses train trains flight flights hostel hostels dorm dorms hotel hotels homestay homestays camp camping veg vegetarian food solo alone couple family kids wife husband girlfriend boyfriend partner '+
  'से में का की के को और या भी दिन रात जाना है हैं मुझे हमें घूमना चलना कहाँ कहां कब कैसे कितना खर्च पैसे लोग दोस्त साथ अकेले ट्रिप यात्रा बजट करो बताओ चाहिए वाला जगह').split(/\s+/));
const lev=(a,b)=>{if(a===b)return 0;const m=a.length,n=b.length;if(!m||!n)return m||n;let p=Array.from({length:n+1},(_,j)=>j);
  for(let i=1;i<=m;i++){const c=[i];for(let j=1;j<=n;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c}return p[n]};
/* Devanagari → Latin, rough, to check a Hindi word really spells a place */
const DV={'अ':'a','आ':'a','इ':'i','ई':'i','उ':'u','ऊ':'u','ए':'e','ऐ':'ai','ओ':'o','औ':'au','ऋ':'ri'},DM={'ा':'a','ि':'i','ी':'i','ु':'u','ू':'u','े':'e','ै':'ai','ो':'o','ौ':'au','ृ':'ri','ॉ':'o'},
  DC={'क':'k','ख':'kh','ग':'g','घ':'gh','च':'ch','छ':'chh','ज':'j','झ':'jh','ट':'t','ठ':'th','ड':'d','ढ':'dh','ण':'n','त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','व':'v','श':'sh','ष':'sh','स':'s','ह':'h'};
function dev2lat(w,schwa){let o='';const c=[...w.normalize('NFC')];for(let i=0;i<c.length;i++){const x=c[i];
  if(DC[x]){o+=DC[x];const n=c[i+1];if(n==='़'){i++;continue}if(DM[n]||n==='्')continue;if(schwa&&i<c.length-1)o+='a'}
  else if(DM[x])o+=DM[x];else if(DV[x])o+=DV[x];else if(x==='ं'||x==='ँ')o+='n';else if(x==='़'){}else if(x!=='्')o+=x}return o}
const NICK={dilli:'Delhi',dilhi:'Delhi',banaras:'Varanasi',benaras:'Varanasi',banaras:'Varanasi',calcutta:'Kolkata',madras:'Chennai'};
const MAINOF={'Ladakh':'Leh','Jammu & Kashmir':'Srinagar','Himachal Pradesh':'Manali','Uttarakhand':'Rishikesh','Rajasthan':'Jaipur','Kerala':'Munnar','Sikkim':'Gangtok','Meghalaya':'Shillong'};
let NAMEIX=null;
function nameIx(){if(NAMEIX)return NAMEIX;NAMEIX=new Map();PL().forEach(p=>{NAMEIX.set(p.n.toLowerCase(),p.n);
  const short=p.n.toLowerCase().replace(/\s*\(.*\)$/,'');if(!NAMEIX.has(short))NAMEIX.set(short,p.n)});return NAMEIX}
const STATES=()=>{const out=new Map();Object.values(window.bgST||{}).forEach(([n])=>out.set(n.toLowerCase(),n));
  PL().forEach(p=>{if(p.state&&!out.has(p.state.toLowerCase()))out.set(p.state.toLowerCase(),p.state)});
  [['himachal','Himachal Pradesh'],['uttarakhand','Uttarakhand'],['kashmir','Jammu & Kashmir'],['j&k','Jammu & Kashmir'],['jammu kashmir','Jammu & Kashmir'],['up','Uttar Pradesh'],['mp','Madhya Pradesh'],['tamilnadu','Tamil Nadu'],['tn','Tamil Nadu'],['wb','West Bengal'],['bengal','West Bengal'],['ladakh','Ladakh']].forEach(([a,b])=>{if([...out.values()].includes(b))out.set(a,b)});
  return out};
const REGION={'south india':'S','north india':'N','northeast':'NE','north east':'NE','seven sisters':'NE','west india':'W','east india':'E','central india':'C'};

function findPlaces(text){
  const raw=DEVNUM(text).replace(/[“”"’‘]/g,"'");
  const toks=[];raw.replace(/[\p{L}\p{M}\p{N}&'.-]+/gu,(w,i)=>{toks.push({w:w.toLowerCase().replace(/^[.'-]+|[.'-]+$/g,''),i});return w});
  const ix=nameIx(),found=[],used=new Set();
  for(let n=4;n>=1;n--)for(let s=0;s+n<=toks.length;s++){
    if([...Array(n).keys()].some(k=>used.has(s+k)))continue;
    const ph=toks.slice(s,s+n).map(t=>t.w).join(' ');if(!ph)continue;
    let hit=ix.get(ph);
    if(/^\d/.test(ph))continue;
    if(!hit&&n===1&&NICK[ph])hit=NICK[ph];
    if(!hit&&n<=3&&ph.length>=3&&!(n===1&&STOP.has(ph))&&window.bgFindPlace){const f=(window.bgFindPlace(ph)||[]).find(x=>x.p&&(x.p.k===ph||(x.via&&x.via.toLowerCase()===ph)));if(f)hit=f.p.n}
    if(!hit&&n===1&&!STOP.has(ph)&&window.kcFuzzy){
      if(/[ऀ-ॿ]/.test(ph)){const f=(window.kcFuzzy(ph)||[])[0];if(f){const g=f.toLowerCase().replace(/[^a-z]/g,''),d=Math.min(lev(dev2lat(ph,false),g),lev(dev2lat(ph,true),g));if(d<=Math.max(1,Math.floor(g.length/4)))hit=f}}
      else if(ph.length>=5){const f=(window.kcFuzzy(ph)||[])[0];if(f){const d=lev(ph,f.toLowerCase());if(d<=(ph.length>=9?2:1))hit=f}}}
    if(hit&&placeObj(hit)){found.push({n:placeObj(hit).n,t:s,end:s+n-1});for(let k=0;k<n;k++)used.add(s+k)}}
  found.sort((a,b)=>a.t-b.t);
  return {found,toks}}

function parse(text){
  const t0=String(text||'').trim(),t=DEVNUM(t0.toLowerCase()).replace(/[’‘]/g,"'");
  const o={raw:t0,places:[],types:[],edit:{}};
  o.hinglish=/[ऀ-ॿ]/.test(t0)||(t.match(/\b(se|hai|din|jana|kahan|kaha|chalna|mujhe|ghumna|ghoomna|kitna|karo|batao|mein|aur|hum|kab|kaise|chahiye|sasta|wala)\b/g)||[]).length>=2;
  /* days */
  let m=null;
  const rg=t.match(/\b(\d{1,2})\s*(?:-|to|se)\s*(\d{1,2})\s*(days?|din|nights?)\b/);if(rg){let d=+rg[2];if(/night/.test(rg[3]))d+=1;if(d>=1&&d<=30)o.days=d}
  if(!o.days)for(const x of t.matchAll(new RegExp(NUMRE+'\\s*(days?|din|dino|dinon|nights?|raat)\\b|'+NUMRE+'\\s*(दिन|रात)','gu'))){const w=x[1]||x[3],u=x[2]||x[4];let d=toNum(w);if(/night|raat|रात/.test(u))d+=1;if(d>=1&&d<=30){o.days=d;m=x;break}}
  if(o.days){}
  else if(/\blong weekend\b/.test(t))o.days=3;
  else if(/\bweekend\b|वीकेंड/.test(t))o.days=2;
  else if(/\b(a|one|ek|1)\s*(week|hafta|hafte)\b|\bweek long\b/.test(t))o.days=7;
  else if(/\b(two|do|2)\s*(weeks|hafte)\b/.test(t))o.days=12;
  /* people */
  m=t.match(new RegExp(NUMRE+'\\s*(people|persons?|pax|log|logo|logon|dost|friends|members|of us|jan|bande|travell?ers|लोग|दोस्त)\\b','u'));
  if(m)o.people=Math.max(1,toNum(m[1]));
  const wf=t.match(/\bwith\s+(\d+|two|three|four|five|do|teen|chaar)\s+(friends|dost)/);if(wf)o.people=toNum(wf[1])+1;
  if(!o.people){if(/\b(solo|alone|akela|akeli|akele|by myself|single)\b|अकेले|अकेला/.test(t))o.people=1;
    else if(/\b(couple|hum do|wife|husband|girlfriend|boyfriend|gf|bf|partner|honeymoon|me and my (friend|wife|husband|gf|bf|brother|sister))\b/.test(t))o.people=2;
    else if(/\bfamily\b|परिवार/.test(t))o.people=4}
  /* budget */
  const BUD=[/(?:₹|\brs\.?|\binr)\s*(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|hazar|hazaar|hajar|lakh|lac)?\b/,
    /\b(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|hazar|hazaar|hajar|lakh|lac)\b/,/(\d[\d,]*(?:\.\d+)?)\s*(हजार|हज़ार|लाख)/,
    /\b(\d[\d,]{2,})\s*(?:rs|rupees?|rupaye|rupay|\/-|inr)\b/,/(\d[\d,]{2,})\s*(?:रुपये|रुपए)/,
    /\b(?:budget|under|within|max|upto|up to|below|less than|bajat)\s*(?:of|is|hai|:|-)?\s*(?:₹|rs\.?)?\s*(\d[\d,]*(?:\.\d+)?)\s*(k)?\b/,
    /\b(\d{3,6})\s*(?:me|mein|mai|tak|ke andar|tak ka|ka budget|budget)\b/,/(\d{3,6})\s*(?:में|तक)/];
  for(const r of BUD){const b=t.match(r);if(!b)continue;let v=parseFloat(b[1].replace(/,/g,''));const u=b[2]||'';
    if(/^(k|thousand|hazar|hazaar|hajar|हजार|हज़ार)$/.test(u))v*=1000;else if(/^(lakh|lac|लाख)$/.test(u))v*=100000;
    if(v>=300&&v<=2000000){o.budget=Math.round(v);break}}
  if(!o.budget){for(const x of t.matchAll(/(?:^|[^\d.,])(\d{1,3}(?:,\d{2,3})+|\d{3,6})(?!\d|,\d)(?!\s*(?:days?|din|nights?|raat|people|log|persons?|friends|km|am|pm|h\b|hrs?|hours?|th|st|nd|rd))/g)){const v=+x[1].replace(/,/g,'');if(v>=500&&!(v>=2025&&v<=2032)){o.budget=v;break}}}
  if(o.budget&&/\b(total|overall|sab milake|sab mila ke|for all|altogether|combined)\b/.test(t)&&(o.people||MEM.people||1)>1)o.budget=Math.round(o.budget/(o.people||MEM.people));
  /* when */
  const td=today();let start=null,month=null;
  if(/\b(tomorrow|kal)\b|कल/.test(t))start=addD(td,1);
  else if(/\b(parso|day after tomorrow)\b|परसों/.test(t))start=addD(td,2);
  else if(/\bnext weekend\b|\bagle weekend\b/.test(t))start=addD(td,((6-td.getDay()+7)%7||7)+7);
  else if(/\b(this|is) weekend\b|\bweekend\b/.test(t)&&o.days&&o.days<=3)start=addD(td,(6-td.getDay()+7)%7||(td.getDay()===6?0:7));
  const mIdx=w=>MONTHW.findIndex(L=>L.includes(w));
  if(!start)for(const dm of [...t.matchAll(/(?:^|[^\d])(\d{1,2})(?:st|nd|rd|th)?\s*(?:of\s*)?([a-z]{3,9}|[ऀ-ॿ]+)/g),...t.matchAll(/\b([a-z]{3,9})\s*(\d{1,2})(?:st|nd|rd|th)?(?!\d)/g)]){let d,mi;if(/^\d/.test(dm[1])){d=+dm[1];mi=mIdx(dm[2])}else{mi=mIdx(dm[1]);d=+dm[2]}
    if(mi>=0&&d>=1&&d<=31){let y=td.getFullYear();let x=new Date(y,mi,d);if(x<td)x=new Date(y+1,mi,d);start=x;break}}
  const dn=t.match(/\b(\d{1,2})[\/.-](\d{1,2})(?:[\/.-](\d{2,4}))?\b/);
  if(!start&&dn&&+dn[2]<=12&&+dn[1]<=31&&!/\d{3,}/.test(dn[0].split(/[\/.-]/)[0])){let y=dn[3]?(+dn[3]<100?2000+ +dn[3]:+dn[3]):td.getFullYear();let x=new Date(y,+dn[2]-1,+dn[1]);if(x<td&&!dn[3])x=new Date(y+1,+dn[2]-1,+dn[1]);if(x>=td)start=x}
  if(!start){for(let i=0;i<12;i++){const L=MONTHW[i];for(const w of L){if(w==='may'){if(/\b(in|me|mein|this|next|of)\s+may\b|\bmay\s+(me|mein|month|mahine)\b/.test(t)){month=i+1;break}continue}
      const re=/[ऀ-ॿ]/.test(w)?new RegExp(w):new RegExp('\\b'+w+'\\b');if(re.test(t)){month=i+1;break}}if(month)break}
    if(!month)for(const [re,mm] of SEASON)if(re.test(t)){month=mm;break}
    if(!month&&/\b(next month|agle mahine|agla mahina)\b|अगले महीने/.test(t))month=(td.getMonth()+1)%12+1;
    if(month){let y=td.getFullYear();let x=new Date(y,month-1,1);if(month-1===td.getMonth())x=addD(td,7);else if(x<td)x=new Date(y+1,month-1,1);start=x}}
  if(start){o.start=iso(start);o.month=start.getMonth()+1}
  /* what kind of place */
  VIBES.forEach(([k,re])=>{if(re.test(t))o.types.push(k)});
  /* how to travel and sleep */
  if(/\b(cheap|cheapest|sasta|sasti|saste|kam (paise|budget|kharch|kharcha)|low budget|tight budget|budget trip|backpack)/.test(t))o.style='tight';
  if(/\b(comfortable|comfort|aaram|aram se rehna|ac\b|a\.c\.|luxury|premium|good hotel)/.test(t))o.style='comfy';
  const mv=[];if(/\b(only|sirf|by|bus se|via) ?bus(es)?\b|\bbus (only|se|me|mein)\b/.test(t))mv.push('gbus','sbus');
  if(/\b(only|sirf|by) ?trains?\b|\btrain (only|se|me|mein)\b/.test(t))mv.push('train');
  if(/\b(volvo|sleeper bus|ac bus)\b/.test(t))mv.push('sbus');if(/\b(flight|fly|flying|plane)\b/.test(t)&&!/\bno flight/.test(t))mv.push('flight');
  if(/\b(bike|scooty|scooter|motorcycle)\b/.test(t))mv.push('scooter');
  if(mv.length)o.move=[...new Set(mv)];
  if(/\bno trains?\b|train nahi|\bwithout train/.test(t))o.noTrain=true;
  if(/\b(no (night|overnight)|not (at )?night|raat ko (travel|safar|journey) nahi|day ?time only|din me hi)\b/.test(t))o.night=false;
  else if(/\b(overnight|night (bus|train|journey)|raat ka safar)\b/.test(t))o.night=true;
  const sl=[];if(/\b(dorm|dorms|hostel|hostels)\b/.test(t))sl.push('dorm');if(/\bhomestays?\b/.test(t))sl.push('home');
  if(/\b(dharamshala|dharmshala|ashram|gurudwara|sarai)\b/.test(t)&&!/\b(dharamshala|dharmshala)\b.*(trip|jana|visit|days|din)/.test(t))sl.push('dharam');
  if(/\bhotels?\b/.test(t))sl.push('hotel');if(/\b(camp|camping|tents?)\b/.test(t))sl.push('camp');if(/\bprivate room\b/.test(t))sl.push('priv');
  if(sl.length)o.sleep=sl;
  if(/\b(veg|vegetarian|shakahari|jain food|no non-?veg|pure veg)\b|शाकाहारी/.test(t))o.veg=true;
  /* places, start city, states */
  const {found,toks}=findPlaces(t0);
  const before=i=>i>0?toks[i-1].w:'',after=i=>i+1<toks.length?toks[i+1].w:'';
  let from=null;
  found.forEach(f=>{const b=before(f.t),a=after(f.end),b2=f.t>1?toks[f.t-2].w+' '+b:b;
    if(/^(from|frm|starting|start|leaving)$/.test(b)||/^(se|sey|से|say)$/.test(a)&&!/^(se|sey)$/.test(after(f.end+1)||'')||/(live in|living in|stay in|i'?m in|i am in|based in|rehta|rehti|hoon|hu)$/.test(b2)||/^(me|mein|mai)$/.test(a)&&/^(rehta|rehti|hu|hoon|hun)$/.test(after(f.end+1)))f.from=true});
  const fx=found.find(f=>f.from);
  if(fx)from=fx.n;
  else if(found.length>=2){const a=found[0],b=found[1];const between=toks.slice(a.end+1,b.t).map(x=>x.w).join(' ');if(/^(to|->|→|-|till|tak)$/.test(between)||(between===''&&!CTX.from&&!MEM.home))from=a.n}
  o.places=found.filter(f=>f.n!==from).map(f=>f.n).filter((n,i,A)=>A.indexOf(n)===i);
  if(from)o.from=from;
  if(!o.places.length){const S=STATES();for(const [k,v] of [...S.entries()].sort((a,b)=>b[0].length-a[0].length)){const re=new RegExp('(^|[^\\p{L}])'+k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'($|[^\\p{L}])','u');if(k.length>=3&&re.test(t)&&!found.some(f=>f.n.toLowerCase()===k)){o.state=v;break}}
    if(!o.state)for(const [k,v] of Object.entries(REGION))if(t.includes(k)){o.region=v;break}}
  /* questions about a place */
  if(/\b(best time|when (to|should i) (go|visit)|which month|kab (jaye|jayein|jaun|jana|jaana|jaa)|season)\b|कब जाएं|कब जाना/.test(t))o.ask='when';
  else if(/\b(how (to|do i|can i) (reach|get|go)|kaise (pahunch|pahuch|jaye|jaaye|jaun|jayein|jana)|route to|nearest (station|airport))\b|कैसे पहुंचे|कैसे जाएं/.test(t))o.ask='reach';
  else if(/\b(what to (see|do)|things to do|kya (dekh|dekhe|dekhna|karein|kare)|ghumne ki jagah|places to (visit|see)|sights?|tourist places|famous)\b|घूमने की जगह|क्या देखें/.test(t))o.ask='see';
  else if(/\b(how much|kitna (kharcha|lagega|paisa|budget)|cost of|expensive|mehenga)\b|कितना खर्च/.test(t)&&!o.days&&!o.budget)o.ask='cost';
  else if(/\b(is it safe|safe for|safety)\b/.test(t))o.ask='safe';
  /* changes to the plan we already have */
  const E=o.edit;
  if(/\b(cheaper|make it cheap|sasta karo|aur sasta|kam (karo|kar do)|reduce (the )?(cost|budget)|budget kam|save money|bachat|less expensive)\b/.test(t))E.cheaper=true;
  if(/\b(more comfortable|comfortable banao|aaram (se|wala)|better (stay|hotel)s?|upgrade)\b/.test(t))E.comfier=true;
  const more=t.match(new RegExp('(?:add|ek|1|one|'+NUMRE.slice(1,-1)+')?\\s*(?:more|aur|extra)\\s*(days?|din)\\b'))||t.match(/\b(days?|din) (badhao|badha do|aur|zyada|extra)\b|\blonger\b|\bextend\b/);
  if(more){delete o.days;E.addDays=Math.max(1,toNum((more[0].match(/\d+|one|two|three|ek|do|teen/)||['1'])[0])||1)}
  if(/\b(one|1|ek)?\s*(day|din) (kam|less)\b|\b(shorter|remove a day|less days|kam din|cut a day)\b/.test(t)){E.lessDays=1;delete o.days}
  if(/\b(relax|relaxed|slower|slow down|aaram se|less rush|kam bhaag|too (rushed|hectic|tiring))\b/.test(t))E.relax=true;
  if(/\b(best order|route check|check (my )?route|cheaper order|reorder|sahi order)\b/.test(t))E.order=true;
  if(/\b(new trip|start over|naya trip|nayi trip|reset|clear chat|kuch aur)\b/.test(t))E.reset=true;
  if(/\b(share|whatsapp|send to (my )?friends?)\b/.test(t))E.share=true;
  if(/\b(show (me )?(the )?(full )?plan|open plan|see plan|plan dikhao|full plan)\b/.test(t))E.show=true;
  if(/\b(ideas?|suggest|suggestions?|recommend|where should i go|kahan (jaun|jaye|jayein|chalein)|kidhar chale|kuch batao|surprise me)\b/.test(t))o.wantIdeas=true;
  const addW=/\b(add|include|also|bhi|plus)\b/.test(t),rmW=t.match(/\b(remove|skip|drop|hata|hatao|without|chhod|chod|no|not|nahi|mat)\b/),swapW=/\b(instead|ki jagah|replace|swap|badle)\b/.test(t);
  if(o.places.length&&addW&&!swapW)E.addPlaces=o.places.slice();
  if(o.places.length&&rmW){const r=[];found.forEach(f=>{const near=toks.slice(Math.max(0,f.t-2),f.end+3).map(x=>x.w).join(' ');if(/\b(remove|skip|drop|hata|hatao|without|chhod|chod|no|nahi|mat)\b/.test(near))r.push(f.n)});if(r.length)E.removePlaces=r}
  if(o.places.length&&swapW)E.swap=o.places.slice();
  return o}

/* ---------- the trip context, filled across messages ---------- */
const blankCtx=()=>({from:MEM.home||'',fromMem:!!MEM.home,places:[],days:0,budget:0,people:0,start:'',month:0,types:[],style:MEM.style||'',move:null,sleep:null,night:null,veg:!!MEM.veg,state:'',region:'',planned:false,asked:''});
if(!CTX||typeof CTX!=='object'||!('places' in CTX))CTX=blankCtx();
function merge(o){
  const c=CTX,E=o.edit;
  if(E.reset){CTX=blankCtx();return}
  if(o.from){c.from=o.from;c.fromMem=false}
  if(c.planned&&o.places.length){
    if(E.swap&&c.places.length){const nw=E.swap.filter(p=>!c.places.includes(p)),old=E.swap.filter(p=>c.places.includes(p));
      if(nw.length&&old.length)c.places=c.places.map(p=>p===old[0]?nw[0]:p);else if(nw.length)c.places=[...c.places.slice(0,-1),nw[0]]}
    else if(E.removePlaces)c.places=c.places.filter(p=>!E.removePlaces.includes(p));
    else if(E.addPlaces)c.places=[...c.places,...E.addPlaces.filter(p=>!c.places.includes(p))];
    else c.places=o.places;
  }else if(E.removePlaces&&c.places.length)c.places=c.places.filter(p=>!E.removePlaces.includes(p));
  else if(o.places.length)c.places=o.places;
  if(o.places.length){c.orderChecked=false;c.planned=c.planned&&!!(E.addPlaces||E.removePlaces||E.swap)}
  if(o.places.length||o.state||o.region){if(o.state)c.state=o.state;if(o.region)c.region=o.region;if(o.places.length){c.state='';c.region=''}}
  if(o.days)c.days=Math.min(12,o.days);
  if(o.budget)c.budget=o.budget;if(o.people)c.people=o.people;
  if(o.start){c.start=o.start;c.month=o.month}
  if(o.types.length)c.types=o.types;
  if(o.style)c.style=o.style;if(o.move)c.move=o.move;if(o.sleep)c.sleep=o.sleep;if(o.night!=null)c.night=o.night;if(o.veg)c.veg=true;
  if(o.noTrain)c.move=(c.move||['gbus','sbus','jeep']).filter(k=>!/train/.test(k));
  if(E.addDays&&c.days)c.days=Math.min(12,c.days+E.addDays);
  if(E.lessDays&&c.days>1)c.days-=1;
  if(E.relax&&c.days&&c.days<12)c.days+=1;
  if(E.cheaper){c.style='tight';c.move=null;c.sleep=null;c.night=true}
  if(E.comfier){c.style='comfy';c.move=null;c.sleep=null}
  if(o.from)MEM.home=MEM.home||o.from;if(o.people)MEM.people=o.people;if(o.veg)MEM.veg=true;if(o.style)MEM.style=o.style;
}

/* ---------- UI ---------- */
let box=null,busy=false,aiOn=false;
const L=(en,hi)=>(CTX.hi&&hi)?hi:en;
function chipsHTML(list){return list.length?`<div class="kcc-chips">${list.map(([label,say])=>`<button type="button" class="kcc-chip" data-say="${esc(say||label)}">${esc(label)}</button>`).join('')}</div>`:''}
function bot(html,chips){LOG.push({me:false,h:html});saveAll();if(box)render();setChips(chips||[])}
function me(text){LOG.push({me:true,h:esc(text)});saveAll();if(box)render()}
let CHIPS=[];function setChips(c){CHIPS=c;if(!box)return;const el=box.querySelector('.kcc-sugg');el.innerHTML=chipsHTML(c);wireChips(el)}
function wireChips(el){el.querySelectorAll('[data-say]').forEach(b=>b.onclick=()=>send(b.dataset.say));
  el.querySelectorAll('[data-act]').forEach(b=>b.onclick=()=>act(b.dataset.act,b.dataset.v))}
let SHOWN=-1;function render(){const lg=box.querySelector('.kcc-log');const first=SHOWN<0;
  lg.innerHTML=(LOG.length?'':intro())+LOG.map((m,i)=>`<div class="kcc-msg ${m.me?'me':'bot'}${!m.me&&/^<div class="kcc-card/.test(m.h)&&m.h.lastIndexOf('<div class="kcc-card')===0?' bare':''}${(first?i>=LOG.length-1:i>=SHOWN)?' kcc-new':''}">${m.h}</div>`).join('')+(busy?`<div class="kcc-msg bot kcc-typing kcc-new" aria-label="Working"><i></i><i></i><i></i></div>`:'');
  SHOWN=LOG.length;wireChips(lg);requestAnimationFrame(()=>{lg.scrollTo({top:lg.scrollHeight,behavior:first||matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})})}
const STARTERS=()=>[['🏜 Jodhpur se 3 din, ₹5,000','Jodhpur se Jaisalmer 3 din 5000 me'],['🏔 Himachal, 5 days in March','Himachal 5 days in March from Delhi under 8000'],['🎒 Weekend from Delhi under ₹4,000','Weekend trip from Delhi under 4000'],['💎 Offbeat places in December','Offbeat places in December from Mumbai, 4 days, 10k'],['📅 Best time to visit Ladakh?','Best time to visit Leh?'],['🛕 What to see in Varanasi?','What to see in Varanasi?']];
function intro(){return `<div class="kcc-msg bot kcc-intro"><b>Namaste! Tell me your trip the way you'd tell a friend.</b><br>Where you're starting, where you want to go (or what kind of place), how many days and your budget. English, Hindi or Hinglish all work.<p class="kcc-eg">For example: <i>“Jodhpur se 3 din ka trip, 5000 me, pahad”</i> or paste a reel caption with places in it.</p></div>`}
function open(prefill,autosend){
  if(box){if(prefill)send(prefill);return}
  box=document.createElement('div');box.className='kc-sheet kcc';box.id='kc-chat';box.setAttribute('role','dialog');box.setAttribute('aria-modal','false');box.setAttribute('aria-label','Trip chat');
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  box.innerHTML=`<div class="kcc-head"><div><b>💬 Trip Chat</b><span class="kcc-badge" id="kcc-badge">${aiOn?'✨ AI plans on':'Smart planner'}</span></div><div class="kcc-hbtn"><button type="button" class="small ghost" id="kcc-new" title="Start a new chat">New chat</button><button type="button" class="kc-x small ghost" aria-label="Close trip chat">✕</button></div></div>
  <div class="kcc-log" aria-live="polite"></div><div class="kcc-sugg"></div>
  <form class="kcc-in" autocomplete="off"><textarea id="kcc-text" rows="1" placeholder="Type your trip…" enterkeyhint="send" aria-label="Message"></textarea>${SR?'<button type="button" class="kcc-mic" id="kcc-mic" aria-label="Speak your trip" title="Speak (English or Hindi)">🎤</button>':''}<button class="primary kcc-send" type="submit" aria-label="Send">➤</button></form>
  <p class="kcc-note">Prices are estimates from <a href="how-costs-work.html">our cost rules</a>. Check before you book.</p>`;
  document.body.appendChild(box);document.body.classList.add('kcc-open');
  box.querySelector('.kc-x').onclick=close;
  box.querySelector('#kcc-new').onclick=()=>{LOG=[];CTX=blankCtx();saveAll();render();setChips(STARTERS())};
  const ta=box.querySelector('#kcc-text');
  const grow=()=>{ta.style.height='auto';ta.style.height=Math.min(120,ta.scrollHeight)+'px'};ta.addEventListener('input',grow);
  ta.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();box.querySelector('form').requestSubmit()}if(e.key==='Escape')close()});
  box.querySelector('form').onsubmit=e=>{e.preventDefault();const v=ta.value.trim();if(!v||busy)return;ta.value='';grow();send(v)};
  if(SR){const mic=box.querySelector('#kcc-mic');let rec=null;
    mic.onclick=()=>{if(rec){rec.stop();return}
      try{rec=new SR();rec.lang=(document.documentElement.lang==='hi'||CTX.hi)?'hi-IN':'en-IN';rec.interimResults=true;rec.maxAlternatives=1;
        mic.classList.add('on');mic.setAttribute('aria-label','Stop listening');
        rec.onresult=ev=>{let s='';for(const r of ev.results)s+=r[0].transcript;ta.value=s;grow();if(ev.results[ev.results.length-1].isFinal){}};
        rec.onerror=ev=>{if(/not-allowed|service-not-allowed/.test(ev.error)){mic.remove();bot('The microphone is blocked here, so please type instead.')}};
        rec.onend=()=>{mic.classList.remove('on');mic.setAttribute('aria-label','Speak your trip');rec=null;if(ta.value.trim()&&!busy){const v=ta.value.trim();ta.value='';grow();send(v)}};
        rec.start()}catch(e){mic.remove()}}}
  render();setChips(LOG.length?nextChips():STARTERS());
  if(LOG.length&&CTX.planned&&!prefill)bot(`Welcome back! We were planning <b>${esc(routeTxt())}</b>. Carry on, or start a new chat.`,[['Show the plan','show plan'],['🆕 New trip','new trip']]);
  if(prefill)send(prefill);
  else if(matchMedia('(pointer:fine)').matches)ta.focus();
  if(window.kcTrack)try{kcTrack('chat_open')}catch(e){}
}
function close(){if(!box)return;const b=box;box=null;SHOWN=-1;document.body.classList.remove('kcc-open');b.classList.add('kcc-out');setTimeout(()=>b.remove(),matchMedia('(prefers-reduced-motion:reduce)').matches?0:260)}

/* ---------- conversation ---------- */
const routeTxt=()=>[CTX.from,...CTX.places].filter(Boolean).join(' → ')+(CTX.days?` · ${CTX.days} day${CTX.days>1?'s':''}`:'');
function nextChips(){if(CTX.planned)return planChips();return STARTERS().slice(0,4)}
function planChips(){const c=[['💸 Make it cheaper','make it cheaper'],['➕ Add a day','add one more day'],['🐢 More relaxed','more relaxed'],['📤 Share on WhatsApp','share']];
  if(CTX.places.length>=2)c.splice(3,0,['🔁 Best route order','best order']);c.push(['🆕 New trip','new trip']);return c}

async function send(text){
  if(busy)return;if(!box){open(text);return}
  me(text);const o=parse(text);if(/\p{L}{3,}/u.test(text))CTX.hi=o.hinglish;
  /* pasted text with many places (Mindtrip's “Start anywhere”) */
  if(text.length>140&&o.places.length>=2&&!o.days){merge(Object.assign({},o,{edit:{}}));saveAll();
    return bot(`I found ${o.places.length} places in what you pasted: <b>${o.places.map(esc).join(', ')}</b>.`+(CTX.from?'':' Where will you start from?'),
      CTX.from?[[`Plan ${Math.min(12,o.places.length*2)} days with these`,`${Math.min(12,o.places.length*2)} days`],['Only the first 3',`only ${o.places.slice(0,3).join(', ')}`]]:fromChips())}
  const E=o.edit;
  if(E.show&&CTX.planned){showPlan();return bot('Here is the full plan. You can keep chatting to change it.',planChips())}
  if(E.share&&CTX.planned)return share();
  if(E.order&&CTX.planned&&CTX.places.length>=2){const r=bestOrder(true);if(r)return;return bot('Your stops are already in the cheapest order I can find. 👍',planChips())}
  /* a question about a place */
  if(o.ask&&!o.places.length&&o.state){const mp=MAINOF[o.state]||(PL().find(p=>p.state===o.state)||{}).n;if(mp)o.places=[mp]}
  if(o.ask&&o.places.length&&!o.days&&!o.budget&&!E.addPlaces){return answerPlace(o.places[0],o.ask)}
  merge(o);saveAll();
  if(E.reset){LOG=[{me:true,h:esc(text)}];CTX.asked='to';saveAll();render();return bot(L('Okay, fresh start! Where do you want to go?','Theek hai, naya trip! Kahan chalna hai?')+(CTX.from?L(` (Starting from <b>${esc(CTX.from)}</b>.)`,` (<b>${esc(CTX.from)}</b> se.)`):''),CTX.from?[...nearChips(CTX.from),['💡 Suggest places for me','suggest places']]:STARTERS())}
  /* nothing understood */
  if(!o.places.length&&!o.state&&!o.region&&!o.days&&!o.budget&&!o.types.length&&!o.from&&!o.people&&!o.start&&!Object.keys(E).length&&!o.wantIdeas&&!o.style&&!o.move&&!o.sleep){
    const ai=await aiAnswer(text);if(ai)return;
    return bot(L(`Sorry, I didn't get that. I can plan a trip, suggest places, change your plan or tell you about a place.`,`Maaf kijiye, samajh nahi aaya. Main trip plan kar sakta hoon, jagah suggest kar sakta hoon, ya kisi jagah ke baare mein bata sakta hoon.`)+`<p class="kcc-eg">Try: <i>“Delhi se Rishikesh 3 din 4000”</i> or <i>“best time for Spiti”</i>.</p>`,STARTERS().slice(0,4))}
  return step()}

/* nearby places worth a trip from a city, for “where to?” buttons */
function nearChips(city){const oc=window.bgCoordsExact&&window.bgCoordsExact(city);if(!oc)return[];const m=new Date().getMonth()+1;
  const km=(a,b)=>{const r=v=>v*Math.PI/180,q=Math.sin(r(b.la-a.la)/2)**2+Math.cos(r(a.la))*Math.cos(r(b.la))*Math.sin(r(b.lo-a.lo)/2)**2;return 12742*Math.asin(Math.sqrt(q))};
  return PL().filter(p=>p.reg&&p.reg[0]!=='X'&&p.n.toLowerCase()!==city.toLowerCase()&&hasMonth(p,m)).map(p=>{const c=window.bgCoordsExact(p.n);return c?{p,d:km(oc,c)}:null})
    .filter(x=>x&&x.d>=60&&x.d<=450).sort((a,b)=>(a.p.cost-b.p.cost)||(a.d-b.d)).slice(0,24).sort((a,b)=>a.d-b.d).filter((x,i)=>i%2===0).slice(0,4).map(x=>[`📍 ${x.p.n}`,`to ${x.p.n}`])}
function askWhere(){const c=CTX;c.asked='to';saveAll();
  return bot(L(`You're starting from <b>${esc(c.from)}</b>. Where do you want to go from there?`,`<b>${esc(c.from)}</b> se shuru. Wahan se kahan jaana hai?`),[...nearChips(c.from),['💡 Suggest places for me','suggest places']])}
function fromChips(){return ['Delhi','Mumbai','Jaipur','Jodhpur','Bengaluru','Kolkata'].map(c=>[c,'from '+c])}
async function step(){
  const c=CTX;
  /* the start city can't also be the destination */
  const same=c.from&&c.places.find(p=>p.toLowerCase()===c.from.toLowerCase());
  if(same){c.places=c.places.filter(p=>p!==same);
    if(c.fromMem&&!c.places.length){c.from='';c.fromMem=false;c.asked='same';saveAll();
      return bot(L(`Is <b>${esc(same)}</b> where you start, or where you want to go?`,`<b>${esc(same)}</b> se shuru karna hai, ya <b>${esc(same)}</b> jaana hai?`),[[`🏠 I start from ${same}`,`from ${same}`],[`📍 I want to go to ${same}`,`go to ${same}`]])}
    if(!c.places.length&&!c.state&&!c.region&&!c.types.length)return askWhere()}
  if(c.asked==='same'&&c.from&&!c.places.length&&!c.state&&!c.region&&!c.types.length)return askWhere();
  if(!c.from){c.asked='from';saveAll();return bot(L('Where will you start from?','Aap kahan se nikloge?'),fromChips())}
  const fm=c.fromMem?L(`Starting from <b>${esc(c.from)}</b> (say “from Mumbai” to change). `,`<b>${esc(c.from)}</b> se (badalna ho to likho “Mumbai se”). `):'';
  if(!c.days){c.asked='days';saveAll();return bot(fm+L('How many days do you have, counting travel both ways?','Kitne din ka trip hai? (aana-jaana mila ke)'),[['Weekend (2)','2 days'],['3 days','3 days'],['4 days','4 days'],['5 days','5 days'],['1 week','7 days']])}
  if(!c.budget){c.asked='budget';saveAll();const d=c.days||3;
    return bot((c.days&&!c.asked?'':'')+L('What’s your budget per person, roughly?','Har insaan ka budget kitna hai, roughly?'),[[inr(d*1000),'budget '+d*1000],[inr(d*1600),'budget '+d*1600],[inr(d*2500),'budget '+d*2500],[inr(d*4000),'budget '+d*4000],['Cheapest possible','cheapest budget '+d*3000]])}
  if(!c.places.length)return ideas();
  return plan()}

/* ideas when there's no destination yet (uses the site's own “Pick for me” engine) */
function ideas(){
  const c=CTX,W=window.bgWizard;let list=[];
  const m=c.month||(c.start?new Date(c.start+'T00:00').getMonth()+1:new Date().getMonth()+1);
  if(c.state||c.region)list=stateIdeas(c.state,c.region,m);
  if(!list.length&&W&&W.localIdeas){const keep=Object.assign({},W.A);
    try{Object.assign(W.A,{from:c.from,days:c.days,budget:c.budget,people:c.people||1,start:c.start||iso(addD(today(),7)),types:c.types.slice(),any:!c.types.length});list=W.localIdeas()||[]}catch(e){list=[]}finally{Object.keys(W.A).forEach(k=>delete W.A[k]);Object.assign(W.A,keep)}}
  if(!list.length)return bot(L(`I couldn't find a trip that fits all of that. Try a bigger budget or more days.`,`Itne mein koi trip fit nahi hua. Budget ya din thode badhao.`),[['Add ₹2,000',`budget ${c.budget+2000}`],['One more day','add one more day']]);
  const where=c.state||({S:'South India',N:'North India',NE:'the Northeast',W:'West India',E:'East India',C:'Central India'}[c.region])||'';
  const head=L(`Here are ${list.length} trips from <b>${esc(c.from)}</b>${where?' in '+esc(where):''} for ${c.days} days${c.month?' in '+MNL[m-1]:''}, around ${inr(c.budget)} per person:`,
    `<b>${esc(c.from)}</b> se ${c.days} din ke ${list.length} trips${where?' ('+esc(where)+')':''}, lagbhag ${inr(c.budget)} per person:`);
  const cards=list.slice(0,3).map(o=>{const names=o.stops.map(s=>s.n),f=o.stops[0];const over=o.cost&&o.cost>c.budget*1.1;
    const tt=window.bgTripTime&&f.reg&&f.reg[0]!=='X'?window.bgTripTime(c.from,names,c.days,c.people||1):'';
    return `<div class="kcc-card"><b>${names.map(esc).join(' + ')}</b>${o.cost?` <span class="kcc-pill ${over?'bad':'good'}">about ${inr(o.cost)}</span>`:''}<p>${esc(f.why||'')}</p>${tt?`<p class="kcc-sub">🕒 ${esc(tt)}</p>`:''}<p class="kcc-sub">${(f.tags||[]).map(t=>TAG[t]||'').filter(Boolean).slice(0,3).join(' · ')}${hasMonth(f,m)?' · ✓ good in '+MN[m-1]:''}</p><button type="button" class="small primary" data-say="plan ${esc(names.join(', '))}">Plan this trip</button></div>`}).join('');
  bot(head+cards,[['Show other ideas','more ideas'],['Change budget','change budget'],['🆕 New trip','new trip']]);
}
function stateIdeas(state,region,m){
  const c=CTX,oc=window.bgCoordsExact&&window.bgCoordsExact(c.from);
  const km=(a,b)=>{const r=v=>v*Math.PI/180,q=Math.sin(r(b.la-a.la)/2)**2+Math.cos(r(a.la))*Math.cos(r(b.la))*Math.sin(r(b.lo-a.lo)/2)**2;return 12742*Math.asin(Math.sqrt(q))};
  const C=PL().filter(p=>(state?p.state===state:p.reg===region)&&p.n.toLowerCase()!==String(c.from).toLowerCase()).map(p=>{let s=hasMonth(p,m)?4:-4;if(c.types.length)s+=c.types.filter(t=>(p.tags||[]).includes(t)).length*3;s-=(p.cost-1)*0.8;
    const pc=window.bgCoordsExact&&window.bgCoordsExact(p.n);if(oc&&pc)s-=km(oc,pc)/400;return {p,s,pc}}).sort((a,b)=>b.s-a.s);
  const nStops=c.days<=3?1:c.days<=6?2:3,out=[],used=new Set();
  for(const a of C){if(out.length>=3)break;if(used.has(a.p.n))continue;const stops=[a.p];
    for(const b of C){if(stops.length>=nStops)break;if(b===a||used.has(b.p.n)||stops.includes(b.p))continue;if(a.pc&&b.pc&&km(a.pc,b.pc)>200)continue;if(!a.pc||!b.pc)continue;stops.push(b.p)}
    stops.forEach(s=>used.add(s.n));
    const cost=window.bgEstimate?window.bgEstimate(c.from,stops.map(s=>s.n),c.days,c.people||1):0;out.push({stops,cost:cost?Math.round(cost/100)*100:0})}
  return out}

/* answers about one place */
function sightTime(t){try{const [a,b]=t[0];if(a==='00:00'&&b==='24:00')return'open 24 hours';if(a==='sr'&&b==='ss')return'sunrise to sunset';
  const f=x=>{const m=String(x).match(/^(sr|ss)([+-]\d+)?$/);if(m){const base=m[1]==='sr'?'sunrise':'sunset',o=+(m[2]||0);if(!o)return base;const h=Math.floor(Math.abs(o)/60),mi=Math.abs(o)%60;return (h?h+(mi===30?'½':'')+' h':mi+' min')+(o<0?' before ':' after ')+base}
    const [h,mm]=x.split(':').map(Number);return (h%12||12)+(mm?':'+pad(mm):'')+(h<12||h===24?' am':' pm')};return f(a)+' to '+f(b)}catch(e){return''}}
const DAYN=['Sundays','Mondays','Tuesdays','Wednesdays','Thursdays','Fridays','Saturdays'];
function answerPlace(name,ask){
  const p=placeObj(name);if(!p)return bot('I don’t know that place yet.');
  const m=CTX.month||new Date().getMonth()+1;const sights=SIGHTS().filter(s=>(s.c||'').toLowerCase()===p.n.toLowerCase());
  const guide=p.slug?`<a href="places/${esc(p.slug)}.html">Read the full ${esc(p.n)} guide →</a>`:'';
  let h=`<div class="kcc-card"><b>${esc(p.n)}</b> <span class="kcc-sub">${esc(p.state||'')}</span><p>${esc(p.why||'')}</p>`;
  const when=`<p>📅 <b>Best time:</b> ${esc(bestTxt(p)||'most of the year')}${hasMonth(p,m)?` (✓ good in ${MN[m-1]})`:` (${MN[m-1]} is not ideal)`}</p>`;
  const reach=`<p>🚌 <b>How to reach:</b> ${esc(p.reach||'')}</p>`;
  const cost=`<p>💰 <b>Daily cost:</b> ${esc(COSTTXT[p.cost]||'')}</p>`;
  const see=sights.length?`<p>🏛 <b>Main sights:</b></p><ul>${sights.slice(0,6).map(s=>`<li><b>${esc(s.n)}</b>${s.t?' · '+esc(sightTime(s.t)):''}${s.x&&s.x.length?' · closed on '+s.x.map(d=>DAYN[d]).join(', '):''}${s.fee?'<br><span class="kcc-sub">'+esc(String(s.fee).split('·')[0])+'</span>':''}</li>`).join('')}</ul>`:'';
  h+=({when:when+cost,reach:reach,see:(see||`<p>${esc(p.why||'')}</p>`)+when,cost:cost,safe:`<p>Most budget travellers visit ${esc(p.n)} without trouble. Share your live location with someone, keep the emergency number <b>112</b> handy, and read the <a href="places/solo-trip-in-india.html">solo travel tips</a>.</p>`}[ask]||when+reach+cost)+(ask==='cost'&&CTX.from&&window.bgEstimate?(()=>{const tt=window.bgTripTime?String(window.bgTripTime(CTX.from,[p.n],3,1)||''):'',h=+((tt.match(/~\s*(\d+(?:\.\d+)?)\s*h/)||[])[1]||0),d=h>=20?6:h>=12?5:3;const v=window.bgEstimate(CTX.from,[p.n],d,1);return v?`<p>From ${esc(CTX.from)}, a ${d}-day trip costs about <b>${inr(Math.round(v/100)*100)}</b> per person on a tight budget${h?` (about ${h} h of travel each way)`:''}.</p>`:''})():'')+guide+'</div>';
  const fromTxt=CTX.from||MEM.home;
  bot(h,[[`Plan 3 days${fromTxt?' from '+fromTxt:''}`,`plan ${p.n} 3 days`],['Best time','best time to visit '+p.n],['What to see','what to see in '+p.n],['How to reach','how to reach '+p.n]].filter(x=>!(ask==='when'&&/Best time/.test(x[0])||ask==='see'&&/What to see/.test(x[0])||ask==='reach'&&/How to reach/.test(x[0]))));
}

/* the route order check (from Fortrip): same stops, cheaper order */
function perms(a){if(a.length<=1)return[a];const out=[];a.forEach((x,i)=>perms([...a.slice(0,i),...a.slice(i+1)]).forEach(p=>out.push([x,...p])));return out}
function bestOrder(say){
  const c=CTX;if(!window.bgEstimate||c.places.length<2||c.places.length>5)return false;
  const cost=o=>window.bgEstimate(c.from,o,c.days||3,c.people||1)||Infinity;
  const cur=cost(c.places);let best=c.places,bc=cur;perms(c.places).forEach(o=>{const v=cost(o);if(v<bc-1){bc=v;best=o}});
  const save=cur-bc;if(!isFinite(cur)||save<Math.max(200,cur*0.05))return false;
  bot(L(`💡 <b>Cheaper order:</b> ${esc([c.from,...best,c.from].join(' → '))} costs about <b>${inr(save)}</b> less per person than the order you gave, because there's less going back and forth.`,
    `💡 <b>Sasta route:</b> ${esc([c.from,...best,c.from].join(' → '))} se har insaan ke lagbhag <b>${inr(save)}</b> bachenge, kyunki aana-jaana kam hoga.`),[['Use the cheaper order','use order '+best.join(', ')],['Keep my order','keep my order'],...planChips().slice(0,2)]);
  return true}

/* making the plan with the site's planner */
const TIGHT={move:['gbus','train','jeep'],sleep:['dorm','dharam','home']},COMFY={move:['sbus','actrain','train','jeep'],sleep:['priv','hotel','home']};
function setChips2(id,want){document.querySelectorAll('#'+id+' [data-k]').forEach(b=>{const on=b.getAttribute('aria-pressed')==='true';if(on!==want.has(b.dataset.k))b.click()})}
function fill(){
  const c=CTX,set=(id,v)=>{const e=$('#'+id);if(!e)return;e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))};
  const mk=$('#m-know');if(mk&&mk.getAttribute('aria-selected')!=='true')mk.click();
  set('p-from',c.from);set('p-to',c.places.join(', '));set('p-days',c.days);set('p-budget',c.budget);set('p-people',c.people||1);
  set('p-start',c.start||iso(addD(today(),((5-today().getDay()+7)%7)||7)));
  const notes=[c.veg?'Vegetarian food only.':'',c.types.length?'Likes: '+c.types.map(t=>(TAG[t]||'').replace(/^\S+\s/,'')).join(', ')+'.':''].filter(Boolean).join(' ');
  if($('#p-extra'))set('p-extra',notes);
  const base=c.style==='comfy'?COMFY:c.style==='tight'?TIGHT:null;
  const mv=c.move||(base&&base.move);if(mv&&mv.length)setChips2('p-move',new Set(mv));
  const sl=c.sleep||(base&&base.sleep);if(sl&&sl.length)setChips2('p-sleep',new Set(sl));
  const nt=$('#p-night');if(nt&&c.night!=null&&nt.checked!==c.night){nt.checked=c.night;nt.dispatchEvent(new Event('change'))}
}
function sums(p){const t={travel:0,food:0,sight:0,other:0,stay:0};(p.days||[]).forEach(d=>{(d.items||[]).forEach(i=>{const k=t[i.kind]!=null?i.kind:'other';t[k]+=+i.cost||0});
  const o=((d.stay&&d.stay.options)||[]).map(x=>+x.price||0).filter(x=>x>0);if(o.length)t.stay+=Math.min(...o)});t.sum=t.travel+t.food+t.sight+t.other+t.stay;return t}
function warnings(p){
  const c=CTX,W=[],st=c.start?new Date(c.start+'T00:00'):null,m=st?st.getMonth()+1:0;
  if(m)c.places.forEach(n=>{const x=placeObj(n);if(x&&x.ms&&!hasMonth(x,m))W.push(`📅 ${MNL[m-1]} isn't the best time for ${esc(x.n)} (best: ${esc(bestTxt(x))}).`)});
  if(st)(p.days||[]).forEach((d,i)=>{const dt=addD(st,i),wd=dt.getDay();SIGHTS().forEach(s=>{if(!s.x||!s.x.includes(wd))return;if((d.items||[]).some(it=>String(it.what||'').toLowerCase().includes(String(s.n).toLowerCase().split(' (')[0])))W.push(`🚫 Day ${i+1} is a ${DAYN[wd].slice(0,-1)}: <b>${esc(s.n)}</b> is closed on ${DAYN[wd]}. Change the start date or swap days.`)})});
  (p.days||[]).forEach((d,i)=>(d.items||[]).forEach(it=>{const h=String(it.what||'').match(/~\s*(\d+(?:\.\d+)?)\s*h\b/);if(h&&+h[1]>=11)W.push(`🕒 Day ${i+1} has a long journey (~${h[1]} h). Carry food and water.`)}));
  c.places.forEach(n=>{const x=placeObj(n);if(x&&x.reg&&x.reg[0]==='X')W.push(`🛂 ${esc(x.n)} is abroad: check the visa rules in Tools › Visa guide.`)});
  return [...new Set(W)].slice(0,4)}
function waitPlan(before){return new Promise(res=>{const t0=Date.now();const iv=setInterval(()=>{const err=$('#p-err');
  if(err&&!err.hidden&&err.textContent.trim()){clearInterval(iv);return res({error:err.innerHTML})}
  const p=window.bgCurrentPlan&&window.bgCurrentPlan();if(p&&p!==before&&!p.example&&$('#p-go')&&!$('#p-go').disabled){clearInterval(iv);return res({plan:p})}
  if(Date.now()-t0>120000){clearInterval(iv);res({error:'The planner took too long. Please try again.'})}},350)})}
async function plan(){
  const c=CTX;c.asked='';
  if(c.places.length>=2&&!c.planned&&!c.orderChecked){c.orderChecked=true;saveAll();if(bestOrder())return}
  if(!$('#p-go'))return bot('The planner isn’t ready yet. Please reload the page.');
  busy=true;if(box)render();setChips([]);
  fill();const pe=$('#p-err');if(pe)pe.hidden=true;const before=window.bgCurrentPlan&&window.bgCurrentPlan();
  $('#p-go').click();
  const r=await waitPlan(before);busy=false;
  if(r.error){const tmp=document.createElement('div');tmp.innerHTML=r.error;tmp.querySelectorAll('button').forEach(b=>b.remove());
    const fixes=[...document.querySelectorAll('#p-err [data-fix]')].map(b=>[`Use ${b.dataset.to}`,`plan ${c.places.map(x=>x.toLowerCase()===b.dataset.fix.toLowerCase()?b.dataset.to:x).join(', ')}`]);
    const e=$('#p-err');if(e)e.hidden=true;
    const need=(tmp.textContent.match(/at least (\d+) days/)||[])[1];
    if(/starting city/i.test(tmp.textContent)){c.places=c.places.filter(x=>x.toLowerCase()!==String(c.from).toLowerCase());saveAll();return askWhere()}
    const money=/budget|₹|cost/i.test(tmp.textContent);
    return bot('⚠️ '+esc(tmp.textContent.trim()),fixes.length?fixes:need?[[`Make it ${need} days`,`${need} days`],...(c.places.length>1?[['Remove the last place','remove '+c.places[c.places.length-1]]]:[]),['Allow overnight journeys','overnight journeys ok']]:money?[['Add ₹2,000',`budget ${c.budget+2000}`],['One more day','add one more day']]:[['📍 Change the place','change place'],['🆕 New trip','new trip']])}
  c.planned=true;saveAll();
  const p=r.plan,t=sums(p),ppl=c.people||1,over=t.sum>c.budget*1.05,left=c.budget-t.sum;
  const bar=[['travel','🚌 Travel'],['stay','🛏 Stay'],['food','🍛 Food'],['sight','🎟 Tickets'],['other','Other']].filter(([k])=>t[k]>0);
  const days=(p.days||[]).map(d=>`<li><b>Day ${d.day}</b> ${esc(d.city||'')}${d.stay&&d.stay.city&&!/^(On the|Home|Back home)/i.test(d.stay.city)?` · sleep in ${esc(d.stay.city)}`:''}</li>`).join('');
  const W=warnings(p);
  const h=`<div class="kcc-card kcc-plan"><p class="kcc-sub">${aiOn?'✨ Planned with AI':'Planned with our route rules'}</p><b>${esc(p.title||routeTxt())}</b>
    <p class="kcc-total"><span>${inr(t.sum)}</span> per person · ${(p.days||[]).length} days${ppl>1?` · ${inr(t.sum*ppl)} for ${ppl}`:''}</p>
    <p class="kcc-sub">${over?`⚠️ About ${inr(t.sum-c.budget)} over your ${inr(c.budget)} budget.`:left>c.budget*0.25?`✓ About ${inr(left)} under your budget.`:`✓ Fits your ${inr(c.budget)} budget.`}</p>
    <div class="kcc-bar" role="img" aria-label="${esc(bar.map(([k,l])=>l.replace(/^\S+\s/,'')+' '+inr(t[k])).join(', '))}">${bar.map(([k])=>`<i class="k-${k}" style="flex:${t[k]}"></i>`).join('')}</div>
    <p class="kcc-legend">${bar.map(([k,l])=>`<span><i class="k-${k}"></i>${l} ${inr(t[k])}</span>`).join('')}</p>
    <ul class="kcc-days">${days}</ul>
    ${W.length?`<div class="kcc-warn">${W.map(w=>`<p>${w}</p>`).join('')}</div>`:''}
    <div class="kcc-row"><button type="button" class="small primary" data-act="show">See full plan</button><button type="button" class="small" data-act="share">📤 Share</button></div></div>`;
  const closed=W.some(w=>/^🚫/.test(w))&&c.start?addD(new Date(c.start+'T00:00'),1):null;
  const fixC=closed?[[`📅 Start a day later (${closed.getDate()} ${MN[closed.getMonth()]})`,`start on ${closed.getDate()} ${MN[closed.getMonth()].toLowerCase()}`]]:[];
  bot(h,fixC.length?[...fixC,...planChips()]:over?[['💸 Make it cheaper','make it cheaper'],['➕ Add to budget',`budget ${Math.ceil(t.sum/500)*500}`],...planChips().slice(1)]:left>c.budget*0.35&&c.days<12?[['➕ Use the extra for a day','add one more day'],...planChips()]:planChips());
  if(window.kcTrack)try{kcTrack('chat_plan')}catch(e){}
  if(!matchMedia('(min-width:1024px)').matches)return;showPlan(true)}
function showPlan(keep){if(window.bgShow)window.bgShow('plan');if(!keep&&!matchMedia('(min-width:1024px)').matches)close();setTimeout(()=>{const o=$('#p-out');if(o)o.scrollIntoView({block:'start',behavior:'smooth'})},120)}
async function share(){const p=window.bgCurrentPlan&&window.bgCurrentPlan();if(!p)return;let url=location.href.split('#')[0].split('?')[0];
  try{if(window.kcTripLink)url=await window.kcTripLink(p)}catch(e){}
  const msg=`${p.title||'My trip'}: ${url}`;
  bot(`Here's your trip link. Anyone who opens it sees the full plan.<p class="kcc-link"><input readonly value="${esc(url)}" aria-label="Trip link"></p><div class="kcc-row"><a class="small primary btnlike" href="https://wa.me/?text=${encodeURIComponent(msg)}" target="_blank" rel="noopener">Send on WhatsApp</a><button type="button" class="small" data-act="copy" data-v="${esc(url)}">Copy link</button></div>`,planChips())}
function act(a,v){if(a==='show')showPlan();else if(a==='share')share();else if(a==='copy'){try{navigator.clipboard.writeText(v).then(()=>bot('Copied ✓'),()=>{})}catch(e){}}}

/* “use order …”, “keep my order”, “plan X, Y”, “more ideas”, “change budget” and bare answers to the last question */
const _send=send;
send=async function(text){
  const t=String(text||'').trim(),tl=t.toLowerCase();
  if(busy)return;
  if(/^use order /.test(tl)){if(!box)open();me('Use the cheaper order');CTX.places=t.slice(10).split(',').map(s=>s.trim()).filter(Boolean);CTX.orderChecked=true;saveAll();return plan()}
  if(/^keep my order$/.test(tl)){if(!box)open();me('Keep my order');CTX.orderChecked=true;saveAll();return plan()}
  if(/^change place$/.test(tl)){if(!box)open();me('Change the place');CTX.places=[];CTX.planned=false;saveAll();return askWhere()}
  if(/^suggest places$/.test(tl)){if(!box)open();me('Suggest places for me');CTX.places=[];CTX.asked='';saveAll();return step()}
  if(/^more ideas$/.test(tl)){if(!box)open();me('Show other ideas');return ideas()}
  if(/^change budget$/.test(tl)){if(!box)open();me('Change budget');CTX.budget=0;saveAll();return step()}
  if(box&&!CTX.planned&&(CTX.places.length||CTX.state||CTX.region)){const o=parse(t);if(o.places.length===1&&!o.from&&!o.days&&!o.budget&&!o.types.length&&!o.ask&&t.split(/\s+/).length<=3&&!CTX.places.includes(o.places[0])){me(t);CTX.from=o.places[0];CTX.fromMem=false;MEM.home=MEM.home||CTX.from;saveAll();return step()}}
  if(/^plan /.test(tl)&&box){const o=parse(t.slice(5));if(o.places.length){me(t);CTX.places=o.places;if(o.days)CTX.days=o.days;CTX.planned=false;CTX.orderChecked=false;saveAll();return step()}}
  if(/^only /.test(tl)&&box){const o=parse(t.slice(5));if(o.places.length){me(t);CTX.places=o.places;saveAll();return step()}}
  if(/^cheapest budget \d+$/.test(tl)&&box){me('Cheapest possible');CTX.budget=+tl.split(' ').pop();CTX.style='tight';saveAll();return step()}
  /* a bare number or a city after a question */
  if(box&&CTX.asked){const o=parse(t);
    if(CTX.asked==='days'&&!o.days&&/^\d{1,2}$/.test(tl)){me(t);CTX.days=Math.min(12,+tl);saveAll();return step()}
    if(CTX.asked==='budget'&&!o.budget&&/^[₹\s]*\d[\d,]*\s*k?$/.test(tl)){me(t);let v=parseFloat(tl.replace(/[₹,\s]/g,''));if(/k$/.test(tl))v*=1000;CTX.budget=Math.round(v);saveAll();return step()}
    if(CTX.asked==='from'&&!o.from&&o.places.length===1&&!CTX.places.length){me(t);CTX.from=o.places[0];MEM.home=MEM.home||CTX.from;saveAll();return step()}
    if(CTX.asked==='from'&&!o.from&&o.places.length===1&&CTX.places.length){me(t);CTX.from=o.places[0];MEM.home=MEM.home||CTX.from;saveAll();return step()}}
  return _send(text)};

/* AI for open questions, only inside Claude (the website's AI backend only makes plans) */
async function aiAnswer(text){
  if(!(window.claude&&window.claude.use)||!window.kcSample)return false;
  const s=await window.kcSample();if(!s||typeof s!=='function')return false;
  busy=true;if(box)render();
  try{const r=await s(`You are the trip helper on Kidhar Chale?, a free budget travel site for students in India. Answer this traveller in at most 70 words, simple English${CTX.hi?' or Hinglish':''}, practical and honest, prices in ₹. If it isn't about travel, say you only help with trips. Message: ${JSON.stringify(text)}`,{cache:true});
    busy=false;const out=String(r&&r.text||'').trim();if(!out)return false;bot(esc(out).replace(/\n+/g,'<br>'),STARTERS().slice(0,3));return true}catch(e){busy=false;if(box)render();return false}}

/* ---------- entry points ---------- */
function hero(){
  const pa=$('#kc-pa');if(!pa||$('#kc-ask'))return;
  const f=document.createElement('form');f.id='kc-ask';f.className='kc-ask';f.setAttribute('autocomplete','off');
  f.innerHTML=`<label for="kc-ask-in">💬 Or just tell us your trip</label><div class="kc-ask-row"><input id="kc-ask-in" placeholder="e.g. Jodhpur se 3 din 5000 me" enterkeyhint="send" autocomplete="off" autocorrect="off"><button class="primary" type="submit">Ask</button></div>
  <div class="kc-ask-eg">${STARTERS().slice(0,3).map(([l,s])=>`<button type="button" class="kcc-chip" data-say="${esc(s)}">${esc(l)}</button>`).join('')}</div>`;
  pa.parentNode.insertBefore(f,pa);
  f.onsubmit=e=>{e.preventDefault();const i=$('#kc-ask-in');const v=i.value.trim();i.value='';open(v||'')};
  f.querySelectorAll('[data-say]').forEach(b=>b.onclick=()=>open(b.dataset.say));
}
function fab(){if($('#kc-chat-fab'))return;const b=document.createElement('button');b.id='kc-chat-fab';b.type='button';b.className='kc-chat-fab';b.setAttribute('aria-label','Open trip chat');b.innerHTML='💬<span>Ask</span>';b.onclick=()=>open();document.body.appendChild(b);
  const upd=()=>{const pv=$('#v-plan');b.hidden=!!box||(pv&&!pv.hidden&&!matchMedia('(min-width:1024px)').matches)};upd();setInterval(upd,700)}
function boot(){hero();fab();
  if(window.kcSample)window.kcSample().then(s=>{aiOn=!!s;const b=$('#kcc-badge');if(b)b.textContent=aiOn?'✨ AI plans on':'Smart planner'}).catch(()=>{});
  const q=new URLSearchParams(location.search);if(q.get('ask'))setTimeout(()=>open(q.get('ask').slice(0,300)),400);else if(location.hash==='#chat'||q.get('chat'))setTimeout(()=>open(),400)}
window.kcChat={open,close,parse,send:t=>send(t)};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else setTimeout(boot,0);
}catch(e){console.warn('trip chat off',e)}})();
