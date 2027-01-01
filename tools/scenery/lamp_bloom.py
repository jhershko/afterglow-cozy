"""The village lamp post: a flower bud that is closed by day, opens at dusk, and then its bulb lights up. 12 pictures, each with a glow picture."""
import sys,math,os;os.chdir('/home/claude/art');sys.path.insert(0,'/home/claude/art')
import numpy as np,acorn_options as ao
from PIL import Image
from scipy import ndimage as N
TALL=8   # extra stem height, in pixels
ao.W,ao.H=64,100+TALL;W,H=64,100+TALL;hx=ao.hx;ramp=ao.ramp;OUT='/home/claude/lamps/'
WOOD=ramp('#54303a #7a4a42 #9c6549 #bb8258 #d6a673');WL=hx('#3f2230');GR=ramp('#3a6a55 #4f8a55 #74ad57 #a3cf6c');GL=hx('#274a48');GOLD=ramp('#c9782f #eda53c #ffcb56 #ffe48a #fff6c9');GOL=hx('#7a3a2c');ST=ramp('#7d6070 #a08592 #bea2a8 #d9c3bc #efe0d2');SL=hx('#5d4256')
yy,xx=np.mgrid[:H,:W]
def new():return np.zeros((H,W,4),int),np.zeros((H,W,4),int)
def solid(d,m,rp,line,lev,g=None,glow=False):        # a shape with a one pixel outline; lev gives the shade, 0 dark to 1 light
    o=N.binary_dilation(m)&~m;d[o]=[*line,255];i=np.clip((lev*len(rp)).astype(int),0,len(rp)-1);d[m]=np.c_[np.array(rp)[i][m],np.full(m.sum(),255)]
    if g is not None:
        g[o]=0;g[m]=d[m] if glow else 0
def stone(d,cx,cy,rx,ry,moss=False):
    u=(xx-cx)/rx;v=(yy-cy)/ry;m=u*u+v*v<=1;solid(d,m,ST,SL,.56-.3*u-.42*v)
    if moss:
        k=m&(v<-.15+.25*np.sin(xx*1.7));i=np.clip(((.6-.25*u-.3*v)*4).astype(int),0,3);d[k]=np.c_[np.array(GR)[i][k],np.full(k.sum(),255)]
def base(d,cx):stone(d,cx-7,93+TALL,5.2,3.6);stone(d,cx+7,93.4+TALL,5.4,3.3,True);stone(d,cx,94+TALL,5.6,3.8)
def leaf(d,x,y,a,L,w,rp=GR,line=GL):
    dx=xx-x;dy=yy-y;c,s=math.cos(a),math.sin(a);t=(dx*c+dy*s)/L;n=(-dx*s+dy*c);wd=w*np.sin(np.pi*np.clip(t*.9+.06,0,1))**.8;m=(t>=0)&(t<=1)&(np.abs(n)<=wd)
    solid(d,m,rp,line,np.where(n*(1 if c>0 else -1)<0,.8,.4));r=m&(np.abs(n)<.5)&(t>.12)&(t<.85);d[r]=[*rp[0],255]
def save(n,d,g):
    g[(g[...,3]>0)&(d[...,3]>0)&(np.abs(d[...,:3]-hx('#3a6a55')).sum(-1)<1)]=0
    for c in [GL,WL,GOL,*GR]:g[(d[...,:3]==c).all(-1)]=0
    al=d[...,3]>0;e=al&~N.binary_erosion(al);bad=e&(ao.lum(d[...,:3].astype(float))>105);d[bad,:3]=GL if 0 else WL;g[e]=0
    b=Image.fromarray(d.astype('uint8')).getbbox();cx=32;m=max(cx-b[0],b[2]-cx);b=(cx-m,b[1],cx+m,b[3])
    Image.fromarray(d.clip(0,255).astype('uint8')).crop(b).save(OUT+n+'.png');Image.fromarray(g.clip(0,255).astype('uint8')).crop(b).save(OUT+n+'-glow.png');print(n,b[2]-b[0],b[3]-b[1],'closed gaps',bad.sum())
def curve(P,n=40):                                    # smooth path through 4 points
    a,b,c,e=map(np.array,P);return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e) for t in np.linspace(0,1,n)]

