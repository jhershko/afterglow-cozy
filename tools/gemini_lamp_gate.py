"""Makes the twelve lamp pictures (and their glows) and the valley gate from Gemini's pictures in art/source/gemini/.
Gemini drew the lamp at four moments. They become pictures 1, 5, 8 and 12. Every picture in between is made by bending the two nearest ones to a
shape halfway between them, so the flower opens in even steps. All twelve share one stem, so nothing below the flower ever moves."""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe,calm
LUM=np.array([.3,.59,.11]);BERRY=(104,32,78);TEAL=(36,74,72);BROWN=(74,40,52);STONE=(84,66,86)
green=lambda n:n[1]>n[0]+6 and n[1]>n[2]-10
LINES=[(green,TEAL),(lambda n:n[0]>n[1]+38 and n[2]>n[1]-4,BERRY),(lambda n:n[0]>n[2]+22,BROWN),(lambda n:True,STONE)]
def save(o,p):Image.fromarray(o.clip(0,255).round().astype('uint8')).save(p)
# ---------- lamp ----------
s=read(R+'/art/source/gemini/8-lamp.png',4,120);s,n=unfringe(s,LINES);print('lamp fringe fixed',n);s=calm(s,110)
K=[s[75:180,16+i*59:59+i*59].copy() for i in range(4)];BASE=32                     # rows above this are flower; the leaves under it and the stem are below
COLLAR=slice(BASE-4,BASE+1)
def isgreen(o):c=o[...,:3];return (o[...,3]>0)&(c[...,1]>c[...,0]+4)
stem=K[3].copy();head=[]
for k in K:
    h=k.copy();h[BASE:]=0;h[isgreen(h)&(np.arange(105)[:,None]>BASE-6)]=0;head.append(h)
stem[:BASE][~isgreen(stem[:BASE])|(np.arange(BASE)[:,None]<BASE-6)]=0
print('stem differences',[int((np.abs(k[BASE+2:,:,:3]-stem[BASE+2:,:,:3]).sum(-1)>90).sum()) for k in K])
CX=21
def size(h):
    """Top row, bottom row, and how wide the flower is at each height from the widest part down. Above that the petals are separate, so they keep one width factor."""
    al=h[...,3]>0;ys=np.nonzero(al.any(1))[0];top,bot=ys.min(),ys.max();w=np.array([np.ptp(np.nonzero(al[y])[0])+1. for y in range(top,bot+1)]);v=np.linspace(0,1,40);w=np.interp(v,np.linspace(0,1,len(w)),w);k=v>=.5;w[~k]=w[k][0];return top,bot,N.gaussian_filter1d(w,3,mode='nearest')
def bend(h,top,bot,factor):
    """Stretches the whole flower smoothly around its middle, copying whole pixels."""
    al=h[...,3]>0;ys=np.nonzero(al.any(1))[0];T,B=ys.min(),ys.max();o=np.zeros_like(h)
    for y in range(top,bot+1):
        v=(y-top)/(bot-top);f=np.interp(v,np.linspace(0,1,40),factor);j=int(round(T+v*(B-T)))
        for x in range(h.shape[1]):
            u=int(round(CX+(x-CX)/f))
            if 0<=u<h.shape[1]:o[y,x]=h[j,u]
    return o
def outline(o):
    al=o[...,3]>0;p=np.pad(al,1);e=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);o[e&(o[...,:3]@LUM>95),:3]=BERRY;return o
def between(A,B,t):
    a,b=size(A),size(B);grow=b[2]/a[2];top,bot=round(a[0]+(b[0]-a[0])*t),round(a[1]+(b[1]-a[1])*t);want=1+(grow-1)*t
    return outline(bend(A,top,bot,want) if t<.5 else bend(B,top,bot,want/grow))
def bulbof(o):c=o[...,:3];return (o[...,3]>0)&(c[...,0]>200)&(c[...,1]>c[...,2]+22)&(c[...,1]>170)
def rise(o,down):
    """Lowers the bulb behind the front petals (or lifts it, if down is negative), so it comes up smoothly instead of popping in."""
    b=bulbof(o);b=N.binary_closing(b)&(o[...,3]>0);c=o[...,:3];b|=N.binary_dilation(b,structure=np.ones((3,3)))&(c[...,0]>c[...,2]+30)&(c[...,1]>c[...,2]-4)&(o[...,3]>0);ys,xs=np.nonzero(b)
    if not len(ys):return o
    q=o.copy();y0=ys.min();mid=int(np.median(xs));back=np.median(np.array([o[y,x,:3] for y in range(max(0,y0-5),y0-1) for x in(mid-1,mid,mid+1) if o[y,x,3]>0]),axis=0)
    if down>0:
        for y,x in zip(ys,xs):
            s=y-down;q[y,x,:3]=o[s,x,:3] if s>=0 and b[s,x] else back
    else:
        for y,x in zip(ys,xs):
            for s in range(1,-down+1):
                w=xs[ys==y0]
                if not b[y-s,x] and (o[y-s,x,:3]@LUM>60) and w.min()+s-1<=x<=w.max()-s+1:q[y-s,x,:3]=o[y,x,:3]
    return q
LIFT={8:-2,9:3,10:1};KEYS=[0,4,7,11];out=R+'/art/village/lamp/';smooth=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
for i in range(12):
    k=max(j for j in range(4) if KEYS[j]<=i);h=head[k] if KEYS[k]==i else between(head[k],head[k+1],(i-KEYS[k])/(KEYS[k+1]-KEYS[k]))
    h=rise(h,LIFT[i]) if i in LIFT else h
    o=h.copy();m=stem[...,3]>0;o[m]=stem[m];save(o,f'{out}lamp-{i+1:02d}.png')
    c=o[...,:3];lit=smooth(.45,1,i/11);al=(h[...,3]>0)&~m;bulb=al&(c[...,0]>200)&(c[...,1]>c[...,2]+22)&(c[...,1]>170);petal=al&~bulb&(c@LUM>105);g=np.zeros_like(o)
    g[bulb,:3]=c[bulb]*[1,.97,.72]+[0,6,0];g[petal,:3]=255-(255-c[petal])*1.15;g[bulb,3]=255*lit;g[petal,3]=255*lit*.8;g[g[...,3]<10]=0;save(g,f'{out}lamp-{i+1:02d}-glow.png')
# ---------- gate ----------
s=read(R+'/art/source/gemini/3-gate.png',4,120);s,n=unfringe(s,LINES);print('gate fringe fixed',n);s=calm(s,120);g=s[34:221,49:206];assert g.shape[:2]==(187,157);save(g,R+'/art/valley/valley-gate-angled.png')
c=g[...,:3];al=g[...,3]>0;pink=al&(c[...,0]>190)&(c[...,0]>c[...,1]+50)&(c[...,2]>c[...,1]+4);pink=N.binary_opening(N.binary_closing(pink),structure=np.ones((2,2)))&al&(c[...,0]>c[...,1]+20);q=np.zeros_like(g);q[pink,:3]=255-(255-c[pink])*1.15;q[pink,3]=255;save(q,R+'/art/valley/valley-gate-angled-glow.png');print('glowing gate pixels',int(pink.sum()))
