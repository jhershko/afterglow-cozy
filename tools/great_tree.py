"""Builds the great blossom tree from two Gemini pictures: a bare trunk, and four clumps of blossoms that are copied and overlapped into a crown,
farthest first. Clumps low down and to the right use darker shades of the same pinks, so the whole crown reads as one big round shape in the light.
usage: python3 tools/great_tree.py"""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe,calm,trim
from declutter import join
from simple_trunks import simple
LUM=np.array([.3,.59,.11]);SRC=R+'/art/source/gemini/';g=np.random.default_rng(3)
W,H=503,437;MID=252                                   # the same size as the old tree, so it fits the same spot
PINK=np.array([(132,38,84),(176,56,104),(216,92,128),(242,142,160),(252,186,186),(255,218,206)],float);EDGE=(84,28,66)
b=read(SRC+'10-great-tree-blossoms-2.png',4);b,_=unfringe(b,[(lambda n:True,EDGE)]);lab,n=N.label(b[...,3]>0);C=[]
for i,s in enumerate(N.find_objects(lab)):
    if (lab[s]==i+1).sum()>800:C.append((s[0].start//100,s[1].start,b[s]*(lab[s]==i+1)[...,None]))
C=[c[2] for c in sorted(C,key=lambda c:c[:2])];print('clumps',[c.shape[1::-1] for c in C])
def shades(o):
    """The picture as shade numbers: 0 for the outline, 1 to 5 from dark pink to pale. Stray pixels are joined to what's around them."""
    al=o[...,3]>0;l=o[...,:3]@LUM;k=np.zeros(al.shape,int);k[al]=1+np.searchsorted([126,152,186,212],l[al]);p=np.pad(al,1);rim=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);k=join(k,al,4);k[rim|(al&(l<75))]=0;return k,al
K=[shades(c) for c in C];PLAIN=[(np.where(k==0,0,join(np.where(k==0,2,k),al,34)),al) for k,al in K]                # PLAIN: without Gemini's little flower marks, which look like scribbles
MARK=[(k!=p)&al&(k<p) for (k,al),(p,_) in zip(K,PLAIN)]
c=np.zeros((H,W,4));gl=np.zeros((H,W,4));leaf=np.zeros((H,W),bool)
# behind everything: the dark inside of the crown, so no daylight shows between the clumps
yy,xx=np.mgrid[0:H,0:W].astype(float);inside=(((xx-MID)/178)**2+((yy-132)/92)**2<1)|(((xx-MID)/206)**2+((yy-178)/44)**2<1);c[inside]=(*(112,34,78),255)
t=read(SRC+'10-great-tree-trunk.png',4);t,_=unfringe(t,[(lambda n:True,(74,34,52))]);t,_=trim(t);tc=t[...,:3];green=tc[...,1]>tc[...,0]-4;heart=(np.abs(tc-np.array((76,34,66))).sum(2)<60);hy,hx=np.mgrid[0:t.shape[0],0:t.shape[1]];heart&=(abs(hx-t.shape[1]/2)<14)&(hy>112)&(hy<146)
t=simple(t,(t[...,3]>0)&~green&~heart,patch=14,times=2);t[green|heart]=calm(t,26)[green|heart];th,tw=t.shape[:2];x0=MID-tw//2;c[H-th:,x0:x0+tw]=t;print('trunk',tw,th)
def clump(i,x,y,dark,flip,plain):
    """Puts clump i down with its middle at x and its bottom at y. dark: how many shades darker."""
    k,al=(PLAIN if plain else K)[i];m=MARK[i]&(not plain);k,al,m=(q[:,::-1] if flip else q for q in(k,al,m));h,w=k.shape;ys,xs=np.nonzero(al);Y=ys+int(y)-h;X=xs+int(x)-w//2;ok=(Y>=0)&(Y<H)&(X>=0)&(X<W);ys,xs,Y,X=ys[ok],xs[ok],Y[ok],X[ok]
    v=k[ys,xs];c[Y,X,:3]=np.where(v[:,None]==0,EDGE,PINK[np.clip(v-dark,0,5)]);c[Y,X,3]=255;gl[Y,X]=0;leaf[Y,X]=1
    hang=(i==3)&(ys>h*.8)&(v>2);q=m[ys,xs]|hang;gl[Y[q],X[q]]=(*(255,206,222),255)
# The crown, farthest clumps first: kind of clump, across from the middle, bottom edge, shades darker
CROWN=[(2,-118,96,0),(2,126,100,1),(1,-66,86,0),(1,76,90,1),(0,4,74,0),
 (1,-168,150,0),(1,172,156,1),(0,-96,136,0),(0,104,142,1),(1,-28,138,0),(1,40,142,0),
 (2,-216,184,0),(2,220,190,1),(1,-140,194,0),(1,146,200,1),(1,-70,194,0),(1,78,198,1),(1,4,196,0),
 (1,-196,224,0),(1,200,230,1),
 (3,-176,270,1),(3,180,276,1),(0,-122,230,0),(0,128,236,1),(1,-44,236,0),(1,50,240,1),
 (3,-108,262,1),(3,114,268,1),(2,4,234,1)]
for n,(i,x,y,d) in enumerate(CROWN):clump(i,MID+x,y,d,bool(n%2),True)
al=c[...,3]>0;deep=N.binary_erosion(al,iterations=2);line=deep&(np.abs(c[...,:3]-np.array(EDGE)).sum(2)<3);c[line,:3]=(150,46,92)      # outlines inside the crown are softer
# a few small open flowers. They are pale by day and glow at night, like the tips of the hanging tassels
FLOWER=['.pp.','pyyp','pyyp','.pp.'];spots=[]
for _ in range(4000):
    X,Y=int(g.integers(20,W-24)),int(g.integers(60,262));v=c[Y:Y+4,X:X+4]
    if len(spots)>=34:break
    if not leaf[Y:Y+4,X:X+4].all() or (v[...,0]<v[...,1]+30).any() or (np.abs(v[...,:3]-np.array((150,46,92))).sum(2)<9).any() or (v@np.array([.3,.59,.11,0])>205).any() or any(np.hypot(X-a,(Y-b)*1.2)<30 for a,b in spots):continue
    spots.append((X,Y));gl[Y:Y+4,X:X+4]=0
    for dy,r in enumerate(FLOWER):
        for dx,q in enumerate(r):
            if q!='.':c[Y+dy,X+dx]=(*((255,244,232) if q=='p' else (255,214,120)),255);gl[Y+dy,X+dx]=(*((255,214,226) if q=='p' else (255,226,150)),255)
# shade under the crown, in one clean step
x=np.arange(W);low=np.array([np.nonzero(leaf[:,X])[0][-1] if leaf[:,X].any() else 0 for X in range(W)]);low=N.maximum_filter1d(low,9)
under=al&~leaf&(yy<low[None,:]+15+2*np.sin(xx/5));c[under,:3]=c[under,:3]*np.array((.66,.6,.74))
save=lambda o,n:Image.fromarray(o.clip(0,255).round().astype('uint8')).save(f'{R}/art/valley/{n}.png');save(c,'blossom-tree-great');save(gl,'blossom-tree-great-glow')
ys,xs=np.nonzero(al);print('size',W,H,'fills',xs.min(),ys.min(),xs.max(),ys.max())
