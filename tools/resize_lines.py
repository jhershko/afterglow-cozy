"""Shrinks pixel art without losing its thin dark lines, then closes the outline so every outer edge pixel is dark.
Each game pixel takes the line color if a line covers enough of it, otherwise the most common color in its area.
usage: resize_lines.py picture.png out.png tall colors   (picture already has a see-through background)"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as N
src,out,tall,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
im=Image.open(src).convert('RGBA');a=np.asarray(im).astype(int);al=a[...,3]>0;ys,xs=np.where(al);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];al=a[...,3]>0;H,W=al.shape
lum=lambda c:c@np.array([.3,.59,.11])
c=a[...,:3].copy();ed=al&~N.binary_erosion(al)
# the outer ring can hold leftover blue from the background, so it is redrawn at the end, not trusted here
p=Image.fromarray(c[al&~ed].reshape(1,-1,3).astype('uint8')).quantize(K,kmeans=3);pal=np.array(p.getpalette()[:K*3]).reshape(-1,3)
idx=((c[:,:,None]-pal[None,None])**2).sum(-1).argmin(-1);L=lum(pal[idx].astype(float));L[~al]=np.nan
side=lambda dy,dx:np.pad(L,2,constant_values=np.nan)[2+dy:2+dy+H,2+dx:2+dx+W]
line=np.zeros((H,W),bool)
for dy,dx in((0,1),(1,0),(1,1),(1,-1)):           # a line is darker than what lies on both sides of it
    for r in(1,2):
        if r*max(abs(dy),abs(dx))>2:continue
        line|=(np.minimum(side(dy*r,dx*r),side(-dy*r,-dx*r))-L)>16
line&=al&(L<125)
s=H/tall;w=int(np.ceil(W/s));o=np.zeros((tall,w,4),'uint8')
def span(i,n):
    lo,hi=i*s,min((i+1)*s,n);r=range(int(lo),min(int(np.ceil(hi)),n));return [(k,min(hi,k+1)-max(lo,k)) for k in r if min(hi,k+1)-max(lo,k)>1e-6]
for y in range(tall):
    for x in range(w):
        t=n=ln=0;cv=np.zeros(K);cl=np.zeros(K)
        for yy,wy in span(y,H):
            for xx,wx in span(x,W):
                q=wy*wx;t+=q
                if al[yy,xx]:
                    n+=q;cv[idx[yy,xx]]+=q
                    if line[yy,xx]:ln+=q;cl[idx[yy,xx]]+=q
        if t and n/(s*s)>=.5:o[y,x]=[*pal[(cl if ln/(s*s)>=.40 else cv).argmax()],255]
A=o[...,3]>0;lab,k=N.label(A);
if k>1:A&=lab==1+np.argmax(N.sum(A,lab,range(1,k+1)))
o[~A]=0;ring=A&~N.binary_erosion(A);v=o[...,:3].astype(int)
ins=A&~N.binary_dilation(ring)
i=N.distance_transform_edt(~ins,return_distances=False,return_indices=True);near=v[i[0],i[1]]
def tint(c):                                       # outline color follows the material beside it
    r,g,b=c
    if g>r and g>b:return(38,64,58)
    if r-g>55 and b>=g-8:return(112,32,66)
    if max(c)-min(c)<38 and r<185:return(66,50,72)
    if r>195:return(104,66,76)
    return(84,44,40)
for y,x in zip(*np.where(ring)):o[y,x,:3]=tint(near[y,x])
Image.fromarray(o,'RGBA').save(out);print(out,w,'by',tall,'ring',ring.sum(),'light on ring',(ring&(lum(o[...,:3].astype(float))>105)).sum())
