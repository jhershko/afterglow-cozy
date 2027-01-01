"""Turns Gemini's big blue-background picture into a true-size game sprite.
usage: clean.py picture out.png --grid 6.4            (picture already sits on an even grid; give two numbers if pixels are not square: across, down)
       clean.py picture out.png --tall 46             (shrink to this many game pixels tall)"""
import argparse,numpy as np
from PIL import Image
P=argparse.ArgumentParser();P.add_argument('src');P.add_argument('out');P.add_argument('--grid',type=float,nargs='+');P.add_argument('--offset',type=float,nargs=2,default=[0,0]);P.add_argument('--tall',type=int);P.add_argument('--colors',type=int,default=28);o=P.parse_args()
a=np.asarray(Image.open(o.src).convert('RGB')).astype(float);H,W=a.shape[:2]
bg=lambda c:(c[...,2]>120)&(c[...,2]-np.maximum(c[...,0],c[...,1])>60)&(c[...,0]<80)&(c[...,1]<80)   # only the pure blue background, never blue petals
def tidy(rgb,mask,n):            # merge near-identical colors left over from JPEG noise
    p=rgb[mask];uc=p[np.linspace(0,len(p)-1,1).astype(int)]
    while len(uc)<n:
        d=((p[:,None]-uc[None])**2).sum(2).min(1);
        if d.max()<150:break
        uc=np.vstack([uc,p[d.argmax()]])
    for _ in range(25):
        k=((p[:,None]-uc[None])**2).sum(2).argmin(1);uc=np.array([np.median(p[k==i],0) if (k==i).any() else uc[i] for i in range(len(uc))])
    rgb=rgb.copy();rgb[mask]=uc[k];return rgb,len(uc)
if o.grid:
    gx,gy=(o.grid*2)[:2];ax,ay=o.offset[0]%gx,o.offset[1]%gy;ax-=gx*(ax>gx*.5);ay-=gy*(ay>gy*.5);h,w=int((H-ay)/gy+.3),int((W-ax)/gx+.3);out=np.zeros((h,w,3));m=np.zeros((h,w),bool)
    for y in range(h):
        for x in range(w):
            c=a[max(0,int(ay+y*gy+gy*.28)):int(np.ceil(ay+y*gy+gy*.72)),max(0,int(ax+x*gx+gx*.28)):int(np.ceil(ax+x*gx+gx*.72))].reshape(-1,3);c=np.median(c,0);out[y,x]=c;m[y,x]=not bg(c)
else:
    ys,xs=np.where(~bg(a));a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];H,W=a.shape[:2];s=H/o.tall;h,w=o.tall,int(np.ceil(W/s));out=np.zeros((h,w,3));m=np.zeros((h,w),bool)
    for y in range(h):
        for x in range(w):
            c=a[int(y*s):int(np.ceil((y+1)*s)),int(x*s):int(np.ceil((x+1)*s))].reshape(-1,3);k=~bg(c)
            if k.mean()<.5:continue
            c=c[k];l=c.sum(1);q=np.quantile(l,.3);dark=c[l<=q].mean(0);out[y,x]=dark*.6+c.mean(0)*.4;m[y,x]=True  # lean dark so thin veins survive
    e=np.pad(m,1);edge=m&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:])
    out[edge]=out[edge]*.35+np.array([0x71,0x3e,0x68])*.65
out,n=tidy(out,m,o.colors);ys,xs=np.where(m)
im=np.dstack([out,m*255]).astype('uint8')[ys.min():ys.max()+1,xs.min():xs.max()+1];Image.fromarray(im,'RGBA').save(o.out);print(o.out,im.shape[1],'wide',im.shape[0],'tall',n,'colors')
