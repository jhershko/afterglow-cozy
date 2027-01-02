"""Checks whether a picture is as calm as the cottages, or busy in the way AI pictures are. The limits come from measuring the three cottages
and the valley trees. They find speckle, mushy detail and dull light. They can't tell whether the design itself is too crowded: look for that.
usage: python3 tools/art_check.py art/valley/some-picture.png ...     (no names: checks the big things in the valley)"""
import sys,os
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=sys.argv[1:] or [R+'/art/'+n+'.png' for n in('village/cottage-blossom','village/cottage-toadstool','village/cottage-acorn','forest/tree-mature-1','valley/blossom-tree-great','valley/entrance-misty-forest','valley/entrance-royal-lake-angled','valley/entrance-firefly-hollow-angled','valley/valley-gate-door','lake/lake-leaves-1')]
print(f"{'':34}{'stray pixels':>13}{'patch size':>12}{'brightest':>11}")
for f in F:
    a=np.asarray(Image.open(f).convert('RGBA')).astype(int);al=a[...,3]>0;c=a[...,:3];q=c//12;k=q[...,0]*4096+q[...,1]*64+q[...,2];k[~al]=-1      # colors a hair apart count as one
    s=[]
    for v in np.unique(k[al]):l,m=N.label(k==v);s+=list(N.sum(k==v,l,range(1,m+1)))
    s=np.array(s);same=sum((np.roll(k,d,x)==k).astype(int) for d,x in((1,0),(-1,0),(1,1),(-1,1)));stray=(al&(same==0)).sum()/al.sum()*100;patch=(s**2).sum()/al.sum();top=np.percentile((c@np.array([.3,.59,.11]))[al],95)
    bad=[w for t,w in((stray>20,'too much speckle'),(patch<20,'patches too small')) if t];print(f"{os.path.basename(f)[:-4]:34}{stray:>12.0f}%{patch:>12.0f}{top:>11.0f}   {', '.join(bad) or 'calm'}")
