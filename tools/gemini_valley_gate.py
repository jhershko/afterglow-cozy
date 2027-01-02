"""Makes the valley gate and the cliff it is built into. Run it with no arguments and it makes every gate picture again, writes their numbers
into game/things.json, and prints them.

Gemini drew the gate straight from the front, but in the valley we walk up to it from the right. Slanting a flat picture can't show that, so
this builds the cliff from pieces, each turned the right way, farthest first:
  - the cliff is a row of rock columns cut out of Gemini's picture. They stand on a diagonal line like stairs, each one a little nearer to us
    than the one to its right, so every column still looks upright. Behind them is the top of the cliff, which reaches the edge of the map.
  - the gateway is stacked like paper in thin layers from back to front: the doors deep inside, then the stone around them, then the pillars
    and the arch. Each layer nearer to us sits 1 pixel right and 1 pixel down. That alone shows the sides we would really see: the inner side
    of the far (right) post, and the left sides of everything that sticks out.
  - boulders, ferns and ivy are never slanted. They stand on the ground line as Gemini drew them.
  - the lanterns are drawn here, pixel by pixel, hanging from iron brackets that point at the road.
One big picture of the corner of the valley is painted first (its left edge is the map's left edge), then it is cut into the pieces the game uses.
usage: python3 tools/gemini_valley_gate.py [folder]"""
import os,sys,json,re
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import calm,shrink
OUT=sys.argv[1] if len(sys.argv)>1 else R+'/art/valley'

# ---------------------------------------------------------------- numbers to play with (map pixels; 32 to a tile)
TOP,WIDE,TALL=800,344,1200                            # the painted corner starts this far down the map, and is this big
SLOPE=.75                                             # how steeply the gate's wall runs up to the right: 3 up for every 4 across
LINE=1632                                             # how far down the map that wall meets the ground at the map's edge
DOOR=78                                               # how far across the doorway starts
DEEP=11                                               # how deep the doors sit in the stone, in layers
OUTLINE=(62,44,54);GAP=(76,56,66)                     # tinted darks: around the stone, and in its cracks
GRASS=[(98,130,76),(114,147,76),(131,161,77),(158,179,84)];RIM=(66,92,68)

# ---------------------------------------------------------------- Gemini's picture at the sizes needed
a=np.asarray(Image.open(R+'/art/source/gemini/3-valley-gate-ideas.png').convert('RGB')).astype(float)[40:406,608:1124]
def clean(o):
    """Blue left on the edges becomes the outline color, and the many almost equal colors are merged."""
    c=o[...,:3];bad=(o[...,3]>0)&(c[...,2]>c[...,0]+8)&(c[...,2]>c[...,1]+8);o[bad,:3]=OUTLINE;return calm(o,110)
rock=clean(shrink(a,(1.4,1.2)))                       # columns: a bit narrower, because the cliff turns away from us
whole=clean(shrink(a,1.2))                            # boulders and plants, as drawn
front=clean(shrink(a,(1.375,1.1)))                     # the gateway

# ---------------------------------------------------------------- painting
art=np.zeros((TALL,WIDE,4));rng=np.random.default_rng(12)
def dot(x,y,c):
    x=int(round(x));y=int(round(y))-TOP
    if 0<=x<WIDE and 0<=y<TALL:art[y,x,:3]=c;art[y,x,3]=255
def stick(o,x,y):
    """Lays a cut-out on the painting with its top left corner at x, y."""
    for j,i in zip(*np.nonzero(o[...,3])):dot(x+i,y+j,o[j,i,:3])
def outline(o,c=OUTLINE):
    p=np.pad(o[...,3]>0,1);e=p[1:-1,1:-1]&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);o=o.copy();o[e,:3]=c;return o
def shape(o,points):
    h,w=o.shape[:2];m=Image.new('L',(w*3,h*3));ImageDraw.Draw(m).polygon([(x*3+1,y*3+1) for x,y in points],fill=1);return np.asarray(m)[1::3,1::3]>0
