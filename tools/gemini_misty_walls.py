"""Makes the edge of the misty forest: one wide picture that reaches past the top of the map, with a stone outcrop at each end.
Run it with no arguments and it makes the picture and its night glow again, and writes their numbers into game/things.json.

It is painted the way a painter would, farthest first, on one big canvas whose top left corner is a fixed spot on the map:
  1. darkness with dim leaves, so the whole width shares one background
  2. two of Gemini's scenes, each kept whole so that every trunk keeps its own roots and branches: the tree with the shelf mushrooms on the left,
     the twisted mossy tree on the right. Each brings its own misty trees in the distance.
  3. Gemini's mushroom clearing in the middle. It is cut out along the outer side of its own trees, so where two scenes meet there is always a
     trunk, a fern or a bunch of leaves in front of the next scene, never a straight edge.
  4. the crowns: whole bunches of leaves cut from Gemini's trees. Above each tree hang only bunches from that same tree, lowest first, up past
     the top of the map.
  5. the two outcrops, made from the stone cliff Gemini drew for the valley gate: a high cliff at the back that leaves the top of the map, a
     lower one in front of it, a step down on the far side, and boulders at the foot.
  6. the low roots along the front, a few roots painted here pixel by pixel, mushrooms that have crept onto the stone, and grass at the foot.
Each layer has its own block below, and the positions are in map pixels (32 to a tile)."""
import os,sys,re,json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,shrink
OUT=R+'/art/valley/';LUM=np.array([.3,.59,.11])

# ---------------------------------------------------------------- numbers to play with (map pixels)
LEFT,WIDE,TALL=3212,1640,346                          # the canvas: its left edge on the map, and its size. Its top is the top of the map
DOOR=(4032,278)                                       # the middle of the doorway
GATE=(DOOR[0]-201,DOOR[1]-172)                        # top left corner of the mushroom clearing
SHELF=(GATE[0]-371,74);TWIST=(GATE[0]+372,82)         # and of the two big trees
ROOTS=(SHELF[0]-6,207)                                # the low roots in front of the left tree
DARK=np.array((47,28,53));LINE=(52,32,52);STONE=(62,44,54)
MEADOW=[(88,134,75),(108,154,77),(122,165,83),(136,178,87),(165,197,107)]
MOSS=[(38,52,56),(48,70,58),(62,90,60),(80,114,64),(98,134,70),(112,150,76)]

# ---------------------------------------------------------------- Gemini's pictures at game size
def load(name):return np.asarray(Image.open(f'{R}/art/source/gemini/{name}.png').convert('RGB')).astype(float)
A,B=load('5-misty-forest-walls'),load('3-valley-gate-ideas')
EDGES=[(lambda n:n[1]>n[0]+2 and n[1]>n[2]-10,(30,60,52)),(lambda n:True,(58,36,48))]
def scene(x0,y0,x1,y1):return unfringe(shrink(A[y0:y1,x0:x1].copy(),1.5),EDGES)[0]
shelf,twist,gate,roots=scene(43,43,629,377),scene(715,43,1301,377),scene(43,421,629,713),scene(715,535,1301,713)
for o in(shelf,twist,gate):o[:2,:,3]=o[:,:2,3]=o[:,-2:,3]=o[-2:,:,3]=0      # the blue background stained the outermost pixels
rock=shrink(B[40:406,608:1124].copy(),1.2);q=rock[...,:3];rock[(rock[...,3]>0)&(q[...,2]>q[...,0]+8)&(q[...,2]>q[...,1]+8),:3]=STONE;rock=calm(rock,110)

# ---------------------------------------------------------------- tools
art=np.zeros((TALL,WIDE,4));rng=np.random.default_rng(11)
def dot(x,y,c):
    x=int(round(x))-LEFT;y=int(round(y))
    if 0<=x<WIDE and 0<=y<TALL:art[y,x,:3]=c;art[y,x,3]=255
def stick(o,x,y):
    """Lays a cut-out on the canvas with its top left corner at x, y on the map."""
    ys,xs=np.nonzero(o[...,3]);X,Y=xs+int(x)-LEFT,ys+int(y);k=(X>=0)&(X<WIDE)&(Y>=0)&(Y<TALL);art[Y[k],X[k]]=o[ys[k],xs[k]]
