"""Gives a new picture the same colors as an approved one of the same kind, shade by shade. Leaves take leaf colors, bark takes bark colors.
usage: match_colors.py new.png approved.png out.png"""
import sys,numpy as np
from PIL import Image
n,a=[np.asarray(Image.open(f).convert('RGBA')).astype(float) for f in sys.argv[1:3]]
leaf=lambda p:(p[...,1]>p[...,0]*1.04)|((p[...,2]>p[...,0]*1.02)&(p[...,1]>p[...,0]*.85)&(p[...,:3].sum(-1)>150))
out=n.copy();lum=lambda p:p[...,0]*.3+p[...,1]*.59+p[...,2]*.11
for kind in (leaf,lambda p:~leaf(p)):
    N=(n[...,3]>0)&kind(n);A=(a[...,3]>0)&kind(a);ap=a[A][:,:3]
    if kind is not leaf:ap=ap[ap[:,1]<ap[:,0]*.82]                       # leave moss colors out of the bark
    order=ap[np.argsort(lum(ap))];cols=np.unique(n[N][:,:3],axis=0);L=np.sort(lum(n[N]))
    for c in cols:                                                       # a shade's place from dark to light picks the matching approved shade
        l=lum(c);q=(np.searchsorted(L,l-.01)+np.searchsorted(L,l+.01))/2/len(L);out[N&(n[...,:3]==c).all(-1),:3]=order[min(len(order)-1,int(q*len(order)))]
Image.fromarray(out.astype('uint8'),'RGBA').save(sys.argv[3])
