"""Gives the mature trees simpler trunks: the same shapes, but the bark is a few bold patches in five flat browns, like the great blossom tree's.
The trees as they were are kept in art/source/trees/. usage: python3 tools/simple_trunks.py      (then run tools/misty_forest.py, which uses them)"""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from declutter import smooth,join
LUM=np.array([.3,.59,.11]);BARK=np.array([(70,36,56),(102,54,62),(138,78,70),(174,106,82),(208,144,104)],float);EDGE=(58,26,48)
def simple(a,bark,patch=9,times=2,keep=None):
    """bark: which pixels are trunk. keep: pixels that stay as they are, like a hollow."""
    o=a.copy();al=a[...,3]>0;c=smooth(a[...,:3].astype(float),bark,times);l=c@LUM;k=np.zeros(al.shape,int);k[bark]=np.searchsorted(np.percentile((a[...,:3]@LUM)[bark],[24,48,74,92]),l[bark]);k=join(k,bark,patch);o[bark,:3]=BARK[k[bark]]
    p=np.pad(al,1);rim=bark&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);o[rim,:3]=EDGE
    if keep is not None:o[keep]=a[keep]
    return o
if __name__=='__main__':
    for n,crown in(('forest/tree-mature-1',110),('forest/tree-mature-1-hollow',110),('forest/tree-forked-1',0),('valley/tree-blossom-1',110),('valley/tree-blossom-forked-1',0)):
        a=np.asarray(Image.open(f'{R}/art/source/trees/{os.path.basename(n)}.png').convert('RGBA')).astype(float);c=a[...,:3];al=a[...,3]>0;yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
        g=np.asarray(Image.open(R+'/art/source/trees/'+('tree-forked-1' if 'forked' in n else 'tree-mature-1')+'.png').convert('RGBA')).astype(float)      # the green tree tells leaves and bark apart, for the pink one too
        leaf=g[...,1]>g[...,0]-2;moss=leaf&(yy>(145 if not crown else 112))&((abs(xx-68)<32)|(yy>140));bark=al&(~leaf|moss);l,m=N.label(bark,np.ones((3,3)));bark=l==1+np.argmax(N.sum(bark,l,range(1,m+1)))
        keep=None
        if 'hollow' in n:d=al&(np.abs(a[...,:3]-g[...,:3]).sum(2)>30)&(yy>110);keep=N.binary_opening(N.binary_fill_holes(N.binary_closing(d,iterations=2)),iterations=1)
        Image.fromarray(simple(a,bark,keep=keep).clip(0,255).round().astype('uint8')).save(f'{R}/art/{n}.png');print(n,int(bark.sum()))
