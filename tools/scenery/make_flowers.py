import numpy as np, colorsys, math
from PIL import Image
H=W=72
def C(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def R(*a): return [C(x) for x in a]
LIGHT=np.array([-.6,-.8]); LIGHT/=np.linalg.norm(LIGHT)

# ---- ramps: outline, shadow, low, main, light, highlight ----
LEAF=R('#2b4a4a','#3f6b56','#48895d','#5fa35c','#8cbc57','#d5e07b')
STEM=R('#2b4a4a','#3f6b56','#48895d','#4f9a5e','#6fb05c','#8cbc57')
PINK=R('#5e2757','#984974','#c76a92','#f78bb0','#ffb3c6','#ffd8d0')      # tulip pink
DPINK=R('#6a2a62','#a04f87','#d278ac','#ff9fd2','#ffc2dc','#ffe3e4')     # daisy pink
YEL=R('#66303b','#9b5a36','#d08a2e','#ffc931','#ffe070','#fff5b4')
WHITE=R('#63365f','#9478a0','#c8b4cc','#f3e8e8','#fff8ea','#ffffff')
GOLD=R('#6a3239','#a5602c','#dc922a','#ffba2a','#ffd862','#fff0a0')
SPPINK=R('#621d55','#a23d78','#d8569a','#ff7dbc','#ffa8d2','#ffd2e6')
MINT=R('#3d4a5e','#5f9488','#98cfae','#c8f0cc','#e6fadb','#fbfff0')
CORAL=R('#6a1f48','#9b375b','#cd4c69','#ff6277','#ff9493','#ffc0ab')
BLUSH=R('#6d2d55','#a9587a','#dc8a9e','#fab4be','#fdd2cd','#ffeadb')
BUTTER=R('#6b3f3a','#a87b46','#dcb85c','#f8de80','#fff0a6','#fffbd6')
BPINK=R('#662a5c','#a2527f','#d580a2','#fbaec4','#ffcdd4','#ffe9e0')
CENT=R('#7a4a22','#a9702a','#d99a2e','#f8c037','#ffdd79','#fff0ad')
DISC=R('#6e3a25','#a46a26','#dc9a2c','#ffc931','#ffe070','#fff5b4')

class Art:
    def __init__(s):
        s.rgb=np.zeros((H,W,3),int); s.kind=np.zeros((H,W),int); s.oc=np.zeros((H,W,3),int)
    def draw(s,mask,ramp,kind=1,bias=0.,gain=1.,ring=None,ringc=1,fc=None,mix=0.,flat=None,rim=.6,under=True):
        ys,xs=np.nonzero(mask)
        if len(ys)==0: return
        px=np.stack([xs+.5,ys+.5],1)
        d=px@LIGHT
        if fc is not None:
            dg=(px-np.array(fc))@LIGHT; g=dg/max(abs(dg).max(),1e-6)
        loc=(d-(d.max()+d.min())/2)/max((d.max()-d.min())/2,1e-6)
        sh=loc if fc is None else (1-mix)*loc+mix*g
        L=3+sh*1.7*gain+bias
        m=mask
        up=np.zeros_like(m);dn=np.zeros_like(m)
        up[:,1:]|=~m[:,:-1]; up[1:,:]|=~m[:-1,:]; up[:,0]|=True; up[0,:]|=True
        dn[:,:-1]|=~m[:,1:]; dn[:-1,:]|=~m[1:,:]; dn[:,-1]|=True; dn[-1,:]|=True
        Lm=np.zeros((H,W));Lm[ys,xs]=L
        Lm=Lm+rim*up*(m)-rim*dn*m
        if flat is not None: Lm=np.where(m,flat,Lm)
        idx=np.clip(np.round(Lm),1,5).astype(int)
        if ring is not None:
            dil=m.copy(); dil[:,1:]|=m[:,:-1];dil[:,:-1]|=m[:,1:];dil[1:,:]|=m[:-1,:];dil[:-1,:]|=m[1:,:]
            rg=dil&~m&np.isin(s.kind,ring)
            s.rgb[rg]=ringc if isinstance(ringc,tuple) else ramp[ringc]
            s.kind[rg]=3 if kind!=2 else 6; s.oc[rg]=ramp[0]
        for y,x in zip(ys,xs):
            s.rgb[y,x]=ramp[idx[y,x]]; s.kind[y,x]=kind; s.oc[y,x]=ramp[0]
    def finish(s,prune=False):
        for _ in range(2 if prune else 0):
            a=s.kind>0; pad=np.pad(a,1)
            n=pad[:-2,1:-1].astype(int)+pad[2:,1:-1]+pad[1:-1,:-2]+pad[1:-1,2:]
            rm=a&np.isin(s.kind,[1,3])&(n<=1)
            s.kind[rm]=0
        a=s.kind>0
        pad=np.pad(a,1); 
        nb=[pad[:-2,1:-1],pad[2:,1:-1],pad[1:-1,:-2],pad[1:-1,2:]]
        out=~a
        cand=np.zeros((H,W),bool)
        for n in nb: cand|=n
        cand&=out
        K=s.kind.copy()
        for y,x in zip(*np.nonzero(cand)):
            best=None
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
                yy,xx=y+dy,x+dx
                if 0<=yy<H and 0<=xx<W and K[yy,xx] in (1,3):
                    best=s.oc[yy,xx];break
                if 0<=yy<H and 0<=xx<W and K[yy,xx]>0 and best is None: best=s.oc[yy,xx]
            s.rgb[y,x]=best; s.kind[y,x]=4
    def images(s,glowsat=1.3):
        a=s.kind>0
        ys,xs=np.nonzero(a); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        im=np.zeros((H,W,4),np.uint8); im[...,:3]=s.rgb; im[...,3]=a*255
        g=np.zeros((H,W,4),np.uint8)
        gm=(s.kind==1)|(s.kind==3)
        for y,x in zip(*np.nonzero(gm)):
            r,gg,b=[v/255 for v in s.rgb[y,x]]
            h,sa,v=colorsys.rgb_to_hsv(r,gg,b)
            sa=min(1,sa*glowsat+.05); v=min(1,v*1.02)
            g[y,x,:3]=[round(c*255) for c in colorsys.hsv_to_rgb(h,sa,v)]; g[y,x,3]=255
        return Image.fromarray(im[y0:y1,x0:x1]),Image.fromarray(g[y0:y1,x0:x1])

# ---- geometry ----
YY,XX=np.mgrid[0:H,0:W]; PX=np.stack([XX+.5,YY+.5],-1)
def polymask(pts):
    pts=np.array(pts,float); m=np.zeros((H,W),bool); n=len(pts)
    x=PX[...,0];y=PX[...,1]
    for i in range(n):
        x1,y1=pts[i];x2,y2=pts[(i+1)%n]
        if y1==y2: continue
        c=((y1<=y)&(y<y2))|((y2<=y)&(y<y1))
        xi=x1+(y-y1)*(x2-x1)/(y2-y1)
        m^=c&(x<xi)
    return m
def bez(p0,p1,p2,n=40):
    t=np.linspace(0,1,n)[:,None]; p0,p1,p2=map(np.array,(p0,p1,p2))
    return (1-t)**2*p0+2*(1-t)*t*p1+t**2*p2
def blade(p0,p1,p2,w,p=1.2,wtip=0.,n=40,skew=1.):
    sp=bez(p0,p1,p2,n); tg=np.gradient(sp,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]
    nm=np.stack([-tg[:,1],tg[:,0]],1); t=np.linspace(0,1,n)
    f=np.sin(np.pi*np.clip(t,0,1)**p)*w+wtip*t
    l=sp+nm*f[:,None]*skew; r=sp-nm*f[:,None]*(2-skew)
    return np.concatenate([l,r[::-1]])
def disc(cx,cy,rx,ry,rot=0,n=48):
    a=np.linspace(0,2*np.pi,n,endpoint=False); x=rx*np.cos(a);y=ry*np.sin(a)
    c,s_=math.cos(rot),math.sin(rot)
    return np.stack([cx+x*c-y*s_,cy+x*s_+y*c],1)
def line(a,b,c=None,w=1):
    if c is None: c=((a[0]+b[0])/2,(a[1]+b[1])/2)
    sp=bez(a,c,b,200); m=np.zeros((H,W),bool)
    for x,y in sp:
        m[int(y),int(x)]=True
    if w>1:
        m2=m.copy(); m2[:,1:]|=m[:,:-1]; m=m2
    return m
def stem(a,b,c=None,w=1,ramp=STEM):
    return line(a,b,c,w)

def leaf(art,p0,p1,p2,w,p=1.2,ramp=LEAF,bias=0,**k):
    art.draw(polymask(blade(p0,p1,p2,w,p,**k)),ramp,kind=2,bias=bias,ring=[2],ringc=1)

GL=62  # ground row

def petal(art,ramp,p0,p1,p2,w,p=1.2,**k):
    kw=dict(ring=[1,3],ringc=1,gain=1.0)
    kw.update(k)
    bk={x:kw.pop(x) for x in ('skew','n') if x in kw}
    art.draw(polymask(blade(p0,p1,p2,w,p,**bk)),ramp,kind=1,**kw)

# ---------------- TULIP ----------------
def tulip(ramp):
    a=Art(); cx=32
    leaf(a,(cx,GL),(23,GL-2),(20,GL-15),2.6,1.0)
    leaf(a,(cx,GL),(41,GL-1),(44,GL-11),2.2,1.0)
    a.draw(stem((cx,GL),(cx,GL-20)),STEM,kind=2,flat=3)
    top=GL-36; fc=(cx-1,GL-26)
    petal(a,ramp,(cx,GL-17),(cx-8.5,GL-24),(cx-3.5,top),3.6,1.0,bias=-.1,fc=fc,mix=.35)
    petal(a,ramp,(cx,GL-17),(cx+8.5,GL-24),(cx+3.5,top+1),3.6,1.0,bias=-.6,fc=fc,mix=.35)
    petal(a,ramp,(cx,GL-17),(cx-.5,GL-27),(cx,top+3),4.4,1.1,bias=.2,fc=fc,mix=.35)
    a.finish(); return a

# ---------------- DAISY ----------------
def affine(pts,c,sx,sy,rot):
    pts=np.array(pts)-np.array(c); co,si=math.cos(rot),math.sin(rot)
    x=pts[:,0]*sx; y=pts[:,1]*sy
    return np.stack([c[0]+x*co-y*si,c[1]+x*si+y*co],1)
def wedge_bloom(a,ramp,c,Rr,n=6,rot=0,sx=1,sy=1,off=0,cr=2.0,cc=(0,0),tip=.3,shade=1.0,lines=1,disc_ramp=None,crx=None):
    """petals as wedges around a centre, seen through an affine squash; lines where wedges meet"""
    co,si=math.cos(rot),math.sin(rot)
    d=PX-np.array(c); x=d[...,0]; y=d[...,1]
    # inverse of rotate(rot) after scale
    xr=(x*co+y*si)/sx; yr=(-x*si+y*co)/sy
    r=np.hypot(xr,yr); ang=np.arctan2(yr,xr)
    wd=2*np.pi/n
    rel=(ang-off+wd/2)%wd-wd/2          # offset from nearest axis
    lab=np.floor((ang-off+wd/2)/wd).astype(int)%n
    u=np.abs(rel)/(wd/2)
    rmax=Rr*(1-tip*u**2.2)
    inside=(r<=rmax)&(r>=0)
    lab=np.where(inside,lab,-1)
    # lines between wedges
    line=np.zeros((H,W),bool)
    for dy,dx in ((0,1),(1,0)):
        nb=np.full((H,W),-2); nb[:H-dy,:W-dx]=lab[dy:,dx:]
        line|=(lab>=0)&(nb>=0)&(nb!=lab)
    body=inside.copy()
    g=((PX-np.array(c))@LIGHT)
    gn=g/ (Rr*max(sx,sy))
    # petals
    L=3+shade*(1.5*gn)+ (r/Rr-.55)*.9*0 
    Lq=L+np.where((r/Rr)>.78,.35,0)   # bright tips
    m=body&~line
    a.draw(body,ramp,kind=1,flat=1,rim=0)          # base with dark lines
    # shade each petal separately with local+global
    for k in range(n):
        mk=m&(lab==k)
        if mk.any():
            a.draw(mk,ramp,kind=1,fc=c,mix=.6,gain=.95,rim=.4)
    dil=body.copy(); dil[:,1:]|=body[:,:-1];dil[:,:-1]|=body[:,1:];dil[1:,:]|=body[:-1,:];dil[:-1,:]|=body[1:,:]
    rg=dil&~body&(a.kind>0)
    a.rgb[rg]=ramp[1]; a.kind[rg]=np.where(a.kind[rg]==2,6,3); a.oc[rg]=ramp[0]
    a.kind[line&body]=3
    if lines==0: pass
    dm=r<=cr
    dd=disc(c[0]+cc[0],c[1]+cc[1],cr*sx,cr*sy,rot)
    a.draw(polymask(dd),disc_ramp or DISC,kind=1,gain=1.1,rim=.4)
def daisy(ramp):
    a=Art()
    # leaves
    leaf(a,(32,GL),(25,GL-2),(21,GL-8),2.0,1.0)
    leaf(a,(32,GL),(40,GL-2),(44,GL-7),2.0,1.0)
    leaf(a,(31,GL),(30,GL-4),(29,GL-9),1.6,1.0)
    for (x0,y0,c) in [((32,GL),(23,GL-19),(28,GL-8)),((32,GL),(42,GL-17),(37,GL-8)),((32,GL),(33,GL-26),(32,GL-13))]:
        pass
    a.draw(stem((32,GL),(21,GL-16),(29,GL-8)),STEM,kind=2,flat=3)
    a.draw(stem((32,GL),(43,GL-14),(35,GL-8)),STEM,kind=2,flat=3)
    a.draw(stem((32,GL),(32,GL-25),(32,GL-13)),STEM,kind=2,flat=3)
    wedge_bloom(a,ramp,(43,GL-16),5.8,n=6,rot=.3,sx=1,sy=.78,off=.2,cr=1.8)
    wedge_bloom(a,ramp,(21,GL-18),6.2,n=6,rot=-.2,sx=.86,sy=1,off=.5,cr=1.9)
    wedge_bloom(a,ramp,(32,GL-28),6.8,n=6,rot=0,sx=1,sy=1,off=.4,cr=2.1)
    a.finish(); return a


def stamp(a,ramps,rows,x0,y0,kind=1,ring=True,ringi=1,flip=False):
    """hand-typed pixel map. digits 0-5 index the ramp; letters A-E index ramps[1] (second ramp) 1-5"""
    m=np.zeros((H,W),bool); idx={}
    for j,row in enumerate(rows):
        if flip: row=row[::-1]
        for i,ch in enumerate(row):
            if ch=='.' : continue
            y,x=y0+j,x0+i; m[y,x]=True; idx[(y,x)]=ch
    if ring:
        dil=m.copy(); dil[:,1:]|=m[:,:-1];dil[:,:-1]|=m[:,1:];dil[1:,:]|=m[:-1,:];dil[:-1,:]|=m[1:,:]
        rg=dil&~m&np.isin(a.kind,[1,3])
        a.rgb[rg]=ramps[0][ringi]; a.kind[rg]=3; a.oc[rg]=ramps[0][0]
    for (y,x),ch in idx.items():
        if ch.isdigit(): col=ramps[0][int(ch)]; oc=ramps[0][0]
        else: col=ramps[1][ord(ch)-64]; oc=ramps[1][0]
        a.rgb[y,x]=col; a.kind[y,x]=kind; a.oc[y,x]=oc
    return m

# ---------------- SPIRE ----------------
B5=[".544.","54443","44432","43322","21112"]
B4=[".54.","5443","4432","2112"]
B3=[".54","443",".22"]
B2=["54","43"]
def spire(ramp):
    a=Art(); cx=32
    leaf(a,(cx,GL),(25,GL-2),(21,GL-11),1.7,1.0)
    leaf(a,(cx,GL),(39,GL-2),(43,GL-10),1.6,1.0)
    leaf(a,(cx,GL),(30,GL-6),(28,GL-13),1.2,1.0)
    a.draw(stem((cx,GL),(cx,GL-32),(cx,GL-12)),STEM,kind=2,flat=3)
    R_=[ramp,ramp]
    sides=[(B5,0),(B5,6),(B4,12),(B4,17),(B3,21)]
    cent=[(B4,3),(B4,9),(B3,15),(B3,19),(B2,23)]
    for t,dy in sorted(sides,key=lambda z:-z[1]):
        yy=GL-9-dy; h=len(t); wd=len(t[0])
        ins={0:0,6:0,12:1,17:2,21:3}[dy]; stamp(a,R_,t,cx-1-wd+ins,yy-h+1); stamp(a,R_,t,cx+2-ins,yy-h+1)
    for t,dy in sorted(cent,key=lambda z:-z[1]):
        yy=GL-9-dy; h=len(t); wd=len(t[0])
        stamp(a,R_,t,cx-wd//2,yy-h+1)
    a.finish(); return a

# ---------------- PEONY ----------------
def peony(ramp):
    a=Art(); cx=32; cy=GL-21
    leaf(a,(cx,GL),(20,GL-2),(15,GL-11),4.0,1.0)
    leaf(a,(cx,GL),(44,GL-1),(49,GL-9),3.6,1.0)
    a.draw(stem((cx,GL),(cx,cy+6),(cx,GL-7)),STEM,kind=2,flat=3)
    fc=(cx-1,cy-1)
    def blob(x,y,rx,ry,bias,rot=0,gain=1.0):
        a.draw(polymask(disc(x,y,rx,ry,rot)),ramp,kind=1,ring=[1,3],ringc=1,fc=fc,mix=.62,gain=gain,bias=bias,rim=.5)
    def ringp(n,rad,rx,ry,off,bias,sq=.86,gain=1.0):
        pts=[]
        for k in range(n):
            t=off+2*np.pi*k/n
            pts.append((cx+rad*math.cos(t),cy+rad*sq*math.sin(t),t))
        for x,y,t in sorted(pts,key=lambda p:p[1]):
            blob(x,y,rx,ry,bias,rot=t+math.pi/2*0,gain=gain)
    a.draw(polymask(disc(cx,cy,9.3,8.2)),ramp,kind=3,flat=1,rim=0)
    ringp(6,6.3,5.2,4.6,.5,-.3,gain=1.05)
    ringp(5,3.5,4.3,3.8,1.0,.0,gain=.95)
    ringp(3,1.3,3.0,2.7,.2,.4,gain=.8)
    bm=polymask(disc(cx,cy,9.3,8.2)); dil=bm.copy(); dil[:,1:]|=bm[:,:-1];dil[:,:-1]|=bm[:,1:];dil[1:,:]|=bm[:-1,:];dil[:-1,:]|=bm[1:,:]
    rg=dil&~bm&(a.kind==2); a.rgb[rg]=ramp[0]; a.kind[rg]=6; a.oc[rg]=ramp[0]
    a.finish(); return a

# ---------------- BELLFLOWER ----------------
BB9=["...544...","..54433..","..54433..","..543322.","..543322.","..432222.",".55443322","544433222","5433 22222".replace(" ","")]
BB7=["..54..",".5433.",".5433.",".54322","554432","544332","443222"]
BB5=["..54.",".543.",".5432","54432","43222"]
BB3=[".5.","543",".2."]
def bellflower(ramp):
    a=Art()
    leaf(a,(24,GL),(17,GL-2),(14,GL-12),2.0,1.0)
    leaf(a,(24,GL),(30,GL-1),(35,GL-9),1.8,1.0)
    p0,p1,p2=(24,GL),(22,GL-52),(46,GL-22)
    sp=bez(p0,p1,p2,80)
    a.draw(stem(p0,p2,p1),STEM,kind=2,flat=3)
    def at(t): 
        x,y=bez(p0,p1,p2,101)[int(t*100)]; return int(x),int(y)
    plan=[(BB5,.85,2),(BB7,.66,6),(BB9,.36,1)]
    R_=[ramp,ramp]
    for t_,tt,ped in plan:
        ax,ay=at(tt)
        h=len(t_); wd=len(t_[0])
        for k in range(1,ped+1):
            a.rgb[ay+k,ax]=STEM[3]; a.kind[ay+k,ax]=2; a.oc[ay+k,ax]=STEM[0]
        stamp(a,R_,t_,ax-wd//2,ay+ped+1)
    ex,ey=at(1.0)
    for k in range(1,3):
        a.rgb[ey+k,ex]=STEM[3]; a.kind[ey+k,ex]=2; a.oc[ey+k,ex]=STEM[0]
    bud=[".5.","543","432",".2."]
    stamp(a,R_,bud,ex-1,ey+3)
    a.finish(True); return a


# ---------------- BUILD ----------------
VARIANTS={
 'tulip-pink':(tulip,PINK),'tulip-yellow':(tulip,YEL),'tulip-white':(tulip,WHITE),
 'daisy-pink':(daisy,DPINK),'daisy-white':(daisy,WHITE),
 'spire-gold':(spire,GOLD),'spire-pink':(spire,SPPINK),'spire-mint':(spire,MINT),
 'peony-coral':(peony,CORAL),'peony-blush':(peony,BLUSH),
 'bell-butter':(bellflower,BUTTER),'bell-pink':(bellflower,BPINK)}
def lum(p): return .3*p[0]+.59*p[1]+.11*p[2]
def check(im,name):
    a=np.array(im); op=a[...,3]>0; bad=0
    assert set(np.unique(a[...,3]))<={0,255},name
    pad=np.pad(op,1); h,w=op.shape
    edge=~(pad[:-2,1:-1]&pad[2:,1:-1]&pad[1:-1,:-2]&pad[1:-1,2:])
    for y,x in zip(*np.nonzero(op&edge)):
        if lum(a[y,x])>105: bad+=1; print('BAD',name,x,y,a[y,x])
    return bad
if __name__=='__main__':
    from sheet import sheet
    day=[];glow=[];bad=0
    for n,(f,r) in VARIANTS.items():
        im,g=f(r).images(); im.save(n+'.png'); g.save(n+'-glow.png')
        bad+=check(im,n); assert im.size==g.size
        print(n,im.size); day.append(im); glow.append(g)
    sheet(day,'sheet.png',cols=6)
    sheet(glow,'sheet-glow.png',bg=(42,18,54),cols=6)
    print('outline problems:',bad)
