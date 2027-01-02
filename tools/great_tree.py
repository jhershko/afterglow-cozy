"""Builds the great blossom tree: Gemini's bare trunk, with a crown of big round masses. Where each mass stands, and its shape, comes from four clumps of
Gemini blossoms, as before. But each mass is now covered with overlapping petals, drawn one by one the way the Blossom cottage's roof is (the drawing
is in tools/cottage_style.py): a dark line, a dark root, streaks, and a pale lip. The petals take their light from the mass they belong to: pale and calm
toward the upper left, deep berry toward the lower right, so the big round shapes stay easy to see.
A few dozen tiny open flowers are pale by day and glow at night (the -glow picture).
usage: python3 tools/great_tree.py"""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe,calm,trim
from declutter import join
from simple_trunks import simple
from cottage_style import PETAL,Sheet,rim,ramp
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
S=Sheet(W,H);yy2,xx2=np.mgrid[0:H,0:W]
def clump(i,x,y,dark,flip):
    """Puts mass i down with its middle at x and its bottom at y, and covers it with petals, lowest row first. dark: how many shades darker."""
    k,al=PLAIN[i];al=N.binary_fill_holes(al[:,::-1] if flip else al);h,w=al.shape;x0,y0=int(x)-w//2,int(y)-h;M=np.zeros((H,W),bool);ys,xs=np.nonzero(al);Y,X=ys+y0,xs+x0;ok=(Y>=0)&(Y<H)&(X>=0)&(X<W);M[Y[ok],X[ok]]=1
    hang=i==3;bw=al[:int(h*.55)].any(0).sum();body=(h*.62 if hang else h);cx,cy=x0+w*.5,y0+body*.5;rx,ry=w*.5,body*.5
    d=N.distance_transform_edt(~M);wob=2*np.sin(xx/5+y)+1.5*np.sin(yy/4+x)                                                  # shade on the masses behind, in three steps, so this one stands out in front
    for reach in(15,9,4.5):q=leaf&~M&(d<reach+wob)&(S.k>=0);S.k[q]=np.where(S.line[q],np.minimum(S.k[q],1),2.2+np.maximum(S.k[q]-2.2,0)*.72)
    q=N.binary_opening(N.binary_erosion(M,iterations=6),np.ones((9,9)));S.k[q]=2;S.line[q]=0;leaf[M]=1;fx,fy=cx-rx*.08,y0+body*.14                                                                    # petals fall away from this spot near the top
    def light(px,py):
        u=(px-cx)/rx;v=(py-cy)/ry;s=u*.6+v*.8                                                                         # minus toward the upper left
        return np.interp(s,[-.7,-.15,.15,.5,.85],[1.6,1.1,0,-1.7,-3.2])-dark*.7
    todo=[];row=0;py=y0-4.                                                     # petal tips stand in shifted rows over the whole mass, never quite even
    while py<y0+h+SPACE[1]:
        px=x0-6.+(row%2)*SPACE[0]/2
        while px<x0+w+6:
            tx,ty=px+g.uniform(-2.6,2.6),py+g.uniform(-2.2,2.2);iy,ix=int(np.clip(ty,0,H-1)),int(np.clip(tx,0,W-1))
            if d_in(M,ix,iy):a=np.arctan2((ty-fy)*1.15,tx-fx);todo.append((np.hypot((tx-fx)/rx,(ty-fy)/ry*(1 if ty>fy else 2.2)),a,tx,ty))
            px+=SPACE[0]
        py+=SPACE[1];row+=1
    if hang:                                                                                                       # the hanging tips of the low masses: two or three petals, one above the other
        low=np.array([np.nonzero(al[:,q])[0][-1] if al[:,q].any() else 0 for q in range(w)]);top=N.maximum_filter1d(low,13);tips=[q for q in range(4,w-4) if low[q]==top[q] and low[q]>h*.72 and low[q-1]<low[q]]
        for q in tips:todo+=[(3+u*-.3,np.pi/2,x0+q+1.5+g.uniform(-1,1),y0+low[q]-u*12) for u in range(3)]
    for n,(r,a,px,py) in enumerate(sorted(todo,key=lambda q:-q[0])):                                                    # the outermost first, the ones nearest the top of the mass last
        d=np.degrees(a)%360;down=90+((d-90+180)%360-180)*.74;big=g.choice([.82,1,1.22],p=[.3,.45,.25]);wd=g.uniform(19,25)*big;ln=g.uniform(22,28)*big*(1 if np.sin(np.radians(down))>-.2 else .72);side=abs(np.sin(np.radians(down)))*wd/2+2;px=np.clip(px,side,W-side-1);py=np.clip(py,3,H)
        b=light(px,py)+g.uniform(-.2,.2);calm_=b>.5;late=n>=len(todo)-2
        deep=b<-1.2;S.petal(g,px,py,down+g.uniform(-16,16),ln,wd,b,lip=0 if deep else 2.3,veins=0 if deep else 1 if calm_ else 2,line=3.4 if calm_ else 2.2 if deep else 1.8,shadow=1 if deep else 2,streaks=.5 if calm_ or deep else 1,root=4.2 if late else 3.6 if calm_ or deep else 2.6)      # petals in the shade stay quiet: no pale edge, a soft line
