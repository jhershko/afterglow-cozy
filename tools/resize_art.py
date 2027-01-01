"""Makes a mixed-size pixel picture into one clean grid at a chosen height. Each game pixel takes the most common color in its area, so nothing blurs.
usage: resize_art.py picture out.png tall colors"""
import sys,numpy as np
from PIL import Image
src,out,tall,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
im=Image.open(src).convert('RGB');a=np.asarray(im).astype(int);bg=(a[...,2]>120)&(a[...,2]-np.maximum(a[...,0],a[...,1])>60)&(a[...,0]<80)&(a[...,1]<80)
ys,xs=np.where(~bg);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];bg=bg[ys.min():ys.max()+1,xs.min():xs.max()+1];H,W=bg.shape;s=H/tall;w=int(np.ceil(W/s))
p=Image.fromarray(a[~bg].reshape(1,-1,3).astype('uint8')).quantize(K,kmeans=3);pal=np.array(p.getpalette()[:K*3]).reshape(-1,3);idx=np.full((H,W),-1);idx[~bg]=np.asarray(p).ravel()
o=np.zeros((tall,w,4),'uint8')
for y in range(tall):
    for x in range(w):
        c=idx[int(y*s+s*.12):max(int(y*s)+1,int((y+1)*s-s*.12)+1),int(x*s+s*.12):max(int(x*s)+1,int((x+1)*s-s*.12)+1)].ravel()
        if len(c) and (c>=0).mean()>=.5:o[y,x]=[*pal[np.bincount(c[c>=0]).argmax()],255]
Image.fromarray(o,'RGBA').save(out);print(out,w,'wide',tall,'tall')
