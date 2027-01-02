"""Turns Gemini's six flowers into all sixteen flower pictures plus their night glows.
Gemini drew them at twice the size the game needed. They are shrunk by exactly two thirds (see shrink below), the blue fringe from the background is
recolored, and the other colors are made by swapping the petal colors for the ones in the earlier flower of the same name.
usage: gemini_flowers.py folder-with-clean-big-pictures old-flower-folder out-folder"""
import sys,os
import numpy as np
from PIL import Image
src,old,out=sys.argv[1:4];os.makedirs(out,exist_ok=True);LUM=np.array([.3,.59,.11])
SETS={'tulip':['tulip-pink','tulip-white','tulip-yellow'],'daisy':['daisy-white','daisy-pink'],'spire':['spire-gold','spire-pink','spire-mint'],'peony':['peony-coral','peony-blush'],'bell':['bell-butter','bell-pink'],'meadow':['meadow-pink','meadow-coral','meadow-gold','meadow-white']}
RAMPS={'meadow-gold':['#8a4a2c','#c9802a','#f2ab34','#ffcf58','#ffe89a'],'spire-mint':['#2b7a74','#4aa894','#78d0b0','#a9ebc9','#e4fff0']}   # these two can't be read from the old pictures
def shrink(a,f=2/3):
    """Each new pixel copies one real pixel under it. A thin dark line crossing it wins, so stems and outlines survive."""
    al=a[...,3]>0;H,W=al.shape;h,w=round(H*f),round(W*f);o=np.zeros((h,w,4),'uint8')
    for y in range(h):
        for x in range(w):
            C=[];wt=[]
            for j in range(int(y/f),min(H,int(np.ceil((y+1)/f)))):
                for i in range(int(x/f),min(W,int(np.ceil((x+1)/f)))):
                    q=max(0,min(j+1,(y+1)/f)-max(j,y/f))*max(0,min(i+1,(x+1)/f)-max(i,x/f))
                    if q>1e-6:C.append(a[j,i].astype(float));wt.append(q)
            C=np.array(C);wt=np.array(wt);k=C[:,3]>0
            if wt[k].sum()/wt.sum()<.45:continue
            c=C[k][:,:3];v=wt[k];L=c@LUM;m=(c*v[:,None]).sum(0)/v.sum();dark=v[L<np.median(L)-22].sum()/v.sum()
            o[y,x]=[*(c[L.argmin()] if dark>.34 else c[((c-m)**2).sum(1).argmin()]).round(),255]
    return o
green=lambda c:(c[...,1]>=c[...,0]+6)&(c[...,1]>c[...,2]-22)
def unfringe(a):
    """Edge pixels that picked up the blue background take the outline color of whatever they surround."""
    a=a.astype(int);al=a[...,3]>0;p=np.pad(al,1);edge=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);c=a[...,:3];bad=al&(c[...,2]>np.maximum(c[...,0],c[...,1])+8)&(edge|(c[...,2]>np.maximum(c[...,0],c[...,1])+30));good=al&~bad;b=a.copy()
    for y,x in zip(*np.nonzero(bad)):
        ys,xs=np.nonzero(good[max(0,y-3):y+4,max(0,x-3):x+4]);ys=ys+max(0,y-3);xs=xs+max(0,x-3)
        if not len(ys):continue
        o=np.argsort((ys-y)**2+(xs-x)**2)[:3];n=c[ys[o],xs[o]].mean(0)
        b[y,x,:3]=(36,74,72) if green(n) else (150,118,150) if n.min()>165 else (126,74,58) if n[0]>n[2]+70 and n[1]>n[2]+35 else (122,42,88)
    return b
def petals(a,kind):
    c=a[...,:3];m=(a[...,3]>0)&~green(c)&~((c.max(-1)<84)&(c[...,1]>c[...,0]-4))
    if kind in('daisy','meadow'):m&=~((c[...,0]>150)&(c[...,0]>c[...,2]+80)&(c[...,1]>c[...,2]+30))      # keep the gold middles
    return m
def glow(a,m):
    """Only the petals, a little richer in color. Dark outlines stay out of it."""
    c=a[...,:3].astype(float);top=c.max(-1,keepdims=True);r=(top-(top-c)*1.42).clip(0,255);g=np.zeros_like(a);k=m&(c@LUM>88);g[k,:3]=r[k].round();g[k,3]=255
    if KIND in('daisy','meadow'):
        y=(a[...,3]>0)&~m&~green(c)&(c@LUM>88);g[y,:3]=a[y,:3];g[y,3]=255
    return g
for KIND,names in SETS.items():
    base=unfringe(shrink(np.asarray(Image.open(f'{src}/{KIND}-big.png').convert('RGBA'))));m=petals(base,KIND);L=base[...,:3]@LUM;rank=np.zeros(L.shape);v=np.sort(L[m]);rank[m]=np.searchsorted(v,L[m],side='right')/len(v)
    for i,n in enumerate(names):
        a=base.copy()
        if i:
            if n in RAMPS:
                R=np.array([[int(h[j:j+2],16) for j in(1,3,5)] for h in RAMPS[n]]);q=np.array([R[round(t)] for t in np.linspace(0,len(R)-1,60)])
            else:
                o=np.asarray(Image.open(f'{old}/{n}.png').convert('RGBA')).astype(int);q=o[petals(o,KIND)][:,:3];q=q[np.argsort(q@LUM)]
            # colors by brightness: the darkest petal pixel gets the darkest old petal color, and so on
            idx=(rank[m]*(len(q)-1)).round().astype(int);a[m,:3]=q[idx]
        Image.fromarray(a.astype('uint8')).save(f'{out}/{n}.png');Image.fromarray(glow(a,m).astype('uint8')).save(f'{out}/{n}-glow.png')
