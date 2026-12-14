import unicodedata as u, glob, os
from fontTools.ttLib import TTFont
S='/home/claude/artfont/src/'
def load(p,idx=None):
    t=TTFont(p,fontNumber=idx) if idx is not None else TTFont(p,lazy=True)
    return (t.getBestCmap(),t['hmtx'],t['head'].unitsPerEm,os.path.basename(p))
_c={}
def F(p,idx=None):
    k=(p,idx)
    if k not in _c:_c[k]=load(p,idx)
    return _c[k]
FB=[S+'NotoSans.woff',S+'NotoSansJP.woff',S+'NotoSansSymbols2.woff',S+'NotoSansSymbols.woff',S+'NotoSansMath.woff']
FB+=[p for p in sorted(glob.glob(S+'*.woff')) if p not in FB]+['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
STACKS={
 'jp':(S+'NotoSansJP.woff',None,1.25),
 'zh':('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',0,1.2),
 'ipa':('/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf',None,1.3),
 'sans':(S+'NotoSans.woff',None,1.17),
}
def ismk(c): return u.category(c) in('Mn','Me') or c in '‍️︎' or 0x1F3FB<=ord(c)<=0x1F3FF
def clus(l):
    o=[]
    for c in l:
        if o and (ismk(c) or o[-1].endswith('‍')): o[-1]+=c
        else: o.append(c)
    return o
def isemo(g): return '️' in g or any(0x1F000<=ord(c)<=0x1FAFF for c in g)
_w={}
def cw(g,st):
    k=(g,st)
    if k in _w: return _w[k]
    p,idx,ew=STACKS[st]
    if isemo(g): r=ew
    else:
        c=g[0]
        if u.category(c) in('Mn','Me','Cf'): r=0
        else:
            r=None
            for f in [F(p,idx)]+[F(x) for x in FB]:
                cm,h,upm,_=f
                if ord(c) in cm: r=h[cm[ord(c)]][0]/upm;break
            if r is None: r=1 if u.east_asian_width(c) in 'WF' else .6
    _w[k]=r;return r
def lw(l,st): return sum(cw(g,st) for g in clus(l))
def mw(g,q=False):
    if isemo(g): return 1
    if q and g==' ': return .25
    c=g[0]
    if u.category(c) in('Mn','Me','Cf') or 0xFE00<=ord(c)<=0xFE0F: return 0
    return 1 if u.east_asian_width(c) in 'WF' else .5
