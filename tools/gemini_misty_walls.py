"""Makes the edge of the misty forest from Gemini's page of forest scenes. The entrance (bottom left) stands between two giant mushroom trees (top
left, and its mirror). The scenes are blended into one wide picture, under a canopy built from Gemini's own clumps of leaves so the top and the ends
are uneven like a real forest. The low roots (bottom right) are separate pictures that run along the front. Mushroom caps get a night glow."""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,shrink
A=np.asarray(Image.open(R+'/art/source/gemini/5-misty-forest-walls.png').convert('RGB')).astype(float);OUT=R+'/art/valley/';LUM=np.array([.3,.59,.11])
LINES=[(lambda n:n[1]>n[0]+2 and n[1]>n[2]-10,(30,60,52)),(lambda n:True,(58,36,48))];g=np.random.default_rng(6);DARK=(34,26,44)
def cut(x0,y0,x1,y1):o=shrink(A[y0:y1,x0:x1].copy(),1.5);return unfringe(o,LINES)[0]
def caps(o):
    c=o[...,:3];al=o[...,3]>0;red=al&(c[...,0]>160)&(c[...,0]>c[...,1]+62)&(c[...,2]>40);gold=al&(c[...,0]>180)&(c[...,1]>100)&(c[...,2]<c[...,1]-52)
    lab,n=N.label(N.binary_dilation(red|gold));s=N.sum(red|gold,lab,range(1,n+1));core=(red|gold)&np.isin(lab,[i+1 for i in range(n) if s[i]>14])
    cap=N.binary_fill_holes(N.binary_closing(core,iterations=3))&al&(c[...,0]>c[...,1]+18)&(c[...,0]>120);q=np.zeros_like(o);q[cap,:3]=255-(255-c[cap])*1.05;q[cap,3]=255;return q
