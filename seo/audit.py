import os,re,json,collections,html,hashlib,sys
from html.parser import HTMLParser
ROOT='/home/claude/kidhar-chale';BASE='https://piyushkumarchoudhary31-eng.github.io/kidhar-chale/'
class P(HTMLParser):
  def __init__(s):
    super().__init__();s.title='';s.in_title=False;s.meta={};s.links=[];s.canon=None;s.h=[];s.cur_h=None;s.imgs=[];s.ld=[];s.in_ld=False;s.buf='';s.text=[];s.skip=0;s.hreflang=[];s.lang=None;s.anchor=None;s.robots=None
  def handle_starttag(s,t,a):
    a=dict(a)
    if t=='html':s.lang=a.get('lang')
    if t=='title':s.in_title=True
    if t=='meta':
      k=a.get('name') or a.get('property')
      if k:s.meta[k.lower()]=a.get('content','')
    if t=='link' and a.get('rel')=='canonical':s.canon=a.get('href')
    if t=='link' and a.get('rel')=='alternate' and a.get('hreflang'):s.hreflang.append((a['hreflang'],a.get('href')))
    if t=='a' and a.get('href'):s.anchor=[a['href'],'',a.get('rel','')]
    if re.fullmatch(r'h[1-6]',t):s.cur_h=[t,'']
    if t=='img':s.imgs.append(a)
    if t=='script' and a.get('type')=='application/ld+json':s.in_ld=True;s.buf=''
    if t in('script','style','noscript','svg'):s.skip+=1
  def handle_endtag(s,t):
    if t=='title':s.in_title=False
    if t=='a' and s.anchor:s.links.append(tuple(s.anchor));s.anchor=None
    if s.cur_h and t==s.cur_h[0]:s.h.append((s.cur_h[0],s.cur_h[1].strip()));s.cur_h=None
    if t=='script' and s.in_ld:s.ld.append(s.buf);s.in_ld=False
    if t in('script','style','noscript','svg'):s.skip=max(0,s.skip-1)
  def handle_data(s,d):
    if s.in_title:s.title+=d
    if s.in_ld:s.buf+=d
    if s.anchor:s.anchor[1]+=d
    if s.cur_h:s.cur_h[1]+=d
    if not s.skip:s.text.append(d)
pages={}
for dp,dn,fn in os.walk(ROOT):
  if '.git' in dp:continue
  for f in fn:
    if f.endswith('.html'):
      path=os.path.join(dp,f);rel=os.path.relpath(path,ROOT)
      p=P();p.feed(open(path,encoding='utf8').read());pages[rel]=p
def url_of(rel):
  u=BASE+rel
  return u[:-10] if u.endswith('/index.html') else u
issues=collections.defaultdict(list)
titles=collections.Counter(p.title.strip() for p in pages.values());descs=collections.Counter(p.meta.get('description','') for p in pages.values())
inbound=collections.Counter();broken=set();generic=collections.Counter();ldtypes=collections.Counter();words={}
for rel,p in pages.items():
  t=p.title.strip();d=p.meta.get('description','')
  if not t:issues['no title'].append(rel)
  elif len(t)>65:issues['title >65 chars'].append(rel)
  elif len(t)<25:issues['title <25 chars'].append(rel)
  if titles[t]>1:issues['duplicate title'].append(rel)
  if not d:issues['no meta description'].append(rel)
  elif len(d)>160:issues['description >160'].append(rel)
  elif len(d)<70:issues['description <70'].append(rel)
  if d and descs[d]>1:issues['duplicate description'].append(rel)
  if not p.canon:issues['no canonical'].append(rel)
  elif p.canon!=url_of(rel):issues['canonical not self'].append(rel+' -> '+p.canon)
  h1=[x for x in p.h if x[0]=='h1']
  if len(h1)!=1:issues[f'h1 count {len(h1)}'].append(rel)
  lv=[int(x[0][1]) for x in p.h]
  if any(b-a>1 for a,b in zip(lv,lv[1:])):issues['heading level skip'].append(rel)
  for im in p.imgs:
    if im.get('alt') is None:issues['img no alt'].append(rel+' '+im.get('src','')[:60])
    if 'loading' not in im and rel!='index.html':issues['img no lazy'].append(rel)
  if not p.lang:issues['no lang'].append(rel)
  if 'og:title' not in p.meta:issues['no og:title'].append(rel)
  if 'og:image' not in p.meta:issues['no og:image'].append(rel)
  if 'robots' in p.meta:issues['robots meta: '+p.meta['robots']].append(rel)
  for b in p.ld:
    try:
      j=json.loads(b);js=j if isinstance(j,list) else j.get('@graph',[j])
      for x in js:ldtypes[x.get('@type') if isinstance(x.get('@type'),str) else str(x.get('@type'))]+=1
    except Exception as e:issues['bad JSON-LD'].append(rel)
  txt=re.sub(r'\s+',' ',' '.join(p.text));words[rel]=len(txt.split())
  for href,anc,relattr in p.links:
    a=anc.strip().lower()
    if a in('click here','read more','here','more','link','this'):generic[a]+=1
    if href.startswith(('http:','https:','mailto:','tel:','#','javascript:','sms:','whatsapp:')):
      if href.startswith(BASE):
        tgt=href[len(BASE):].split('#')[0].split('?')[0]
      else:continue
    else:
      tgt=os.path.normpath(os.path.join(os.path.dirname(rel),href.split('#')[0].split('?')[0])) if href.split('#')[0] else rel
    if tgt in('','.'):tgt='index.html'
    if tgt.endswith('/'):tgt+='index.html'
    if os.path.isdir(os.path.join(ROOT,tgt)):tgt=os.path.join(tgt,'index.html')
    tgt=os.path.normpath(tgt)
    if tgt in pages:
      if tgt!=rel:inbound[tgt]+=1
    elif not os.path.exists(os.path.join(ROOT,tgt)):broken.add(rel+' -> '+href)
orph=[r for r in pages if inbound[r]==0 and r not in('index.html','404.html')]
sm=open(ROOT+'/sitemap.xml').read();smurls=set(re.findall(r'<loc>(.*?)</loc>',sm))
notin=[r for r in pages if url_of(r) not in smurls and r!='404.html'];extra=[u for u in smurls if not os.path.exists(ROOT+'/'+u[len(BASE):].rstrip('/')+('/index.html' if u.endswith('/') else '')) and u!=BASE]
print('pages',len(pages))
for k,v in sorted(issues.items(),key=lambda x:-len(x[1])):print(f'{k}: {len(v)}  e.g. {v[:3]}')
print('broken internal',len(broken),list(broken)[:5]);print('orphans',len(orph),orph[:8]);print('not in sitemap',notin[:5],len(notin),'sitemap extra',extra[:5])
print('generic anchors',dict(generic));print('JSON-LD types',dict(ldtypes))
ws=sorted(words.items(),key=lambda x:x[1]);print('fewest words',ws[:5]);print('median words',ws[len(ws)//2]);
pl=[w for r,w in words.items() if r.startswith('places/')];print('place pages words min/avg',min(pl),sum(pl)//len(pl))
print('home words',words['index.html'],'| home h1',[x for x in pages['index.html'].h if x[0]=='h1'],'| home hreflang',pages['index.html'].hreflang)