def cut(src,points,plants=None,line=True,soft=0):
    """Cuts a piece out of Gemini's picture. plants=True keeps only the leaves, False only the stone."""
    o=src.copy();m=shape(o,points)&(o[...,3]>0);r,g,b=o[...,0],o[...,1],o[...,2]
    if plants:m&=N.binary_closing((g>r-2)&(g>b+4),np.ones((2,2)));lab,n=N.label(m,np.ones((3,3)));big=N.sum(m,lab,range(1,n+1));m&=np.isin(lab,1+np.nonzero(np.array(big)>10)[0])
    if plants is False:m&=~((g>r-4)&(g>b+4));m=N.binary_fill_holes(N.binary_opening(m,np.ones((2,2))))
    if soft:                                          # rounds the corners, then nibbles at the edge, so no straight cuts show
        d=np.hypot(*np.ogrid[-soft:soft+1,-soft:soft+1])<=soft+.3;m=N.binary_opening(m,d);e=N.distance_transform_edt(m);n=N.zoom(np.random.default_rng(5).random((m.shape[0]//5+2,m.shape[1]//5+2)),5,order=1)[:m.shape[0],:m.shape[1]];m&=e>n*3.2-.8;m=N.binary_opening(m,np.ones((2,2)))
    o[~m]=0;ys,xs=np.nonzero(m);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1];return outline(o) if line else o
dim=lambda c,k:tuple(np.asarray(c)*np.array([k,k*.95,k*1.03]))

# ---------------------------------------------------------------- rock columns: left seam, right seam, and where its foot is, in the "rock" picture
SEAMS=dict(
 ivy  =([(47,30),(49,100),(58,122),(62,160),(66,200),(70,250)],[(82,30),(81,90),(84,132),(82,215),(90,250)]),
 tall =([(82,30),(81,90),(83,132),(80,160),(82,250)],[(131,30),(133,118),(124,140),(119,160),(118,250)]),
 neat =([(130,30),(134,90),(136,118)],[(170,30),(169,108)]),
 pale =([(170,30),(168,85),(171,106)],[(214,30),(213,108)]),
 fern =([(214,30),(213,100),(222,122),(236,139)],[(256,30),(255,70),(253,120),(250,139)]),
 block=([(256,30),(254,80),(255,115),(250,135),(240,142),(244,170),(246,250)],[(292,30),(290,95),(290,128),(300,140),(296,170),(274,210),(266,250)]),
 dark =([(312,30),(314,80),(308,100),(300,150),(298,175)],[(361,30),(358,100),(352,125),(350,170)]),
 edge =([(3,30),(10,80),(12,110),(12,150),(14,175)],[(49,30),(49,95),(56,118),(60,150),(60,178)]))
def column(name,tall,flip=False):
    """One column, from the lip of grass on top down to 'tall' pixels of stone. Returns it with its width. Row 12 is where the stone starts."""
    l,r=SEAMS[name];low=max(p[1] for p in l);y0,y1=34,min(250,46+tall,low);m=shape(rock,l+r[::-1])&(rock[...,3]>0);m[:y0]=0;m[y1:]=0
    x0=min(p[0] for p in l if p[1]<=y1+20);x1=max(p[0] for p in r if p[1]<=y1+20);o=rock.copy();o[~m]=0;o=o[y0:y1,x0:x1+1]
    if y1-y0<tall+12:                                 # not tall enough: carry on below with the foot of another column
        o=np.concatenate([o,np.zeros((tall+12-(y1-y0),o.shape[1],4))]);f=SEAMS['tall' if name!='tall' else 'block'];q=rock[132:132+tall,84:119] if name!='tall' else rock[142:142+tall,246:275]
        h=y1-y0-4
        for j in range(h,o.shape[0]):
            for i in range(o.shape[1]):
                if o[j,i,3]==0:o[j,i]=q[min(j-h,q.shape[0]-1),min(q.shape[1]-1,i*q.shape[1]//o.shape[1])]
    return o[:,::-1] if flip else o
feet=[]
def step(columns,x,y,lean=.45):
    """How near the grass is to the edge of the farther column on its right, where the cliff steps back."""
    return min([max(a[4]-x,round(b[5]+(b[4]-b[3])/2*lean)-b[1]-y) for b,a in zip(columns,columns[1:]) if a[4]>=x]+[99])
def cliff(columns,back,lean=.45):
    """A stretch of cliff. columns: (name, tall, flip, left, right, foot at its middle), farthest (right) first.
    back: the far edge of its grassy top, as seen on the map: [(across, down), ...] from left to right."""
    edge=np.interp(np.arange(WIDE),*zip(*back)).round();low=np.full(WIDE,-1);wob=np.repeat(rng.integers(-1,2,WIDE//3+1),3);lip=lambda q,x:round(q[5]-(x-(q[3]+q[4])/2)*lean)-q[1]
    for q in columns:
        for x in range(max(0,q[3]),min(WIDE-1,q[4]-(4 if q is columns[0] else 0))+1):low[x]=max(low[x],lip(q,x)+4)
    for x in np.nonzero(low>=0)[0]:
        e=int(edge[x]+wob[x])
        for y in range(e,low[x]):dot(x,y,grass(x,y,y-e,min(low[x]-y,step(columns,x,y,lean))))
        if low[x]>e:
            dot(x,e-1,RIM)
            if rng.random()<.35:
                for k in range(rng.integers(1,4)):dot(x,e-2-k,RIM if k<2 else GRASS[1])
    for n,t,f,l,r,y in columns:
        end=l==columns[0][3];o=column(n,t,f);h,w=o.shape[:2];q=(n,t,f,l,r,y);wave=np.repeat(rng.integers(-2,2,(r-l)//4+6),4)
        for x in range(l-9,r+1):
            if not 0<=x<WIDE:continue
            i=int(np.clip((x-l+.5)*w/(r-l+1),0,w-1));s=lip(q,x)-12;tail=h-3+wave[x-l+9]
            if end and r-x<9:s+=(9-(r-x))**2//12      # the far end of a cliff is rounded off
            if x>=l:feet.append((x,s+tail))
            if x>=l:
                for k in range(s-26,s+9):
                    if k>edge[x]+wob[x] and not(end and x>r-4):dot(x,k,grass(x,k,k-edge[x],min(s+8-k,step(columns,x,k,lean))))
            for j in range(h):
                z=np.nonzero(o[j,:,3])[0]
                if j>tail or not len(z) or i>(max(z[-1],w-5+(j//11)%2) if end else w-1-min(3,w-1-z[-1])) or (i<z[0] and j<13) or (j<9 and x<l):continue
                k=i if x>=l else l-x;k=k if k>=z[0] else 2*z[0]-k;k=max(z[0],k if k<=z[-1] else 2*z[-1]-k);c=o[j,k,:3];d=x-l
                if j>14:                              # the crack beside the nearer column on the left lies in its shade
                    if d<4+(j//9)%3 or i<z[0]:c=dim(c,.74)
                    if i>=z[-1]-.5:c=dim(c,.72)
                if j==tail or end and j>12 and i+1>(max(z[-1],w-5+(j//11)%2)):c=OUTLINE
                elif j>tail-7+(x//3)%3:c=dim(c,.84)
                dot(x,s+j,c)
        for x in range(max(3,l),r-3):                 # small fans of grass blades, as on the valley floor, and a few pale flowers
            for y in range(int(edge[x])+9,lip(q,x)+4):
                v=rng.random()
                if v<.016:
                    c=GRASS[3] if v<.008 else GRASS[0]
                    for d,t in((-2,2),(-1,3),(0,2),(1,4),(3,2)):
                        for b in range(t):dot(x+d+(b>1)*np.sign(d),y-b,c)
                elif v<.0172:dot(x,y,(232,214,196))
        if not end:                                    # grass blades over the edge where the ground steps down to the nearer column
            for k in range(lip(q,l)-4,lip(q,l)+22,2):
                if k>edge[max(0,l)]+3 and l>0:
                    X=l+rng.integers(-3,2)
                    for b in range(rng.integers(3,6)):dot(X+(b>2),k-b,GRASS[min(3,1+b//2)])
field=[N.zoom(np.random.default_rng(s).random((TALL//k+4,WIDE//k2+4)),(k,k2),order=3)[:TALL,:WIDE] for s,k,k2 in((1,26,34),(2,7,12),(3,3,4))]
def grass(x,y,far,near):
    """The ground on top of the cliff: soft patches like the valley's grass, a little darker toward the far edge and bright at the lip."""
    j=min(TALL-1,max(0,y-TOP));v=field[0][j,x]*.9+field[1][j,x]*.45+field[2][j,x]*.25-.3+.34*max(0,1-near/15)-(.3 if far<6 else .12 if far<14 else 0)
    return GRASS[int(np.clip(v*4,0,3.99))]

# ---------------------------------------------------------------- loose pieces
L=dict(
 pile =cut(whole,[(21,263),(24,243),(35,225),(50,216),(60,207),(88,205),(113,218),(119,240),(117,262),(104,275),(88,271),(78,272),(60,271),(40,267)],soft=11),
 stone=cut(whole,[(53,264),(54,249),(66,244),(82,247),(86,262),(80,271),(58,271)],soft=5),
 small=cut(whole,[(86,265),(88,258),(95,256),(104,259),(107,265),(103,273),(90,273)],soft=4),
 crag =cut(whole,[(322,190),(345,182),(385,178),(394,195),(399,207),(414,215),(419,252),(405,263),(382,273),(352,273),(325,275),(312,262),(306,250),(310,222),(318,205)],soft=10),
 trio =cut(whole,[(333,262),(335,252),(345,243),(372,243),(380,255),(384,262),(382,273),(345,273),(336,268)],soft=6),
 slab =cut(whole,[(66,39),(68,30),(80,19),(98,18),(108,26),(115,35),(112,39)],False,soft=4),
 flat =cut(whole,[(263,37),(265,29),(277,25),(290,27),(294,37)],False,soft=3),
 fern1=cut(whole,[(113,266),(112,245),(130,218),(140,218),(146,250),(146,266)],True,False),
 fern2=cut(whole,[(278,264),(278,240),(284,210),(300,212),(304,228),(324,226),(324,262),(300,266)],True,False),
 fern3=cut(whole,[(22,176),(22,150),(48,142),(76,148),(78,176),(50,178)],True,False),
 fern4=cut(whole,[(342,178),(344,166),(350,146),(360,150),(388,152),(388,172),(370,180)],True,False),
 palm =cut(whole,[(268,96),(268,68),(290,62),(312,80),(304,96)],True,False),
 ivyA =cut(whole,[(60,38),(98,38),(96,56),(86,72),(82,108),(66,106),(60,60)],True,False),
 ivyB =cut(whole,[(334,34),(366,34),(366,60),(360,90),(356,126),(340,126),(336,64)],True,False),
 ivyC =cut(whole,[(88,156),(104,160),(114,154),(126,158),(126,200),(132,232),(118,232),(106,210),(90,200)],True,False),
 ivyD =cut(whole,[(366,88),(400,86),(398,100),(390,110),(388,140),(382,138),(378,112),(368,108)],True,False))
def put(n,x,y,flip=False):
    """Stands a loose piece with the middle of its foot at x, y."""
    o=L[n];o=o[:,::-1] if flip else o;stick(o,round(x-o.shape[1]/2),y-o.shape[0])
def blades(x,y,tall,G):
    for d in(-2,-1,0,1,2):
        for q in range(rng.integers(2,tall)-abs(d)):dot(x+d+(q>2)*np.sign(d),y-q,G[min(3,q//2+(d==0))])
def grow(often=.3):
    """Grass growing up against the stone, so it stands in the meadow instead of on top of it."""
    G=[(80,118,72),(104,146,74),(128,170,82),(152,188,92)];solid=art[...,3]>0
    for x,y in feet:                                  # the feet of the columns, where nothing nearer covers them
        j=y-TOP
        if 0<=j<TALL-1 and tuple(art[j,x,:3].round())==OUTLINE and rng.random()<often:blades(x,y+1,7,G if not solid[j+1,x] else GRASS)
    low=solid&~np.pad(solid,((0,1),(0,0)))[1:]
    for j,x in zip(*np.nonzero(low)):                 # and wherever stone meets the meadow, but not on the doorstep
        if rng.random()<often and not(DOOR+2<x<DOOR+SPAN+6 and abs(j+TOP-at(x-DOOR-7,10,0)[1])<9):blades(x,j+TOP+1,6,G)

# ---------------------------------------------------------------- the gateway, layer by layer
SPAN=86;G0=143                                        # the opening: 86 across; its left edge is column 143 in the "front" picture
def at(i,q,v):return DOOR+i+round(q*.75),LINE-round((DOOR+i)*SLOPE)+q-v         # i: along the wall, q: toward us, v: up
I=np.arange(-30,SPAN+30);V=np.arange(0,166);ii,vv=np.meshgrid(I,V)
def oval(rx,ry,cx=42.5,cy=83):return ((ii-cx)/rx)**2+(np.maximum(0,vv-cy)/ry)**2<=1
opening=oval(43.2,44)
ring=oval(61.5,70)&~opening&(vv>=83)
def tex(i,v):return front[int(np.clip(271-v,0,front.shape[0]-1)),int(i+G0)]
def layer(mask,q,color):
    for j,k in zip(*np.nonzero(mask)):
        c=color(int(ii[j,k]),int(vv[j,k]))
        if c is not None:dot(*at(int(ii[j,k]),q,int(vv[j,k])),c)
STONE=dict(light=(206,188,154),mid=(176,157,130),shade=(140,121,110),deep=(112,93,94),line=(84,64,72))
def slab(mask,q0,q1,face,block=22):
    """Something that sticks out of the wall: its left side and top show, then its front."""
    left=mask&~np.pad(mask,((0,0),(1,0)))[:,:-1];top=mask&~np.pad(mask,((0,2),(0,0)))[2:]
    def side(i,v):
        j,k=v,i-I[0]
        if left[j,k]:return STONE['line'] if v%block==0 else STONE['deep'] if (v*7+i)%11 else STONE['shade']
        return STONE['light'] if top[j,k] else STONE['mid']
    layer(mask,q0,lambda i,v:STONE['line'])
    for q in range(q0+1,q1):layer(mask,q,side)
    layer(mask,q1,face)
def gateway():
    # everything sunk into the stone shows only through the opening: the near (left) post and the arch hide the rest
    see=np.zeros((TALL,WIDE),bool)
    for j,k in zip(*np.nonzero(opening)):x,y=at(int(ii[j,k]),0,int(vv[j,k]));see[y-TOP,x]=True
    before=art.copy()
    layer((ii>=0)&(ii<SPAN)&(vv<130),-DEEP,lambda i,v:front[int(np.clip(271-v,148,271)),int(np.clip(i,2,SPAN-3)+G0)][:3])
    lit=np.zeros_like(see);lit[4:,6:]=see[:-4,:-6];lit&=np.pad(see,((9,0),(0,0)))[:-9]      # the near post and the arch throw their shade on the doors
    art[see&~lit,:3]*=np.array([.68,.62,.74])
    inner=(ring|((vv<83)&(ii>=-18)&(ii<SPAN+18)&~opening))
    def jamb(q):                                      # the inner side of the far post, in blocks of stone
        def f(i,v):
            s=(v+2)//21;r=(v+2)%21
            if r==0 or q<=-DEEP+1:return STONE['line']
            if q==-DEEP+2:return STONE['deep']
            if q>=-1 or r==20:return STONE['light']
            if (v*5+q*3+s*7)%17==0 or r==1:return STONE['shade']
            return STONE['mid'] if s%2 or q<-DEEP*.6 else (186,167,138)
        return f
    def sill(q,i0,i1,edge):                           # the doorstep
        for i in range(i0,i1):
            for v in range(5):
                x,y=at(i,q,v);e=v==4;joint=i in(28,57)
                c=(STONE['light'] if q>=edge-1 else STONE['shade'] if joint or (i*i*7+q*q*5+i*q*3)%43==0 else STONE['mid']) if e else STONE['line'] if v==0 or joint else STONE['shade']
                if e and (q<=-DEEP+2 or i<8 and q<0):c=STONE['deep']
                if i==i0 and q>0:c=STONE['deep']
                dot(x,y,c)
                if e:dot(x,y-1,c)
    for q in range(-DEEP,1):sill(q,0,SPAN,99);layer(inner,q,jamb(q))
    art[~see]=before[~see]
    for q in range(1,11):sill(q,1,SPAN-1,10)
    # the arch, then the two pillars, then the keystone, each standing out a little more
    face=lambda i,v:tex(i,v)[:3]
    slab(ring,0,4,face,17)
    for x0,x1 in((-20,-1),(SPAN,SPAN+19)):
        shaft=(ii>=x0)&(ii<=x1)&(vv<84);cap=(ii>=x0-2)&(ii<=x1+1)&(vv>=70)&(vv<84);base=(ii>=x0-1)&(ii<=x1+1)&(vv<17)
        g=lambda i,v:front[271-v if v>=43 else 263-v+16 if v<17 else 263-v,int(np.clip(i,x0+1,x1-1)+G0)][:3]
        slab(shaft,0,5,g);slab(base,0,8,g,40);slab(cap,0,8,g,40)
    slab((vv>=127)&(vv<=154)&(abs(ii-42.5)<=8+(vv-127)*.15),0,7,face,60)

# ---------------------------------------------------------------- lanterns
IRON=(82,70,86);IRONL=(138,124,138);IROND=(50,40,56)
LAMP=[".......oo.......",
      "......o..o......",
      "......o..o......",
      ".......oo.......",
      "......omho......",
      "....oommhhoo....",
      "..oommmmmhhhoo..",
      ".ommmmmmmmhhhho.",
      "oooooooooooooooo",
      ".oogGGogggoGgoo.",
      ".ooggGoggwogGoo.",
      ".ooggGogwwogGoo.",
      ".oogggogwwogGoo.",
      ".oogggowwwoggoo.",
      ".oogggowwwoggoo.",
      ".ooggGogwwogGoo.",
      ".ooggGoggwogGoo.",
      ".oogGGogggoGgoo.",
      "oooooooooooooooo",
      ".ommmmmmmmhhhho.",
      "..oommmmmhhhoo..",
      ".....oommoo.....",
      ".......oo......."]
lights=[]
def lantern(i,v):
    """An iron arm reaching out from the wall toward the road, with a lantern on its end."""
    for k in range(-5,6):                             # the plate on the stone
        x,y=at(i,1,v+k)
        for d in(0,1,2):dot(x+d,y-d,IRON if d!=1 else IRONL)
        if abs(k)==5:dot(x,y,IROND);dot(x+2,y-2,IROND)
    arm=[(q,round(5*np.sin(q/13*np.pi))+(0 if q<11 else 0)) for q in range(1,14)]
    for q,up in arm:
        x,y=at(i+1,q,v+up)
        dot(x,y+1,IROND);dot(x,y,IRON);dot(x,y-1,IRONL if q%2 else IRON);dot(x,y-2,IROND)
    for q,d in((3,-5),(4,-4),(5,-3),(6,-1),(7,0),(8,2)):x,y=at(i+1,q,v+d);dot(x,y,IRON);dot(x,y+1,IROND)     # the brace under it
    x,y=at(i+1,13,v);dot(x+1,y-2,IROND);dot(x+1,y-3,IRON);dot(x+2,y-3,IROND)                                  # a curl at the tip
    X,Y=x-8,y+1;C=dict(o=IROND,m=IRON,h=IRONL,g=(214,178,116),G=(184,144,98),w=(238,212,152))
    for r,row in enumerate(LAMP):
        for c,ch in enumerate(row):
            if ch!='.':dot(X+c,Y+r,C[ch])
    lights.append((X,Y))

LN=lambda x:LINE-round(x*SLOPE)
# ---------------------------------------------------------------- the whole corner, farthest first
# north of the gate: low rocks, then a cliff that climbs toward the gate
put('pile',34,868);put('small',78,880)
cliff([('edge',46,False,64,100,945),('fern',56,True,26,65,965),('block',60,False,-22,27,990)],[(0,876),(40,862),(75,868),(100,884)])
put('trio',112,962)
cliff([('pale',70,True,128,166,1098),('dark',112,True,88,129,1122),('neat',124,False,50,89,1146),('tall',124,True,4,51,1174),('ivy',124,False,-30,5,1200)],[(0,972),(50,948),(100,950),(135,975),(166,1008)])
# the gate's wall, and a second step of cliff on top of it
for x in range(0,262):
    for y in range(LN(x)-170,LN(x)-16):dot(x,y,dim(rock[60+(y%90),316+abs((x%66)-33)][:3],.8))
cliff([('neat',84,True,274,308,1412),('dark',160,False,238,275,1436),('block',200,False,196,239,1467),('fern',203,False,156,197,1499),('pale',203,False,112,157,1532),('neat',203,True,68,113,1564),('tall',203,False,22,69,1598),('ivy',203,False,-14,23,1628)],[(0,1260),(60,1250),(135,1210),(160,1172),(190,1158),(214,1162),(244,1184),(276,1236),(308,1304)])
cliff([('fern',62,False,132,174,1268),('block',82,True,90,133,1292),('pale',88,True,46,91,1324),('edge',88,False,0,47,1356)],[(0,1150),(60,1132),(105,1113),(145,1126),(174,1156)])
put('crag',284,1450);put('pile',188,1120,True)
for n,x,y,f in(('slab',206,1246,0),('fern4',236,1254,1),('fern3',108,1390,0),('slab',100,1176,1),('fern4',146,1196,0),('fern3',202,1214,0),('flat',30,1236,1),('fern3',60,1020,1),('flat',108,1002,0),('flat',46,884,0)):
    put(n,x,y,f);[blades(x+d,y+rng.integers(-1,3),6,GRASS) for d in range(-16,17,3)]
put('ivyB',206,1362);put('ivyD',118,1272);put('ivyA',52,1092);put('ivyC',14,1592)
for n,x,y,f in(('stone',262,1230,0),('small',284,1262,1),('small',168,1166,0),('trio',224,1188,1),('stone',54,1812,1)):      # boulders along the far rim
    put(n,x,y,f);[blades(x+d,y+rng.integers(0,3),6,GRASS) for d in range(-14,15,3)]
gateway()
put('fern1',226,1482,True);put('fern2',200,1512);put('stone',212,1502);put('small',192,1513)
# south of the gate: a shoulder of rock beside the doors, then lower and lower
cliff([('block',86,True,14,57,1698),('dark',86,False,-26,15,1726)],[(0,1594),(30,1576),(57,1572)])
cliff([('fern',58,False,32,74,1784),('tall',58,True,-12,33,1812)],[(0,1706),(36,1679),(58,1688),(74,1712)])
put('trio',78,1800)
cliff([('pale',34,False,6,46,1872),('neat',34,False,-20,9,1890)],[(0,1788),(20,1796),(36,1812),(46,1832)])
put('pile',34,1926,True);put('small',82,1896);put('stone',8,1962)

put('fern4',26,1716);put('fern2',84,1690)
grow()
lantern(-45,128);lantern(SPAN+31,122)

# ---------------------------------------------------------------- tidy the outline
solid=art[...,3]>0;edge=solid&~(np.pad(solid,((0,0),(0,1)))[:,1:]&np.pad(solid,((0,0),(1,0)),constant_values=True)[:,:-1]);green=art[...,1]>art[...,0]
art[edge&~green,:3]=OUTLINE;art[edge&green,:3]=RIM
art=calm(art,200)

# ---------------------------------------------------------------- cut into the pieces the game sorts in front of and behind the faeries
# box: left, top, right, bottom on the map. line: where that piece meets the ground (a flat line near the top means faeries always walk in front of it)
wall=lambda x:LINE-round(x*SLOPE)+11
PIECES={'valley-gate-door':((54,1126,218,1612),((54,wall(54)),(218,wall(218)))),
 'valley-gate-left':((0,1126,54,1612),((0,wall(0)),(54,wall(54)))),
 'valley-gate-right':((218,1126,242,1516),((218,wall(218)+2),(242,wall(242)-4))),
 'valley-gate-crag':((242,1140,344,1462),((242,1452),(344,1444))),
 'valley-cliff-boulder':((140,1056,244,1126),((140,1116),(244,1116))),
 'valley-cliff-north':((0,800,176,1126),((0,872),(176,872))),
 'valley-cliff-south':((0,1612,112,2000),((0,1620),(112,1620)))}
# nobody can walk on any of it. The outline of all the stone, on the map, from the north end around to the south end
STONE_AREA=[(-8,815),(58,815),(98,870),(104,930),(140,944),(142,968),(168,1000),(172,1064),(206,1060),(244,1090),(246,1128),(256,1180),(290,1226),(322,1300),(326,1385),(340,1410),(340,1454),(246,1464),(232,1496),(214,1506),(206,1516),(184,wall(184)+2),(62,wall(62)),(64,1664),(106,1676),(104,1692),(82,1698),(82,1770),(106,1776),(106,1803),(56,1808),(58,1868),(78,1888),(98,1884),(98,1900),(80,1930),(30,1934),(30,1966),(-8,1968)]
ink=lambda o:Image.fromarray(o.clip(0,255).round().astype('uint8'))
glow=np.zeros_like(art)
for X,Y in lights:                                    # at night the glass shines #ffd76a, whitest in the middle of the flame
    for r,row in enumerate(LAMP):
        for c,ch in enumerate(row):
            if ch in 'gGw':glow[Y+r-TOP,X+c]=(*dict(g=(255,215,106),G=(240,172,82),w=(255,242,190))[ch],255)
info={};cuts={}
for n,((l,t,r,b),line) in PIECES.items():
    o=art[t-TOP:b-TOP,l:r];ys=np.nonzero(o[...,3].any(1))[0];t2,b2=t+int(ys[0]),t+int(ys[-1])+1;cuts[n]=(l,t2);ink(art[t2-TOP:b2-TOP,l:r]).save(f'{OUT}/{n}.png')
    g=glow[t2-TOP:b2-TOP,l:r]
    if g[...,3].any():ink(g).save(f'{OUT}/{n}-glow.png')
    info[n]=dict(treesMayCover=[0,0],line=[[x-l,y-t2] for x,y in line])
L0,T0=cuts['valley-gate-door'];info['valley-gate-door'].update(keepPlantsOff=True,solid=[dict(area=[[x-L0,y-T0] for x,y in STONE_AREA])],parts=[[n,x-L0,y-T0] for n,(x,y) in cuts.items() if n!='valley-gate-door'])
print('doorwayAt',[(54+218)/2/32,(wall(54)+wall(218))/2/32])
if OUT==R+'/art/valley':
    p=R+'/game/things.json';j=open(p).read()
    for n,v in info.items():
        new=f'  "{n}": {json.dumps(v)},\n';j,k=re.subn(rf'  "{n}": \{{.*\n',lambda m:new,j,count=1)
        if not k:j=j.replace('  "entrance-firefly-hollow-angled": {',new+'  "entrance-firefly-hollow-angled": {',1)
    json.loads(j);open(p,'w').write(j)
print({n:(*cuts[n],*Image.open(f'{OUT}/{n}.png').size) for n in cuts})
if os.environ.get('CORNER'):ink(art).save(os.environ['CORNER'])      # for looking at the whole corner at once
