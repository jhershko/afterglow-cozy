"""Makes three more trees out of the pieces of Gemini's leafy puff tree: a tall one (2), a wide one (3) and a round one (4).
The tree is cut into its six puffs of leaves, its trunk and its two branches. Each new tree puts puffs in new places over a reshaped trunk.
Nothing is enlarged or shrunk, so leaves keep their size. A mirrored piece is lit again, so light always comes from the upper left.
usage: python3 tools/more_trees.py      (after tools/puff_trees.py, and then tools/misty_trees.py)"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from puff_trees import LUM,pink,deep,save
tree=np.asarray(Image.open(R+'/art/forest/tree-puff-1.png').convert('RGBA')).astype(float)
# where each puff is in the picture, traced along the dark creases between them
PUFFS=dict(
 top=[(30,27),(34,-2),(102,-2),(102,28),(97,29),(88,30),(82,29),(74,28),(71,27),(66,26),(63,27),(55,28),(53,29),(47,30),(44,28),(38,27)],
 left=[(-2,24),(30,25),(40,27),(44,29),(46,31),(46,33),(41,34),(38,36),(38,40),(34,41),(33,45),(31,48),(30,52),(30,58),(26,60),(19,62),(14,68),(10,71),(-2,70)],
 middle=[(47,31),(54,30),(56,28),(64,28),(66,27),(71,27),(73,29),(81,31),(89,32),(89,35),(95,36),(96,41),(100,42),(101,49),(102,51),(102,60),(90,60),(82,61),(76,65),(71,68),(65,69),(61,66),(59,63),(54,61),(49,59),(40,58),(31,58),(31,49),(34,47),(35,41),(39,40),(39,36)],
 right=[(90,31),(101,29),(104,27),(136,27),(136,70),(118,70),(112,65),(108,61),(103,60),(103,48),(101,46),(101,41),(97,40),(96,36),(90,35)],
 lowleft=[(14,71),(17,68),(22,63),(28,62),(31,59),(40,58),(50,60),(54,62),(60,65),(61,68),(64,71),(65,80),(61,86),(52,92),(44,94),(28,94),(18,89),(12,82)],
 lowright=[(70,70),(76,66),(83,61),(90,62),(109,62),(111,65),(117,69),(124,72),(124,82),(118,91),(106,97),(82,96),(76,90),(70,86)])
BLOSSOM=(tree[...,0]>tree[...,1]+16)&(tree[...,0]>190)
LINE=np.array((62,54,76.));EDGE=np.array((38,66,60.))
def shades(px):
    """The colors of a material from dark to light, so a piece can be made lighter or darker and keep its hues."""
    l=px@LUM;o=np.argsort(l);b=np.array_split(o,26);return np.array([l[i].mean() for i in b]),np.array([np.median(px[i],0) for i in b])
def paint(l,s):return np.stack([np.interp(l,s[0],s[1][:,k]) for k in range(3)],-1)
def soft(l,m,w):return N.gaussian_filter(np.where(m,l,0),w)/np.maximum(N.gaussian_filter(m.astype(float),w),1e-6)
def mirrored(p,s,w=7,keep=None):
    """A piece turned around, with the light put back where it was."""
    m=p[...,3]>0;l=p[...,:3]@LUM;low=soft(l,m,w);q=p[:,::-1].copy();mm=m[:,::-1];ok=mm if keep is None else mm&~keep[:,::-1]
    here=soft(np.where(m,low,0),m,2);fill=np.where(m,here,low);new=(l-low)[:,::-1]+np.where(m,fill,low[:,::-1]);q[ok,:3]=paint(new,s)[ok];return q
def puff(n):
    im=Image.new('L',tree.shape[1::-1],0);ImageDraw.Draw(im).polygon(PUFFS[n],fill=255);m=(np.asarray(im)>0)&(tree[...,3]>0);m&=~((tree[...,0]>tree[...,1]+20)&~BLOSSOM)
    lab,k=N.label(m);m=lab==1+np.argmax(N.sum(m,lab,range(1,k+1)));m=N.binary_opening(N.binary_fill_holes(m),np.ones((2,2)));y,x=np.nonzero(m);p=tree.copy();p[~m]=0;return p[y.min():y.max()+1,x.min():x.max()+1]
P={n:puff(n) for n in PUFFS}
leafpx=np.concatenate([p[(p[...,3]>0)&~((p[...,0]>p[...,1]+16)&(p[...,0]>190))][:,:3] for p in P.values()]);LEAF=shades(leafpx)
WOODPX=tree[92:150][(tree[92:150,:,3]>0)&(tree[92:150,:,0]>tree[92:150,:,1]+14)][:,:3];WOOD=shades(WOODPX)
def plain(p):
    """The same puff without its little blossoms."""
    f=(p[...,0]>p[...,1]+12)&(p[...,0]>176);f=N.binary_dilation(f)&(p[...,3]>0);q=p.copy();l=p[...,:3]@LUM;ok=(p[...,3]>0)&~f;q[f,:3]=paint(soft(l,ok,2.2),LEAF)[f]
    return q
def put(o,p,x,y,light=0,turn=False,blossoms=True):
    """Lays a puff on the tree: it shades what is behind it, mostly below and to the right, and gets a fine dark line around it."""
    p=p if blossoms else plain(p)
    if turn:p=mirrored(plain(p),LEAF)
    m=np.zeros(o.shape[:2],bool);full=np.zeros(o.shape);h,w=p.shape[:2];full[y:y+h,x:x+w]=p;m=full[...,3]>0;c=full[...,:3]
    if light:
        f=(c[...,0]>c[...,1]+12)&(c[...,0]>176);k=m&~f;full[k,:3]=paint(c@LUM+light,LEAF)[k]
    behind=o[...,3]>0;shade=np.zeros(m.shape)
    for d,a in((1,.62),(2,.45),(3,.3),(4,.16)):
        s=np.zeros_like(m);s[d:,d//2:]=m[:m.shape[0]-d,:m.shape[1]-d//2];shade=np.maximum(shade,a*s)
    shade=np.where(behind&~m,shade,0)[...,None];o[...,:3]=o[...,:3]*(1-shade)+LINE*shade
    around=N.binary_dilation(m)&~m;rim=m&N.binary_dilation(~m);o[m]=full[m];o[around&behind,:3]=LINE*.75+o[around&behind,:3]*.25
    free=rim&~N.binary_dilation(behind&~m);o[free,:3]=EDGE
    return o
# the trunk, with its branches, and the same trunk bare
body=tree[80:].copy();leaf=(body[...,1]>body[...,0]-14);leaf[40:]=False;body[leaf]=0;body[:14,:50]=0;body[:16,81:]=0
bare=body.copy();bare[:53,:51]=0;bare[:53,83:]=0
def nohole(b):
    """Fills the knot hole with plain wood from farther down the trunk."""
    q=b.copy();q[13:34,54:69,:3]=b[33:54,54:69,:3];return q
def turned(b):
    moss=(b[...,1]>b[...,0]-14)&(b[...,3]>0);return mirrored(b,WOOD,6,moss)
def trunk(tall,wide=1.,leaning=0,turn=False,hole=False):
    """A bare trunk of any height and width, with the same foot. leaning: how many pixels the top stands to the right of the foot."""
    b=bare if hole else nohole(bare);b=turned(b) if turn else b;w=b.shape[1];o=np.zeros((tall,w+40,4));foot=25;x=np.arange(w+40)
    a=np.nonzero(b[48,:,3])[0];l,r=a[0],a[-1];mid=(l+r)/2
    for y in range(tall):
        up=tall-foot-y
        if up<=0:row=b[b.shape[0]-tall+y];k=np.round((x-20-mid)/wide+mid).astype(int);ok=(k>=0)&(k<w);o[y,ok]=row[k[ok]];continue
        t=up/max(1,tall-foot);c=mid+20+leaning*t**1.2;half=(r-l)/2*wide*(1-.06*np.sin(t*3.1));row=b[52-abs((up-1)%38-19)];u=(x-c)/half;ok=abs(u)<=1;g=np.nonzero(row[:,3])[0]
        o[y,ok]=row[np.round(g[0]+(u[ok]+1)/2*(g[-1]-g[0])).astype(int)];k=np.nonzero(ok)[0];o[y,[k[0],k[-1]],:3]=(84,46,42)
    return o
def onto(w,h,b,x,y):
    o=np.zeros((h,w,4));H,W=b.shape[:2];a=np.zeros((h+H,w+2*W,4));a[y:y+H,W+x:W+x+W]=b;return a[:h,W:W+w]
def trim(o):
    y,x=np.nonzero(o[...,3]);return o[y.min():y.max()+1,x.min():x.max()+1]
def back(o,*where):
    """Deep shade inside the crown, so no sky shows between the puffs."""
    for n,x,y in where:put(o,P[n],x,y,light=-62,blossoms=False)
def tall():
    b=trunk(90,.8,6,turn=True);H=175;o=onto(112,H,b,-33,H-90);back(o,('middle',22,16),('top',24,36))
    put(o,P['lowleft'],36,0,light=8);put(o,P['right'],66,20,light=-3);put(o,P['left'],6,24,light=2);put(o,P['top'],26,32,light=-5,blossoms=False);put(o,P['lowright'],55,54,light=-3);put(o,P['lowright'],10,60,light=-5,turn=True)
    return trim(o)
def broad():
    b=nohole(body);H=150;o=onto(170,H,b,18,H-b.shape[0]);back(o,('middle',16,26),('middle',86,24),('middle',50,40),('top',50,46))
    put(o,P['right'],24,12,light=2,turn=True);put(o,P['left'],99,13,light=-4,turn=True);put(o,P['top'],50,0,light=3);put(o,P['left'],4,30,light=-1,blossoms=False);put(o,P['right'],122,30)
    put(o,P['middle'],49,23);put(o,P['lowleft'],28,54,light=-3);put(o,P['lowright'],86,54,light=-4)
    return trim(o)
def ball():
    """Lopsided on purpose: with a matching puff on each side, the two creases looked like a grumpy face."""
    b=trunk(54,.74);H=112;o=onto(106,H,b,-30,H-54);back(o,('middle',20,12),('top',22,22))
    put(o,P['right'],60,11,light=-2);put(o,P['top'],22,0,light=2);put(o,P['lowleft'],3,16,light=2);put(o,P['lowright'],37,27,light=-1);return trim(o)
if __name__=='__main__':
    for n,f in((2,tall),(3,broad),(4,ball)):
        o=f();save(o,f'forest/tree-puff-{n}');save(pink(o),f'valley/tree-puff-pink-{n}');save(deep(o),f'forest/tree-puff-deep-{n}');save(deep(o,.5),f'forest/tree-puff-shade-{n}');print(n,o.shape[1],o.shape[0])
