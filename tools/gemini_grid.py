"""Reads a 1024 picture from Gemini that already sits on an even grid and returns it at true size with a see-through background.
usage in Python: sprite=read(path, block)   (block: 4 for a 256 grid, 3 for a 341 grid). Raise strict to keep thin vines that the blue has tinted."""
import numpy as np
from PIL import Image
from scipy import ndimage as N
def offsets(a,b):
    """Where the grid starts: color jumps gather on one remainder."""
    r=[]
    for ax in(1,0):
        d=np.abs(np.diff(a,axis=ax)).sum(2).sum(1-ax);s=[d[i::b].sum() for i in range(b)];r.append((int(np.argmax(s))+1)%b);r.append(round(max(s)/sum(s),2))
    return r
def read(path,b,strict=60):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float);ox,qx,oy,qy=offsets(a,b);print('grid starts',ox,oy,'sureness',qx,qy)
    a=a[oy:,ox:];h,w=a.shape[0]//b,a.shape[1]//b;a=a[:h*b,:w*b].reshape(h,b,w,b,3);i=slice(1,b-1) if b>2 else slice(0,b);a=np.median(a[:,i][:,:,:,i].reshape(h,-1,w,b-2 if b>2 else b,3).transpose(0,2,1,3,4).reshape(h,w,-1,3),axis=2)
    blue=(a[...,2]>120)&(a[...,2]-np.maximum(a[...,0],a[...,1])>strict)&(a[...,0]<90)&(a[...,1]<90)
    o=np.zeros((h,w,4));o[...,:3]=a;o[...,3]=np.where(blue,0,255);return o
def unfringe(o,lines):
    """Edge pixels tinted by the blue background take the outline color that fits their neighbors. lines: [(test, color), ...]"""
    al=o[...,3]>0;p=np.pad(al,1);edge=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);c=o[...,:3];over=c[...,2]-np.maximum(c[...,0],c[...,1]);bad=al&((edge&(over>6))|(over>45));good=al&~bad;b=o.copy()
    for y,x in zip(*np.nonzero(bad)):
        y0,x0=max(0,y-3),max(0,x-3);ys,xs=np.nonzero(good[y0:y+4,x0:x+4])
        if not len(ys):b[y,x,3]=0;continue
        k=np.argsort((ys+y0-y)**2+(xs+x0-x)**2)[:4];n=c[ys[k]+y0,xs[k]+x0].mean(0);b[y,x,:3]=next(col for t,col in lines if t(n))
    return b,int(bad.sum())
def calm(o,n):
    """Merges the many almost equal colors left by compression into n."""
    al=o[...,3]>0;p=Image.fromarray(o[al][:,:3].round().astype('uint8').reshape(1,-1,3)).quantize(n,kmeans=4).convert('RGB');b=o.copy();b[al,:3]=np.asarray(p).reshape(-1,3);return b
def trim(o):
    ys,xs=np.nonzero(o[...,3]);return o[ys.min():ys.max()+1,xs.min():xs.max()+1],(int(xs.min()),int(ys.min()))
def shrink(a,scale):
    """For art drawn finer than game pixels. Removes the blue, then shrinks it: each new pixel copies one real pixel under it, and dark lines win."""
    L=a@np.array([.3,.59,.11]);sky=(a[...,2]>140)&(a[...,2]-np.maximum(a[...,0],a[...,1])>95);lab,n=N.label(~sky);big=1+np.argmax(N.sum(~sky,lab,range(1,n+1)));keep=N.binary_dilation(lab==big,iterations=1)&~sky
    sx,sy=scale if isinstance(scale,tuple) else (scale,scale);H,W=int(a.shape[0]/sy),int(a.shape[1]/sx);o=np.zeros((H,W,4))      # (across, down) when the two differ
    for y in range(H):
        for x in range(W):
            ys=np.arange(int(y*sy),min(a.shape[0],int(np.ceil((y+1)*sy))));xs=np.arange(int(x*sx),min(a.shape[1],int(np.ceil((x+1)*sx))))
            wy=np.minimum(ys+1,(y+1)*sy)-np.maximum(ys,y*sy);wx=np.minimum(xs+1,(x+1)*sx)-np.maximum(xs,x*sx);w=np.outer(wy,wx).ravel();k=keep[np.ix_(ys,xs)].ravel()
            if w[k].sum()<.5*w.sum():continue
            c=a[np.ix_(ys,xs)].reshape(-1,3)[k];v=w[k];l=c@np.array([.3,.59,.11]);m=(c*v[:,None]).sum(0)/v.sum();dark=v[l<m@np.array([.3,.59,.11])-20].sum()/v.sum()
            o[y,x,:3]=c[l.argmin()] if dark>.42 else c[((c-m)**2).sum(1).argmin()];o[y,x,3]=255
    return o
