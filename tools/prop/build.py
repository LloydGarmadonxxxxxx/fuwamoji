import re,sys,json
sys.path.insert(0,'/home/claude/prop')
from relay import *
def loc(s,i): return re.sub(r'\[\[([^\]]*)\]\]',lambda m:(m.group(1).split('|')+[''])[i] if len(m.group(1).split('|'))>i else m.group(1).split('|')[0],s)
R=json.load(open('res.json'))
out={};rep=[]
for n,(x,_,_) in enumerate(R):
    vs=[];ws=[]
    for i in range(3):
        o1,e1,_=relayout(loc(x,i),SMAX=1.25);o2,e2,_=relayout(loc(x,i))
        o,e=(o1,e1) if e1<=e2+0.1 else (o2,e2)
        vs.append(o);ws.append(e)
    out[x]=vs;rep.append((n,max(ws),x))
json.dump(out,open('copy.json','w'),ensure_ascii=False)
rep.sort(key=lambda r:-r[1])
json.dump(rep,open('rep.json','w'),ensure_ascii=False)
import collections;print(collections.Counter(round(r[1],1) for r in rep))
for r in rep[:10]:print(r[0],round(r[1],2),repr(r[2][:50]))
