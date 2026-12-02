import json,glob,os,collections,re,sys
D='/tmp/claude-0/-home-claude/1d6d6033-5f43-54b1-b899-79f6ed6e4a1f/scratchpad/clicks/'
ROOT='/home/claude/kidhar-chale'
rows=[];cats=collections.Counter();flags=[]
for f in sorted(glob.glob(D+'*.jsonl')):
  name=os.path.basename(f)[:-6]
  for line in open(f):
    r=json.loads(line);sig=r['sig'];tag,txt,href,idd=sig.split('|',3)
    if 'res' in r:cats['skip']+=1;flags.append((name,txt,r['res']));continue
    b,a=r['before'],r['after'];what=[]
    if r['errs']:what.append('ERROR '+'; '.join(r['errs']))
    if r.get('href') and (r['href'].get('target')=='_blank' or r['popups']):
      what.append('opens new tab: '+r['href']['href'][:110]);cats['new tab']+=1
    elif a['url']!=b['url'] and a['url'].split('#')[0]!=b['url'].split('#')[0]:
      u=a['url'].split('?')[0].split('#')[0];what.append('goes to page '+a['url'][:90]);cats['page']+=1
      if u.startswith('/kidhar-chale/'):
        pth=u[len('/kidhar-chale/'):] or 'index.html'
        if pth.endswith('/'):pth+='index.html'
        if not os.path.exists(os.path.join(ROOT,pth)):what.append('MISSING PAGE')
    elif r.get('href') and r['href']['href'].startswith(('mailto:','tel:','sms:','whatsapp:')):what.append('app link '+r['href']['href'][:60]);cats['app link']+=1
    if a['tab']!=b['tab']:what.append(f"tab {b['tab']}→{a['tab']}");cats['tab']+=1
    if a['sheets']>b['sheets']:what.append('opens a panel');cats['panel']+=1
    if a['open']!=b['open']:what.append('opens/closes a section');cats['fold']+=1
    dy=a['y']-b['y']
    if abs(dy)>40:what.append(f"scrolls {'down' if dy>0 else 'up'} {abs(dy)}px to “{a['top']}”")
    if not what:
      if a['mut']>0:what.append(f"changes content ({a['mut']} changes)");cats['content']+=1
      elif a['focus']!=b['focus'] and tag in('INPUT','LABEL'):what.append('focus');cats['focus']+=1
      else:what.append('NOTHING HAPPENS');cats['dead']+=1;flags.append((name,txt,'nothing happens'))
    jumpy=abs(dy)>1.3*(a['vh'] or 700) and a['tab']==b['tab'] and a['sheets']==b['sheets'] and not r['popups']
    if jumpy:flags.append((name,txt,f"big jump {dy}px to “{a['top']}”"))
    if r['errs']:flags.append((name,txt,'JS error'))
    rows.append((name,txt[:50],' · '.join(what)))
print(dict(cats),'total',len(rows))
print('\n== FLAGS');[print(' |'.join(x)) for x in flags]
if len(sys.argv)>1:
  for r in rows:
    if sys.argv[1] in r[0]:print(' | '.join(r))