def polygon(o,points):
    h,w=o.shape[:2];m=Image.new('L',(w*3,h*3));ImageDraw.Draw(m).polygon([(x*3+1,y*3+1) for x,y in points],fill=1);return np.asarray(m)[1::3,1::3]>0
def smooth(seed,shape,size):
    n=N.gaussian_filter(np.random.default_rng(seed).random(shape),size);return (n-n.min())/(n.max()-n.min())
def rim(m):p=np.pad(m,1);return m&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])
def big(m,least):lab,n=N.label(m,np.ones((3,3)));s=N.sum(m,lab,range(1,n+1));return np.isin(lab,1+np.nonzero(np.asarray(s)>=least)[0])
def cut(src,points,line=None,wobble=0,least=12,seed=3):
    """Cuts a piece out along corner points. wobble nibbles at the edge so it is never a ruled line; line is the color of a new outline."""
    o=src.copy();m=polygon(o,points)&(o[...,3]>0)
    if wobble:m&=N.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]>smooth(seed,m.shape,1.6)*wobble
    m=big(N.binary_opening(m,np.ones((2,2))),least);o[~m]=0;ys,xs=np.nonzero(m);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    if line is not None:e=rim(o[...,3]>0);o[e,:3]=line
    return o
def leaves(src,x0,y0,x1,y1):
    """A whole bunch of leaves, cut out leaf by leaf. Where Gemini's frame cut it off flat, it is rounded like the top of a crown."""
    o=src[y0:y1,x0:x1].copy();c=o[...,:3];m=(c[...,1]>c[...,0]+5)&(c@LUM>45)&(o[...,3]>0);h,w=m.shape;v,u=np.mgrid[0:h,0:w];u=abs(u/(w-1)*2-1);v=np.maximum(0,1-v/(h*.62))
    m&=u**2.4+v**2.2<1.06-.34*smooth(x0+y0,m.shape,1.7);yy=np.mgrid[0:h,0:w][0];m&=h-1-yy>9*smooth(x0+9,m.shape,1.4);m=N.binary_closing(np.pad(m,2),np.ones((2,2)))[2:-2,2:-2];lab,n=N.label(m);s=N.sum(m,lab,range(1,n+1));o[lab!=1+int(np.argmax(s))]=0
    ys,xs=np.nonzero(o[...,3]);return o[ys.min():ys.max()+1,xs.min():xs.max()+1]
def bunch(o,x,y,far=0,flip=False):
    """Hangs leaves with their middle at x and their top at y. far: 0 is near and lit, 1 is lost in the dark. A thin dark edge keeps bunches apart."""
    o=(o[:,::-1] if flip else o).copy();o[...,:3]=o[...,:3]*(1-far)+np.array((37,48,64))*far
    k=np.pad(o[...,3]>0,2);e=N.binary_dilation(k)|np.roll(N.binary_dilation(k),1,0);r=np.zeros((*k.shape,4));r[e]=(*DARK,255);r[2:-2,2:-2][o[...,3]>0]=o[o[...,3]>0];stick(r,round(x-o.shape[1]/2)-2,y-2)