def d_in(M,x,y):return M[max(0,y-3):y+1,max(0,x-2):x+3].any()
SPACE=(20,15.5)      # how far apart the petals stand, across and down
# The crown, farthest clumps first: kind of clump, across from the middle, bottom edge, shades darker
CROWN=[(2,-122,106,0),(2,128,112,1),(1,-66,94,0),(1,74,98,1),(0,4,86,0),
 (1,-164,154,0),(1,166,160,1),(0,-96,142,0),(0,102,148,1),(1,-28,144,0),(1,42,150,0),
 (2,-208,188,0),(2,206,196,1),(1,-138,198,0),(1,142,204,1),(1,-70,198,0),(1,78,204,1),(1,4,202,0),
 (1,-182,226,0),(2,188,230,1),
 (3,-146,268,1),(3,142,272,1),(0,-112,232,0),(0,118,238,1),(1,-44,238,0),(1,50,242,1),
 (3,-92,260,1),(2,98,252,1),(2,4,236,1)]
for n,(i,x,y,d) in enumerate(CROWN):clump(i,MID+x,y,d,bool(n%2))
leaf=S.k>=0;S.k[rim(leaf)]=0;p=S.picture(PETAL);c[leaf]=p[leaf]
# small open flowers: each has its own dark line, five pale petals and a gold middle. They glow at night
FLOWER=['..ooo..','.opppo.','oppqppo','opqyqpo','oppqppo','.opopo.','..o.o..'];TONE=dict(o=(174,66,98),p=(255,240,230),q=(255,206,204),y=(255,206,104));spots=[]
for _ in range(6000):
    X,Y=int(g.integers(12,W-20)),int(g.integers(24,262))
    if len(spots)>=36:break
    if not leaf[Y-3:Y+10,X-3:X+10].all() or not 3<S.k[Y:Y+7,X:X+7].mean()<6.4 or any(np.hypot(X-a,(Y-b)*1.1)<40 for a,b in spots):continue
    spots.append((X,Y))
    for dy,r in enumerate(FLOWER):
        for dx,q in enumerate(r):
            if q!='.':
                c[Y+dy,X+dx]=(*TONE[q],255)
                if q!='o':gl[Y+dy,X+dx]=(*((255,214,226) if q!='y' else (255,226,150)),255)
print('flowers',len(spots));al=c[...,3]>0
# shade under the crown, in one clean step
x=np.arange(W);low=np.array([np.nonzero(leaf[:,X])[0][-1] if leaf[:,X].any() else 0 for X in range(W)]);low=N.maximum_filter1d(low,9)
under=al&~leaf&(yy<low[None,:]+15+2*np.sin(xx/5));c[under,:3]=c[under,:3]*np.array((.66,.6,.74))
save=lambda o,n:Image.fromarray(o.clip(0,255).round().astype('uint8')).save(f'{R}/art/valley/{n}.png');save(c,'blossom-tree-great');save(gl,'blossom-tree-great-glow')
ys,xs=np.nonzero(al);print('size',W,H,'fills',xs.min(),ys.min(),xs.max(),ys.max())
