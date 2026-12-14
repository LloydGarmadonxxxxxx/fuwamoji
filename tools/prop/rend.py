import sys;sys.path.insert(0,'/home/claude/prop')
from pw import *
from PIL import Image,ImageDraw,ImageFont
SZ=28
MINW=200
_pf={}
def pf(p,idx=None):
    k=(p,idx)
    if k not in _pf:_pf[k]=ImageFont.truetype(p,SZ,index=idx or 0)
    return _pf[k]
EMO=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109) if os.path.exists('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf') else None
def fontfor(c,st):
    p,idx,_=STACKS[st]
    for path,i in [(p,idx)]+[(x,None) for x in FB]:
        cm=F(path,i)[0]
        if ord(c) in cm: return pf(path,i)
    return pf(FB[0])
def render(text,st,lab=''):
    lines=text.split('\n');H=int(SZ*1.6)
    W=int(max(lw(l,st) for l in lines)*SZ)+40
    im=Image.new("RGB",(max(W,MINW),H*len(lines)+50),'white');d=ImageDraw.Draw(im)
    d.text((10,4),lab,fill=(200,60,110),font=pf('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',0) )
    for i,l in enumerate(lines):
        x=20;y=40+i*H
        for g in clus(l):
            w=cw(g,st)
            if isemo(g) and EMO:
                e=Image.new('RGBA',(140,140));ImageDraw.Draw(e).text((0,0),g.replace('️',''),font=EMO,embedded_color=True)
                e=e.crop(e.getbbox() or (0,0,1,1));sc=SZ*w/ max(e.width,1)*0.95
                e=e.resize((max(1,int(e.width*sc)),max(1,int(e.height*sc))));im.paste(e,(int(x),int(y+2)),e)
            elif g.strip() and g[0] not in '　 ':
                d.text((x,y),g.replace('︎',''),fill=(40,30,40),font=fontfor(g[0],st))
            x+=w*SZ
    return im
def sheet(text_pairs,out):
    ims=[]
    for lab,t in text_pairs:
        row=[render(t,st,f'{lab} · {st}') for st in ST]
        ims.append(row)
    W=sum(i.width for i in ims[0]);H=sum(r[0].height for r in ims)
    o=Image.new('RGB',(max(sum(i.width for i in r) for r in ims),sum(max(i.height for i in r) for r in ims)),'white');y=0
    for r in ims:
        x=0
        for i in r:o.paste(i,(x,y));x+=i.width
        y+=max(i.height for i in r)
    o.save(out);return o.size
ST=list(STACKS)