def grass(o,depth,ends):
    """Ragged blades along the bottom edge instead of a straight cut."""
    h,w=o.shape[:2];yy=np.mgrid[0:h,0:w][0];x=np.arange(w);b=np.repeat(g.integers(0,depth,w//2+1),2)[:w]+g.random(w)*3+4*np.sin(x/23)+3*np.sin(x/9.3+1)+4+np.maximum(0,ends-np.minimum(x,w-1-x));o[yy>h-2-b[None,:],3]=0;return o
def save(o,name):Image.fromarray(o.clip(0,255).round().astype('uint8')).save(OUT+name+'.png')

# The leaf clumps: whole ones for the canopy, hanging ones for the places where two scenes meet.
L=A@LUM;leaf=(A[...,1]>A[...,0]+4)&(A[...,1]>A[...,2]+4)&(L>48)&(A[...,2]<150);m=N.binary_opening(N.binary_closing(leaf,iterations=3),iterations=4);lab,_=N.label(m)
def clump(x0,y0,x1,y1):
    l=lab[y0:y1,x0:x1];k=N.binary_fill_holes(l==np.bincount(l[l>0]).argmax());k=N.binary_dilation(np.pad(k,3),iterations=2);a=A[y0-3:y1+3,x0-3:x1+3].copy();a[~k]=(0,0,255);return shrink(a,1.5)
WHOLE=[clump(750,64,865,129),clump(85,74,189,154),clump(1152,79,1262,141)];HANG=[clump(197,46,345,154),clump(352,46,475,134)]
for o in HANG:                                        # Gemini cut these off flat at the top, so round them
    h,w=o.shape[:2];yy,xx=np.mgrid[0:h,0:w];o[yy<22*((xx-w/2)/(w/2))**2+2.5*np.sin(xx/2.6)+2,3]=0
def paste(c,o,x,y,shade=1,flip=False):
    """Puts a clump down with a dark edge below it, so clumps read as layers."""
    o=o[:,::-1] if flip else o;al=np.pad(o[...,3]>0,3);rim=N.binary_dilation(al,iterations=1)|np.roll(N.binary_dilation(al,iterations=1),2,0);x,y=int(x)-o.shape[1]//2-3,int(y)-3
    for k,col in((rim,None),(al,1)):
        ys,xs=np.nonzero(k);ok=(ys+y>=0)&(ys+y<c.shape[0])&(xs+x>=0)&(xs+x<c.shape[1]);ys,xs=ys[ok],xs[ok];c[ys+y,xs+x,:3]=DARK if col is None else o[ys-3,xs-3,:3]*shade+np.array(DARK)*(1-shade);c[ys+y,xs+x,3]=255

tree,mid=cut(43,43,629,377),cut(43,421,629,713);LAP,TOP=46,84;tw,mw=tree.shape[1],mid.shape[1];W=tw*2+mw-2*LAP;MX=tw-LAP;MY=TOP+36;H=max(TOP+tree.shape[0],MY+mid.shape[0]);c=np.zeros((H,W,4))
c[TOP:TOP+tree.shape[0],:tw]=tree;c[TOP:TOP+tree.shape[0],W-tw:]=tree[:,::-1]
xs=np.arange(mw);f=np.minimum(1,np.minimum(xs,mw-1-xs)/LAP);wob=N.gaussian_filter(g.random(mid.shape[:2]),3);wob=(wob-wob.min())/(wob.max()-wob.min());k=(f[None,:]>wob*.9+.03)&(mid[...,3]>0);c[MY:MY+mid.shape[0],MX:MX+mw][k]=mid[k]
k=np.zeros((H,W),bool);k[TOP+tree.shape[0]-3:,:]=1;c[k&((np.arange(W)<MX+10)|(np.arange(W)>MX+mw-10))[None,:],3]=0
# The canopy: crowns rise over each giant tree and dip over the entrance.
X=np.arange(W);crown=TOP-14-34*np.exp(-((X-tw*.5)/105)**2)-34*np.exp(-((X-(W-tw*.5))/105)**2)-16*np.exp(-((X-W/2)/60)**2)+6*np.sin(X/19.)+4*np.sin(X/8.+2)
inner=(X>24)&(X<W-25);yy=np.mgrid[0:H,0:W][0];fill=(yy>crown+24)&(yy<MY+14)&inner&(c[...,3]==0);c[fill,:3]=DARK;c[fill,3]=255
n=0
for row,(down,shade) in enumerate(((0,.72),(20,.86),(42,1))):
    x=14+row*17
    if row==2:                                        # hanging leaves go in before the front row, which covers their flat tops
        for x,y,i,fl in((MX+18,TOP+22,0,0),(MX+mw-22,TOP+22,0,1),(MX+70,TOP+34,1,1),(MX+mw-76,TOP+34,1,0)):paste(c,HANG[i],x,y,.94,fl)
    while x<W-8:
        y=crown[int(x)]+down+g.integers(-5,6);lower=MX+30<x<MX+mw-30
        if row<2 or g.random()<.8:paste(c,WHOLE[n%3],x,y+(14 if lower and row else 0),shade,g.random()<.5)
        x+=g.integers(36,48);n+=1
PAD=44;c=np.pad(c,((0,0),(PAD,PAD),(0,0)));W+=2*PAD;X=np.arange(W);MX+=PAD           # both ends turn into leafy bushes that spread out toward the ground
for s in(0,1):
    for shade,off in((.74,-16),(.88,2)):
        for i,y in enumerate(range(TOP-20,H-44,24)):x=PAD+8+off+g.integers(-9,10)+(i%2)*8-(y-TOP)*.1;paste(c,WHOLE[(i+s)%3],W-1-x if s else x,y+(off>0)*12,shade,bool(i%2))
hole=N.binary_fill_holes(c[...,3]>0)&(c[...,3]==0);c[hole,:3]=DARK;c[hole,3]=255
c=grass(calm(c,160),6,10);ys=np.nonzero(c[...,3].any(1))[0];c=c[ys[0]:];save(c,'entrance-misty-forest');save(caps(c),'entrance-misty-forest-glow')
ox,oy=MX,MY-ys[0];print('size',c.shape[1],c.shape[0],'entrance scene starts at',ox,oy)
o=grass(calm(cut(715,535,1301,713),128),7,18);h,w=o.shape[:2];yy,xx=np.mgrid[0:h,0:w];d=np.minimum(xx,w-1-xx)+2.5*np.sin(yy/3.1)+2*np.sin(yy/1.7);o[(d<26)&(yy<h-14-58*np.sqrt(np.clip(d,0,26)/26)),3]=0      # the ends slope down to the ground
lab2,n=N.label(o[...,3]>0);s=N.sum(o[...,3]>0,lab2,range(1,n+1))
for i in range(n):
    if s[i]<12:o[lab2==i+1]=0
for i in(0,1):
    q=o[:,::-1] if i else o;save(q,f'misty-roots-{i+1}');save(caps(q),f'misty-roots-{i+1}-glow')
print('roots',o.shape[1],o.shape[0])
