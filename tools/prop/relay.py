import re,itertools,sys
sys.path.insert(0,'/home/claude/prop')
from pw import *
ST=list(STACKS)
SMAX=1.25
WORD='今日もいい日'
CAP=re.compile(r'^(\s*)\[\[(.*)\]\]\s*$')
def blocks(l,q):
    x=0;bs=[];cur=None;ws='';wsw=0;dep=0
    for g in clus(l):
        if g in (' ','　'):
            ws+=g;d=mw(g,q) if g==' ' else 1;wsw+=d;x+=d;continue
        if cur is None or (wsw>=1 and dep<=0):
            cur=['',x,x];bs.append(cur)
        else: cur[0]+=ws
        ws='';wsw=0
        if g[0] in '(（': dep+=1
        elif g[0] in ')）': dep=max(0,dep-1)
        cur[0]+=g;x+=mw(g,q);cur[2]=x
    return bs
def pw_(t,st): return lw(t.replace('{}',WORD),st)
def mwt(t,q): return sum(mw(g,q) for g in clus(t.replace('{}',WORD)))
FILL=None
def fillers(maxk):
    o=[]
    for k in range(0,maxk+1):
        for j in range(0,4):
            for t in range(0,3):
                s='　'*k+' '*j+' '*t
                o.append((s,{st:lw(s,st) for st in ST},k+j+t))
    return o

def relayout(piece,iters=5,SMAX=9):
    q=bool(re.search('[⠀-⣿]',piece))
    rows=[]
    for l in piece.split('\n'):
        m=CAP.match(l)
        if m: rows.append(('cap',[blocks(m.group(1)+v,q) for v in m.group(2).split('|')]))
        else: rows.append(('ln',blocks(l,q)))
    allb=[b for k,d in rows if k=='ln' for b in d]
    if not allb: return piece,0,[]
    cm=lambda b:(b[1]+b[2])/2
    W={st:{} for st in ST}
    def bw(b,st):
        k=b[0]
        if k not in W[st]: W[st][k]=pw_(k,st)
        return W[st][k]
    import statistics
    s={st:min(SMAX,statistics.median([bw(b,st)/max(.01,mwt(b[0],q)) for b in allb])) for st in ST}
    G={st:0 for st in ST}
    maxk=int(max(b[2] for b in allb)*2.6+4)
    FL=fillers(maxk)
    def lay(bl,s,G):
        out='';cur={st:0 for st in ST};e=0;pts=[]
        for i,b in enumerate(bl):
            w={st:bw(b,st) for st in ST}
            g={st:s[st]*cm(b)+G[st]-w[st]/2-cur[st] for st in ST}
            best=None
            for f,fw,n in FL:
                if i>0 and n==0: continue
                err=max(abs(fw[st]-g[st]) for st in ST)
                key=(round(err,3),n)
                if best is None or key<best[0]: best=(key,f,fw)
            (err,_),f,fw=best
            e=max(e,err);out+=f+b[0]
            for st in ST:
                pts.append((st,cm(b),cur[st]+fw[st]+w[st]/2));cur[st]+=fw[st]+w[st]
        return out,e,pts
    for it in range(iters):
        G={st:max([0]+[bw(d[0],st)/2-s[st]*cm(d[0]) for k,d in rows if k=='ln' and d]) for st in ST}
        pts=[];outs=[]
        for k,d in rows:
            if k=='ln':
                o,e,p=lay(d,s,G);pts+=p;outs.append(o)
            else: outs.append(None)
        # refit s,G per font
        for st in ST:
            P=[(x,y) for t,x,y in pts if t==st]
            if len(P)>2 and max(x for x,_ in P)-min(x for x,_ in P)>.5:
                mx=sum(x for x,_ in P)/len(P);my=sum(y for _,y in P)/len(P)
                vx=sum((x-mx)**2 for x,_ in P)
                if vx>0: s[st]=min(SMAX,max(.3,sum((x-mx)*(y-my) for x,y in P)/vx))
    # final residuals
    res=[];worst=0;bad=[]
    for st in ST:
        P=[(x,y) for t,x,y in pts if t==st]
        mx=sum(x for x,_ in P)/len(P);my=sum(y for _,y in P)/len(P)
        for x,y in P: worst=max(worst,abs(y-(my+s[st]*(x-mx))))
    out=[]
    for (k,d),o in zip(rows,outs):
        if k=='ln': out.append(o)
        else: out.append('[['+'|'.join(lay(v,s,G)[0] for v in d)+']]')
    return '\n'.join(out),worst,s