T=12
def smooth(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def frame(u):
    """u is how far open the flower is, 0 to 1. Every petal follows the same smooth rule."""
    d,g=new();p=curve([(32,93+TALL),(30,75+TALL*.7),(34,55+TALL*.3),(32,34)]);ao.stroke(d,p,list(np.linspace(3,2.3,len(p))),WOOD,WL)
    tw=[(32+3.4*math.sin(k*.42+1.2)+(p[min(39,int(k*.62*59/(59+TALL)))][0]-32),90+TALL-k*.9) for k in range(60+TALL)]
    for s in range(0,58+TALL):
        if math.cos(s*.42+1.2)>-.1:
            X,Y=int(round(tw[s][0])),int(round(tw[s][1]));d[Y,X]=[*GR[2],255];d[Y+1,X]=[*GR[0],255]
    leaf(d,35,72+TALL*.6,-.5,11,3.3);leaf(d,29,60+TALL*.4,-2.6,11,3.3)
    PK=ramp('#a83a6c #d95f91 #f58db2 #ffb9cd #ffe1e0');PL=hx('#6f2450');lit=smooth(.45,1,u);mix=lambda a,b,k=u:a+(b-a)*k
    def petal(cx,cy,a,L,w,sh):
        c,s=math.cos(a),math.sin(a);dx=xx-cx;dy=yy-cy;t=(dx*c+dy*s)/L;n=-dx*s+dy*c;wd=w*np.sin(np.pi*np.clip(t,0,1)**.8*.93+.12)**.85;m=(t>=0)&(t<=1)&(np.abs(n)<=wd);solid(d,m,PK,PL,sh+.38*np.clip(t,0,1)-.018*(xx-cx),g,True)
    petal(mix(29.5,25),mix(34,32),mix(-1.63,-2.02),mix(21,22),5.2,.22);petal(mix(34.5,39),mix(34,32),mix(-1.51,-1.12),mix(21,22),5.2,.14);petal(32,33,-1.57,mix(25,29),mix(5.4,6.4),.2)
    r=mix(.45,1);q=np.hypot((xx-32)/(6.4*r),(yy-mix(25,21))/(8.6*r));bulb=q<=1
    dull=ramp('#a8743f #c8934f #dcae68 #e8c486 #f2dcae');solid(d,bulb,[(a*(1-lit)+b*lit).astype(int) for a,b in zip(dull,GOLD)],GOL,1.02-.5*q,g,True);B=np.zeros((H,W),bool);B|=bulb
    for args in((mix(30,28.5),34,mix(-1.66,-1.95),mix(22,18),mix(5.0,5.4),.42),(mix(34,35.5),34,mix(-1.48,-1.19),mix(22,18),mix(5.0,5.4),.34),(32,35,-1.57,mix(22.5,13.5),mix(5.2,5.6),.5)):
        before=d.copy();petal(*args);B&=(d==before).all(-1)
    before=d.copy()
    for a in(2.75,2.1,1.57,1.04,.39):leaf(d,32,34.5,a,8 if a!=1.57 else 6,2.3)
    base(d,32)
    # light: the bulb first, then the petals catch it
    g[(d!=before).any(-1)]=0;al=d[...,3]>0;e=al&~N.binary_erosion(al);bad=e&(ao.lum(d[...,:3].astype(float))>105);d[bad,:3]=WL;g[e]=0
    on=g[...,3]>0;k=np.where(B,lit,lit*.8);g[...,3]=np.where(on,(k*255).astype(int),0);g[g[...,3]<10]=0   # the light fades in by being see-through
    return d,g
if __name__=='__main__':
    F=[frame(i/(T-1)) for i in range(T)];x0,x1,y0=11,54,2;y1=max(np.where(a[...,3].any(1))[0].max() for a,_ in F)+1
    for i,(d,g) in enumerate(F):
        for s,a in(('',d),('-glow',g)):Image.fromarray(a.clip(0,255).astype('uint8')).crop((x0,y0,x1,y1)).save(f'{OUT}bloom/lamp-{i+1:02d}{s}.png')
    cols=[a[...,3].any(0) for a,_ in F];print('size',x1-x0,y1-y0,'columns used',min(c.argmax() for c in cols),max(W-c[::-1].argmax() for c in cols),'rows used',min(a[...,3].any(1).argmax() for a,_ in F))
