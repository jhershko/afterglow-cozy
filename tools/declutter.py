"""Takes the "AI look" out of a picture from Gemini, so it sits with the cottages. What makes those look hand made is calm: few colors, each in
patches you can see, a clear outline, and bright highlights. So this
  1. smooths speckle away but keeps real edges,
  2. cuts the picture down to a few colors,
  3. joins every tiny patch to the patch around it, so no stray pixels are left,
  4. lifts the highlights and the color to match the cottages,
  5. draws the outline again, one pixel, dark and tinted.
usage in Python: o=declutter(o, colors=32, patch=5)     o: height x width x 4, see-through or solid, no in between"""
import numpy as np
from PIL import Image
from scipy import ndimage as N
LUM=np.array([.3,.59,.11])
def smooth(c,al,times):
    """Each pixel takes the average of the calmest of the four little squares it is a corner of. Flat areas get flatter, edges stay sharp."""
    for _ in range(times):
        w=al.astype(float);best=None;h,wd=w.shape
        for dy in(-1,0):
            for dx in(-1,0):
                k=dict(size=2,origin=(-1-dy if dy else -1,-1-dx if dx else -1),mode='constant')
                org=(0 if dy else -1,0 if dx else -1);f=lambda a:N.uniform_filter(a,size=2,origin=org,mode='constant')
                W=f(w)+1e-6;m=np.dstack([f(c[...,i]*w)/W for i in range(3)]);l=c@LUM;v=f(l*l*w)/W-(f(l*w)/W)**2
                if best is None:best,out=v,m
                else:t=v<best;best=np.where(t,v,best);out=np.where(t[...,None],m,out)
        c=np.where(al[...,None],out,c)
    return c
def join(k,al,patch):
    """Patches smaller than this take the color they touch the most."""
    for size in range(1,patch):
        for _ in range(3):
            lab=np.zeros(k.shape,int);n=0
            for v in np.unique(k[al]):l,m=N.label((k==v)&al,np.ones((3,3)) if size>2 else None);lab[l>0]=l[l>0]+n;n+=m
            s=np.bincount(lab.ravel(),minlength=n+1);small=al&(s[lab]<=size);small&=lab>0
            if not small.any():break
            votes={}
            for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
                q=np.roll(k,(dy,dx),(0,1));ok=small&np.roll(al&~small,(dy,dx),(0,1))
                for i,v in zip(lab[ok],q[ok]):votes.setdefault(i,[]).append(v)
            if not votes:break
            new=np.full(n+1,-1);
            for i,v in votes.items():new[i]=np.bincount(v).argmax()
            t=small&(new[lab]>=0);k=k.copy();k[t]=new[lab][t]
    return k
def grade(c,al,lo=46,hi=226,sat=1.22):
    l=c@LUM;a,b=np.percentile(l[al],[3,98]);t=np.clip((l-a)/(b-a),0,1.15);g=lo+(hi-lo)*t**1.06;g=l+(g-l)*.75;q=c*(g/np.maximum(l,1))[...,None];m=(q@LUM)[...,None];return (m+(q-m)*sat).clip(0,255)
def outline(o,strength=.42):
    al=o[...,3]>0;p=np.pad(al,1);edge=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);c=o[...,:3];l=c@LUM;t=edge&(l>70);d=c*strength+np.array((40,16,36))*(1-strength)*.6;o=o.copy();o[t,:3]=d[t];return o
def declutter(o,colors=32,patch=5,times=2,lo=46,hi=226,sat=1.22,line=True):
    al=o[...,3]>0;c=smooth(o[...,:3].astype(float),al,times);c=grade(c,al,lo,hi,sat)
    im=Image.fromarray(c[al].round().astype('uint8').reshape(1,-1,3)).quantize(colors,method=Image.Quantize.MEDIANCUT,kmeans=6);pal=np.array(im.getpalette()[:colors*3]).reshape(-1,3).astype(float)
    k=np.full(al.shape,0);k[al]=np.asarray(im).ravel();k=join(k,al,patch);q=np.zeros_like(o,float);q[...,:3]=pal[np.minimum(k,len(pal)-1)];q[...,3]=al*255.;q[~al]=0
    return outline(q) if line else q