def blades(x,y,tall,colors):
    """A little fan of grass with its foot at x, y."""
    for d in(-2,-1,0,1,2):
        for q in range(max(1,rng.integers(2,tall+1)-abs(d))):dot(x+d+(q>2)*np.sign(d),y-q,colors[min(len(colors)-1,q//2+(d==0))])
BARK=((158,106,78),(128,84,70),(104,66,64),(78,48,58));DIM=((122,84,74),(104,70,70),(86,56,64),(66,42,58))
def root(points,w0,w1,moss=0,bark=BARK):
    """Paints a root along a curve, w0 pixels thick where it grows out of a trunk (no outline there) and w1 at its tip, lit from above like Gemini's."""
    P=np.array(points,float);t=np.linspace(0,1,len(P));T=np.linspace(0,1,900);X=N.gaussian_filter1d(np.interp(T,t,P[:,0]),38,mode='nearest');Y=N.gaussian_filter1d(np.interp(T,t,P[:,1]),38,mode='nearest')
    X=X+(P[0,0]-X[0])*(1-T)+(P[-1,0]-X[-1])*T;Y=Y+(P[0,1]-Y[0])*(1-T)+(P[-1,1]-Y[-1])*T;W=w0+(w1-w0)*T**1.2;W=W*(1+.12*np.sin(T*17+P[0,0]))
    x0,y0=int(X.min()-w0-3),int(Y.min()-w0-3);x1,y1=int(X.max()+w0+4),int(Y.max()+w0+4);yy,xx=np.mgrid[y0:y1,x0:x1];d=np.hypot(xx[...,None]-X,yy[...,None]-Y)-W/2;i=d.argmin(2);near=d.min(2)
    dx,dy=np.gradient(X),np.gradient(Y);L=np.hypot(dx,dy)+1e-9;nx,ny=-dy/L,dx/L;s=np.sign(nx*-.35+ny*-1+1e-6);side=((xx-X[i])*nx[i]+(yy-Y[i])*ny[i])*s[i]/(W[i]/2+.01)      # +1 on the lit side
    grain=np.sin(side*5+i/23.)+.5*np.sin(i/9.)
    for j,k in zip(*np.nonzero(near<1)):
        if i[j,k]<60 and (near[j,k]>=-.3 or i[j,k]==0):continue
        v=side[j,k]+.22*grain[j,k]
        c=LINE if near[j,k]>=0 and W[i[j,k]]>1.6 else bark[0] if v>.62 else bark[1] if v>.1 else bark[2] if v>-.45 else bark[3]
        if moss and v>.25 and np.sin(i[j,k]/31.+P[0,1])>1-moss*2 and c!=LINE:c=(126,136,72) if v>.7 else (88,106,64)
        dot(xx[j,k],yy[j,k],c)

# ---------------------------------------------------------------- 1 and 2: darkness, then the two scenes with the great trees
X0,X1=SHELF[0]-30,TWIST[0]+420
for x in range(X0,X1):
    for y in range(0,296):dot(x,y,DARK)
stick(shelf,*SHELF);stick(twist,*TWIST)

# ---------------------------------------------------------------- 3: the mushroom clearing, cut out along its own trees
c=gate[...,:3];h,w=gate.shape[:2];yy,xx=np.mgrid[0:h,0:w]
inside=polygon(gate,[(34,0),(28,30),(16,46),(4,55),(9,62),(13,72),(14,86),(17,100),(10,106),(12,114),(22,122),(16,134),(6,142),(10,154),(22,160),(16,176),(24,194),(366,194),(374,182),(368,168),(372,150),(378,140),(372,126),(364,112),(367,98),(372,84),(375,70),(372,58),(360,44),(350,20),(346,0)])
near=N.distance_transform_edt(~inside);inside=near<1+smooth(5,inside.shape,1.5)*3
lit=(c@LUM>50)&((c[...,1]>c[...,0]+8)|(c[...,0]>c[...,2]+6));lit=big(lit|inside,500)                  # leaves, fern tips and twigs that reach out past that line stay whole
lit&=~((xx<24)&(yy>74)&(yy<104))                                                                       # but not the twig that came from outside Gemini's frame
o=gate.copy();o[~((inside|lit)&(gate[...,3]>0))]=0;stick(o,*GATE)

# ---------------------------------------------------------------- 4: the crowns
S1,S2,S3,S4=leaves(shelf,18,17,108,104),leaves(shelf,98,2,201,84),leaves(shelf,198,2,302,64),leaves(shelf,288,18,366,100)
T1,T2,T3,T4=leaves(twist,16,10,100,70),leaves(twist,98,2,186,40),leaves(twist,203,2,299,38),leaves(twist,282,22,372,74)
G1,G2,G3,G4=leaves(gate,99,2,146,32),leaves(gate,228,2,302,34),leaves(gate,328,12,388,56),leaves(gate,2,2,64,52)
def crown(x,y,kinds,wide=1,far=0):
    """One rounded crown: dim bunches low and at the back, lit ones on top of it. x, y is its middle."""
    for dx,dy,f in((-46,14,.52),(44,16,.5),(-12,24,.46),(18,20,.5),(-30,-6,.3),(30,-4,.26),(0,6,.2),(-6,-16,.0)):
        o=kinds[rng.integers(len(kinds))];bunch(o,x+dx*wide+rng.integers(-5,6),y+dy-o.shape[0]//2+rng.integers(-3,4),far+(1-far)*f,rng.random()<.5)
for x in range(X0-10,X1,37):                          # far leaves first, hardly more than shapes
    for y in(-22,8,34):bunch((S1,T1,S4,T4,G3)[rng.integers(5)],x+rng.integers(-9,10),y+rng.integers(-8,9),.68,rng.random()<.5)
CROWNS=dict(shelf=[S1,S2,S3,S4],twist=[T1,T4,T2,T3],gate=[G2,G3,G4,G1])
g=GATE[0]                                             # which tree, middle (across, down), width, how far back. Highest first: the lower ones hang in front
for k,x,y,wide,far in(
  ('shelf',g-372,-4,1.1,.3),('shelf',g-262,-10,1.1,.22),('shelf',g-150,-8,1.1,.25),('shelf',g-40,-12,1,.3),('gate',g+60,-6,1.1,.2),('gate',g+165,-12,1.1,.28),('gate',g+268,-6,1.1,.22),
  ('twist',g+372,-10,1.1,.3),('twist',g+478,-6,1.1,.22),('twist',g+590,-12,1.1,.25),('twist',g+700,-4,1.1,.3),('twist',g+790,-4,1,.3),
  ('shelf',g-320,34,1,.1),('shelf',g-205,26,1.1,.08),('shelf',g-92,36,1,.14),('gate',g+10,40,1,.12),('gate',g+112,36,1,.08),('gate',g+218,32,1.1,.14),('gate',g+318,40,1,.08),
  ('twist',g+424,38,1,.12),('twist',g+534,28,1.1,.06),('twist',g+648,34,1.1,.1),('twist',g+752,38,1,.14),
  ('shelf',g-376,70,.8,.1),('shelf',g-266,68,.9,.0),('shelf',g-146,64,.9,.0),('shelf',g-36,74,.8,.1),('gate',g+58,84,.9,.0),('gate',g+150,72,.9,.1),('gate',g+248,74,.9,.1),('gate',g+340,84,.9,.0),
  ('twist',g+432,76,.8,.1),('twist',g+522,72,.9,.0),('twist',g+628,70,.9,.0),('twist',g+722,78,.8,.1)):crown(x,y,CROWNS[k],wide,far)
# ---------------------------------------------------------------- 5: the outcrops
SEAMS=dict(                                           # Gemini's rock columns: left seam, right seam (in the rock picture)
 tall =([(97,48),(95,90),(97,138)],[(153,48),(155,118),(146,138)]),
 neat =([(152,50),(156,90),(158,118)],[(198,50),(197,106),(190,112),(170,122)]),
 pale =([(199,46),(197,85),(200,104)],[(249,46),(248,100),(242,106)]),
 fern =([(249,46),(249,96),(258,116),(274,133)],[(298,46),(297,80),(295,118),(290,133)]),
 block=([(299,48),(296,90),(297,122),(300,140)],[(341,48),(338,95),(338,128),(326,142)]),
 dark =([(364,48),(366,80),(359,100),(350,142)],[(419,46),(416,90),(411,130),(411,142)]),
 edge =([(4,46),(12,80),(14,112),(14,130)],[(58,46),(57,95),(66,118),(66,130)]))
def column(name,x,foot,shade=1,flip=False):
    """One rock column with its left side at x and its foot at 'foot'. Returns where its right side is."""
    l,r=SEAMS[name];o=cut(rock,l+r[::-1],STONE);h,w=o.shape[:2];top=smooth(len(name)+x,(1,w),4)[0]*9;ys,xs=np.mgrid[0:h,0:w];o[ys<top[None,:],3]=0;k=(ys<top[None,:]+2)&(xs>1)&(xs<w-2);o[k,:3]=o[np.minimum(h-1,ys+3),xs,:3][k];o[...,:3]=o[...,:3]*np.array((shade,shade*.97,shade*1.02));o=o[:,::-1] if flip else o;stick(o,x,foot-o.shape[0]);return x+o.shape[1]-3
LA=[(0,0),(160,0),(151,38),(156,62),(150,84),(155,104),(157,118),(147,138),(143,166),(138,174),(139,232),(144,250),(141,266),(118,270),(104,270),(90,272),(78,268),(40,268),(18,262),(0,262)]      # the left half of Gemini's cliff, without the gate
RB=[(252,0),(257,40),(249,62),(254,82),(248,100),(257,116),(268,130),(278,142),(285,166),(287,176),(287,212),(279,230),(276,258),(290,266),(312,266),(322,272),(340,274),(384,274),(400,262),(424,262),(430,0)]      # and the right half
PILE=[(18,264),(22,244),(34,226),(44,214),(60,206),(92,204),(108,214),(117,240),(112,262),(104,271),(86,271),(74,268),(40,268)]
CRAG=[(312,262),(306,246),(314,222),(322,204),(330,192),(350,184),(380,186),(392,196),(398,214),(414,218),(421,246),(412,262),(384,272),(340,273),(322,272)]
pile,crag=cut(rock,PILE,STONE,2.5),cut(rock,CRAG,STONE,2.5)
stepA=cut(rock,[(0,0),(54,0),(57,46),(56,95),(66,118),(68,150),(76,176),(64,188),(56,212),(28,222),(4,222)],STONE,1.5)      # narrow pieces for the steps down
stepB=cut(rock,[(346,0),(430,0),(430,215),(392,212),(380,196),(352,190),(344,150),(352,120),(362,90),(362,46)],STONE,1.5)
mainA,mainB=cut(rock,LA,STONE),cut(rock,RB,STONE)
EL=SHELF[0]+26                                        # where the left outcrop ends and the forest begins
ER=TWIST[0]+352                                       # where the forest ends and the right outcrop begins
h,w=roots.shape[:2];yy,xx=np.mgrid[0:h,0:w]
def log(x0,x1,foot,slope0=0,slope1=0):
    """A stretch of the low roots. slope: over how many pixels an end comes down to the ground."""
    o=roots.copy();d=np.minimum((xx-x0)/max(1,slope0),(x1-xx)/max(1,slope1))+(smooth(8,xx.shape,1.8)-.5)*.5;m=(o[...,3]>0)&(xx>=x0)&(xx<=x1)&(yy>h-4-foot-(h*np.sqrt(np.clip(d,0,1))*.95)*(d>0)*1.2)&(d>-.05)
    dirt=(o[...,0]>o[...,1]+12)&(yy>102)&(xx>120)&(xx<240);o[dirt,:3]=np.array(MOSS)[(2+(xx*7+yy*3)%3)[dirt]];m&=yy<h-3-foot;o[~big(m,40)]=0;return o
stick(log(214,386,4,0,40)[:,::-1],TWIST[0]+238,206)   # the right end of the low roots, turned around; its far end disappears behind the stone
def backing(x0,x1,foot):                              # deep shade behind the columns, so no gap shows anything else
    for x in range(x0,x1):
        for y in range(0,foot):dot(x,y,(70,50,62))
x=EL-212;backing(x+12,EL-8,70)
column('tall',x+2,30,.84,True);column('dark',x+2,118,.84,True);x+=52
for n,m,f,d in(('pale','block',66,0),('block','neat',80,0),('tall','dark',76,1)):column(m,x,12,.84);x=column(n,x,f,.84,d)-2
for X in range(EL-160,EL-138):                        # deep shade where the step stands against the higher rock
    for y in range(60,250):dot(X,y,(70,50,62))
stick(stepB[:,::-1],EL-210,98)
stick(mainA,EL-mainA.shape[1],322-mainA.shape[0])
stick(crag[:,::-1],EL-236,326-crag.shape[0])
x=ER+4;backing(x+4,ER+196,70)
for X in range(ER+158,ER+180):                        # and here
    for y in range(60,262):dot(X,y,(70,50,62))
for n,m,f,d in(('block','tall',78,1),('neat','block',66,0),('fern','dark',76,1)):column(m,x,12,.84);x=column(n,x,f,.84,d)-2
column('dark',x,30,.84);column('tall',x-2,112,.84,True);column('dark',ER+166,42,.84,True);column('edge',ER+168,112,.84,True)
stick(stepA[:,::-1],ER+150,92)
stick(mainB,ER,324-mainB.shape[0])
stick(pile[:,::-1],ER+152,322-pile.shape[0])
C=LEFT                                                # from here on, some across positions are on the canvas
# roots that creep onto the stone; they grow out of the nearest trees
for P,a,b in(([(300,262),(276,238),(256,232),(242,246),(236,268),(224,282)],9,2),([(258,233),(246,224),(232,232)],4,1.5),([(292,236),(270,216),(254,214),(246,200)],6,1.5),
             ([(1342,236),(1364,230),(1384,232),(1400,244),(1410,264),(1428,276)],9,2),([(1386,232),(1402,224),(1416,230)],5,1.5),([(1350,206),(1372,196),(1390,202),(1402,214)],5,1.5)):root([(x+C,y) for x,y in P],a,b,.12,DIM)

# ---------------------------------------------------------------- 6: along the front
stick(log(0,372,4,8,34),*ROOTS)
def small(src,x0,y0,x1,y1,red=16):
    """A mushroom with its stem, cut out along its outline."""
    o=src[y0:y1,x0:x1].copy();c=o[...,:3];m=(c[...,0]>c[...,1]+red)&(c@LUM>72)|(c@LUM>150);m=big(m,8);m=N.binary_fill_holes(N.binary_closing(np.pad(m,3),iterations=2))[3:-3,3:-3];lab,n=N.label(m);s=N.sum(m,lab,range(1,n+1));m=lab==1+int(np.argmax(s))
    m=np.pad(m,1);o=np.pad(o,((1,1),(1,1),(0,0)));e=N.binary_dilation(m)&~m;o[~(m|e)]=0;o[e]=(*LINE,255);return o
M=dict(red=small(gate,84,129,101,159),red2=small(gate,104,153,121,181),gold=small(gate,236,125,259,153),shelf1=small(shelf,139,146,172,166,50),shelf2=small(shelf,147,129,170,143,50),shelf3=small(shelf,175,127,187,134,50),shelf4=small(shelf,165,165,187,174,50))
def stand(n,x,y,flip=False):o=M[n][:,::-1] if flip else M[n];stick(o,round(x-o.shape[1]/2),y-o.shape[0])
# the twisted tree's roots, which Gemini's frame cut off, run on into the grass
for P,a,b in(([(66,214),(54,224),(38,229)],9,2),([(126,212),(114,224),(94,231)],11,2),([(152,213),(158,224),(154,234)],9,2),([(212,212),(206,226),(188,234)],12,2),([(238,212),(250,224),(270,231)],11,2),([(290,214),(306,223),(322,225)],9,2)):root([(x+TWIST[0],y+TWIST[1]) for x,y in P],a,b,.15)
# leaves of the last trees hang over the stone
for o,x,y,f in((S4,246,-34,.35),(S1,272,-30,.15),(S1,264,18,.3),(S4,286,34,.1),(T4,1392,-30,.3),(T1,1366,-26,.15),(T1,1382,14,.3),(T4,1358,30,.1),(S2,276,52,.38),(S3,262,40,.2),(T2,1348,70,.35),(T3,1356,58,.15)):bunch(o,x+C,y,f)
# and mushrooms have followed them
for n,x,y,f in(('red',226,103,0),('red2',216,97,1),('shelf1',248,178,1),('shelf2',236,214,0),('gold',1408,92,0),('red2',1424,98,0),('shelf2',1400,160,1),('shelf1',1394,182,1)):stand(n,x+C,y,bool(f))

# the foot of it all: where the picture ends, at each place across the canvas
FOOT=[(0,318),(40,318),(70,327),(140,328),(200,323),(300,322),(420,319),(540,321),(610,316),(640,305),(700,301),(770,302),(870,302),(920,303),(980,308),(1060,311),(1200,313),(1300,313),(1340,319),(1420,324),(1500,326),(1600,322),(1640,318)]
fx=np.arange(WIDE);foot=np.interp(fx,*zip(*FOOT))+2.5*np.sin(fx/13.)+1.5*np.sin(fx/5.3+1)+2.5*np.sin(fx/37.);ROAD=(206,160,128)
def plant(x0,y0,x1,y1,src,light=58):
    """Something green, cut out leaf by leaf, with a thin dark edge."""
    o=np.pad(src[y0:y1,x0:x1],((2,2),(2,2),(0,0)));c=o[...,:3];m=(c[...,1]>c[...,0]+4)&(c@LUM>light)&(o[...,3]>0);m=big(N.binary_closing(m,np.ones((2,2))),14);e=N.binary_dilation(m)&~m;o[~(m|e)]=0;o[e]=(36,52,54,255);return o
FERN,LEAFY,BROAD,TWIG=plant(0,104,97,188,gate),plant(354,195,388,220,shelf,70),plant(2,196,38,220,shelf,70),plant(326,178,354,206,twist)
FERN2=plant(338,122,388,182,gate);STONES=cut(roots,[(327,104),(329,94),(340,90),(344,82),(356,79),(366,86),(374,96),(370,106),(340,107)],LINE)
ROCK1,ROCK2=cut(rock,[(53,264),(54,249),(66,244),(82,247),(86,262),(80,271),(58,271)],STONE,2),cut(rock,[(86,265),(88,258),(95,256),(104,259),(107,265),(103,273),(90,273)],STONE,1.5)
ORB=small(roots,18,81,34,103);ORB2=small(roots,87,84,104,109)
# plants and stones that step out of the forest's shade here and there, so its front is never one line: what, middle, foot
FRONT=[(FERN2,300,334,0),(ROCK2,262,334,0),(ORB,386,331,0),(LEAFY,470,333,1),(ROCK2,500,332,1),(TWIG,556,330,0),(STONES,588,328,1),(ORB2,660,314,1),(TWIG,696,309,1),(LEAFY,936,314,0),(ORB,962,317,1),(FERN2,1016,324,1),(ROCK2,1094,321,0),
       (BROAD,1142,325,1),(ORB2,1168,323,0),(LEAFY,1262,328,0),(ROCK1,1228,324,1),(BROAD,1330,336,0),(ROCK1,24,328,0),(ROCK2,54,334,1),(ROCK1,178,336,1),(ROCK2,206,334,0),(ROCK1,1446,338,0),(ROCK2,1478,336,1),(ROCK1,1596,332,1),(ROCK2,1622,327,0)]
for o,x,y,f in FRONT:foot=np.maximum(foot,y-4-((fx-x)/(o.shape[1]*.16+3))**2)
yy,xx=np.mgrid[0:TALL,0:WIDE];road=abs(xx-820)<33+6*smooth(4,xx.shape,2)
forest=(fx>238)&(fx<1420);c=art[...,:3]
for x in fx[forest]:                                  # mossy ground fills what is left open below the scenes
    for y in range(290,int(foot[x])):
        if art[y,x,3]==0 or tuple(art[y,x,:3])==tuple(DARK) and y>291:art[y,x,:3]=MOSS[int(np.clip((y-foot[x]+13)/3+rng.random()*1.6,0,5))];art[y,x,3]=255
way=road&(c[...,0]>c[...,1]+14)|road&(yy>296);deep=smooth(7,xx.shape,1.3)*12
for y in range(276,312):                              # the dirt of the clearing turns into the valley's road
    for x in range(770,872):
        k=np.clip((y-284+deep[y,x]-6)/16,0,1);k=np.round(k*4)/4
        if way[y,x] and art[y,x,3]:art[y,x,:3]=(art[y,x,:3] if y<297 else np.array((150,106,80)))*(1-k)+np.array(ROAD)*k
art[(yy>foot[None,:]-1)&((xx>130)|(yy>326))&((xx<1420)),3]*=((yy>foot[None,:]+18)|(xx<238))[(yy>foot[None,:]-1)&((xx>130)|(yy>326))&((xx<1420))]
ground=np.array(MOSS+MEADOW);later=sorted(FRONT,key=lambda f:f[2])
for d in range(-9,8):                                 # grass, dark under the trees and brighter step by step until it is the valley's own
    if d==-3:
        lows=TALL-1-(art[::-1,:,3]>0).argmax(0)
        for x in range(WIDE):                         # grass grows up against the feet of the stone
            if x<242 or x>1350:
                y=int(lows[x])
                if 240<y<TALL-1 and rng.random()<.6:blades(x+C,y+1,5,[MOSS[4],*MEADOW[0:4]])
        for o,x,y,f in later:
            o=(o[:,::-1] if f else o).copy();low=o.shape[0]-1-(o[::-1,:,3]>0).argmax(0);o[np.mgrid[0:o.shape[0],0:o.shape[1]][0]>low-1-rng.integers(0,2,len(low)),3]=0;X=round(x+C-o.shape[1]/2);stick(o,X,y-o.shape[0])
            for i in range(0,o.shape[1],2):
                if low[i]>o.shape[0]*.55 and rng.random()<.75:blades(X+i,y-o.shape[0]+low[i],5,[MOSS[2+(238<x<1420 and 0 or 2)],*MEADOW[0:4]])
    for x in range(10,1632,3):
        s=238<x<1420;y=int(foot[x])+d+rng.integers(-2,3);edge=abs(x-820)<36
        if edge or not s or rng.random()>.5:continue
        k=int(np.clip((d+9)*.5+rng.integers(-1,2),0,7)) if s else int(rng.integers(6,8));blades(x+C+rng.integers(-1,2),y,rng.integers(3,7),[tuple(v) for v in ground[k:k+4]])

# ---------------------------------------------------------------- the night glow, and saving
art[...,3]=np.where(art[...,3]>0,255,0);warm=art[...,0]>art[...,1]+44
for k,n in((warm,70),(~warm,220)):o=art.copy();o[~k]=0;o=calm(o,n);art[k]=o[k]      # fewer almost equal colors; the warm ones apart, so the mushroom caps stay bright
def caps(o):
    c=o[...,:3];al=o[...,3]>0;red=al&(c[...,0]>160)&(c[...,0]>c[...,1]+62)&(c[...,2]>40);gold=al&(c[...,0]>180)&(c[...,1]>100)&(c[...,2]<c[...,1]-52)
    lab,n=N.label(N.binary_dilation(red|gold));s=N.sum(red|gold,lab,range(1,n+1));core=(red|gold)&np.isin(lab,[i+1 for i in range(n) if s[i]>14])
    cap=N.binary_fill_holes(N.binary_closing(core,iterations=3))&al&(c[...,0]>c[...,1]+18)&(c[...,0]>120)&~(road&(yy>270));q=np.zeros_like(o);q[cap,:3]=255-(255-c[cap])*1.05;q[cap,3]=255;return q
glow=caps(art);c=art[...,:3]
haze=(c[...,2]>c[...,0]+38)&(c[...,1]>c[...,0]+38)&(c@LUM>np.where(abs(xx-820)<60,78,98))&(yy>120)&(yy<262)&(xx>262)&(xx<1392);haze=big(haze,9)      # the brightest mist far behind the trees keeps a faint shimmer
glow[haze,:3]=c[haze]*np.array((.14,.33,.38));glow[haze,3]=255
def save(o,name):Image.fromarray(o.clip(0,255).round().astype('uint8')).save(OUT+name+'.png')
save(art,'entrance-misty-forest');save(glow,'entrance-misty-forest-glow')
for n in(1,2):
    for e in('','-glow'):
        if os.path.exists(f'{OUT}misty-roots-{n}{e}.png'):os.remove(f'{OUT}misty-roots-{n}{e}.png')      # these used to be separate pictures
D=DOOR[0]-LEFT
SOLID=[(50,-20),(50,236),(38,262),(36,304),(58,322),(140,324),(238,318),(330,316),(540,315),(606,308),(640,299),(D-52,298),(D-36,288),(D-24,274),(D-21,252),(D+22,252),(D+25,272),(D+38,286),(D+54,298),(918,298),(980,304),(1060,308),(1200,310),(1300,310),(1340,316),(1420,320),(1500,322),(1590,318),(1596,290),(1580,262),(1570,-20)]
info=dict(treesMayCover=[56,56],backLine=250,keepPlantsOff=True,solid=[dict(area=[list(p) for p in SOLID])],enter=dict(line=[[D-23,DOOR[1]],[D+23,DOOR[1]]],walkIn=[0,-1],beginAt=1,walkOut=70))
p=R+'/game/things.json';j=open(p).read();j=re.sub(r'  "entrance-misty-forest": \{.*\n',lambda m:f'  "entrance-misty-forest": {json.dumps(info)},\n',j,count=1)
j=re.sub(r'  "misty-roots-\d": \{.*\n','',j).replace('"misty-roots-1", "misty-roots-2", ','');j=re.sub(r'("over": "entrance-misty-forest".*?"center": )\[\d+, \d+\]',lambda m:f'{m[1]}[{D}, 292]',j);json.loads(j);open(p,'w').write(j)
p=R+'/game/glow.json';j=open(p).read().replace('"misty-roots-1", "misty-roots-2", ','');json.loads(j);open(p,'w').write(j)
print('size',WIDE,TALL,'doorwayAt',[DOOR[0]/32,DOOR[1]/32])
