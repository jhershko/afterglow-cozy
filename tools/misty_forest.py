"""Builds the edge of the misty forest from the game's own forest pictures: the same trees as the valley, grown taller and older and colored for
deep, misty woods, with our mossy stones and fallen log at their feet, and simple mushrooms drawn here in the style of the Toadstool cottage.
Every tree is a whole tree. Toward both ends the trees turn back into ordinary ones, a little more with each tree, so no wall is needed.
The rules for a calm picture are in STYLE.md. usage: python3 tools/misty_forest.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LUM=np.array([.3,.59,.11])
# ---------------------------------------------------------------- numbers to play with
W,H=1500,330;MID=W//2                                 # the picture starts at the very top of the map; MID is the middle of the path
FULL,FADE=430,250                                     # fully misty this far from the path, ordinary again this much farther out
LEAF=[(24,26,52),(28,44,70),(34,68,88),(46,98,106),(74,134,126),(122,172,148)]
BARK=[(38,24,48),(62,38,62),(92,58,76),(124,84,92),(158,118,112)]
FLOOR=[(30,34,56),(44,58,80),(66,88,106),(94,122,132),(128,156,158)]  # from far to near
TRAIL=[(66,66,88),(98,94,108),(140,128,132)];MIST=((110,140,146),(150,178,178));GRASS=(112,148,112)
g=np.random.default_rng(12)
load=lambda f:np.asarray(Image.open(f'{R}/art/{f}.png').convert('RGBA')).astype(float)
def ramp(l,colors,lo,hi):
    return np.array(colors,float)[np.clip(((l-lo)/(hi-lo)*len(colors)).astype(int),0,len(colors)-1)]
def misty(o,t,dim=1.):
    """Colors a tree for the misty forest. t: 1 all the way, 0 not at all."""
    c=o[...,:3];l=c@LUM;leaf=c[...,1]>c[...,0]-2;m=np.where(leaf[...,None],ramp(l,LEAF,42,150),ramp(l,BARK,34,138))*dim;q=o.copy();q[...,:3]=(c*(1-t)+m*t).round();return q
def taller(o,a,b,times):
    """An older tree: the trunk between rows a and b is repeated, so the crown stands higher."""
    return np.concatenate([o[:a],np.repeat(o[a:b],times,0),o[b:]])
def put(c,o,x,y,flip=False):
    """Stands a picture on the ground at x,y."""
    o=o[:,::-1] if flip else o;h,w=o.shape[:2];ys,xs=np.nonzero(o[...,3]>127);Y=ys+int(y)-h;X=xs+int(x)-w//2;k=(Y>=0)&(Y<c.shape[0])&(X>=0)&(X<c.shape[1]);c[Y[k],X[k]]=o[ys[k],xs[k]]
def mushroom(w,colors,tall=1.05,lean=0):
    """A plain, chunky mushroom: a round cap in five shades with big spots, a dark line of gills, a cream stem."""
    h=int(w*tall);o=np.zeros((h+4,w+8,4));yy,xx=np.mgrid[0:h+4,0:w+8].astype(float);cx=(w+7)/2;ch=w*.46;sw=w*.15
    sx=cx+lean*(yy-ch)/h*w;stem=(abs(xx-sx)<sw*(1+.35*np.clip((yy-ch)/(h-ch),0,1)))&(yy>ch-2)&(yy<h+2);u=(xx-sx)/sw
    o[stem,:3]=ramp(-u[stem]+np.where(yy[stem]<ch+w*.1,-.9,0),[(148,104,104),(196,158,134),(232,206,168),(250,232,196)],-1.5,1.1);o[stem,3]=255
    u=(xx-cx)/(w/2);v=(yy-ch)/ch;cap=(u*u+np.where(v<0,v*v,(v*3.4)**2)<1)&(yy>=1);light=-u*.45-v*.75-(u*u)*.35;o[cap,:3]=ramp(light[cap],colors,-.75,.72);o[cap,3]=255
    gill=cap&(v>.08)&(u*u+(v*3.4)**2<1);o[gill,:3]=np.array(colors[0])*.8
    for a,b,r in((-.42,-.42,.16),(.12,-.66,.13),(.5,-.3,.12),(-.02,-.24,.11),(-.76,-.1,.08)):
        s=cap&~gill&(((u-a)/r)**2+((v-b)/(r*1.25))**2<1);o[s,:3]=(255,240,214) if a<.3 else (244,208,186)
    al=o[...,3]>0;p=np.pad(al,1);rim=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);o[rim,:3]=np.where((stem&~cap)[rim][:,None],(104,66,80),np.array(colors[0])*.72);glow=np.zeros_like(o);k=cap&~gill&~rim;glow[k,:3]=255-(255-o[k,:3])*.9;glow[k,3]=255;return o,glow
RED=[(132,34,66),(178,50,78),(222,80,90),(244,122,112),(255,170,142)];GOLD=[(150,84,44),(196,120,52),(232,164,68),(250,204,104),(255,232,158)]

T=[load('forest/tree-mature-1'),load('forest/tree-mature-1-hollow'),load('forest/tree-forked-1')]
OLD=[taller(T[0],118,146,2),taller(T[1],118,146,2),taller(T[2],96,150,1)];YOUNG=load('forest/tree-young-1')
crown=T[0][:112].copy();crown[(crown[...,1]<=crown[...,0]-2)]=0       # only the leaves, used for bushes
lab,n=N.label(crown[...,3]>0);crown[lab!=1+np.argmax(N.sum(crown[...,3]>0,lab,range(1,n+1)))]=0
c=np.zeros((H,W,4));gl=np.zeros((H,W,4));much=lambda x:float(np.clip(1-(abs(x-MID)-FULL)/FADE,0,1))

# The forest floor, seen from above like the rest of the valley: flat bands that get darker farther in, a few streaks of mist, and the path
# fading away into the dark. This is the calm part, so it stays empty.
BASE=296;yy,xx=np.mgrid[0:H,0:W].astype(float);wave=lambda a,b,p:a*np.sin(xx/b+p)+a*.6*np.sin(xx/(b*.37)+p*2)
end=abs(xx-MID)-(FULL+52+48*np.clip((236-yy)/40,0,1)+22*np.sin(yy/21+(xx>MID)*2)+9*np.sin(yy/8.5))             # how far past the end of the dark floor
front=yy-(BASE+5+wave(3,34,1)+np.repeat(g.integers(0,5,W//2+1),2)[:W][None,:])
inside=(end<0)&(front<0)
c[(end<5)&(front<7)&(yy>262)&((abs(xx-MID)>25+2*np.sin(yy/2))|(front<0))]=(*GRASS,255);c[inside]=(*FLOOR[0],255)
for k,y in enumerate((168,206,240,270)):c[inside&(yy>y+wave(3.5,41,k))]=(*FLOOR[k+1],255)
trail=abs(xx-MID-5*np.sin(yy/26))<9+13*np.clip((yy-170)/120,0,1)+1.5*np.sin(yy/5)
for k,y in enumerate((172,212,250)):c[trail&(yy>y)&(front<0)]=(*TRAIL[k],255)
for X,Y,a,b in((-22,232,40,3),(30,200,26,2.4),(-150,262,54,3.2),(188,252,60,3.4),(-318,248,46,3),(352,264,52,3.2),(8,262,34,2.6)):
    for grow,col in((1.5,MIST[0]),(.8,MIST[1])):m=inside&(((xx-MID-X)/(a*grow))**2+((yy-Y-1.6*np.sin(xx/13+X)-(grow>1))/(b*grow*(1+.4*np.sin(xx/9+Y))))**2<1);c[m]=(*col,255)

# The trees, farthest row first. The front rows leave the path open.
def row(y,gap,step,kinds,dim,off):
    for s in(-1,1):
        at=gap
        while at<FULL+FADE+60:
            X=MID+s*(at+g.integers(-9,10));t=much(X);o=kinds[g.integers(len(kinds))]
            if t<.5 and o.shape[0]>190:o=T[g.integers(2)]
            put(c,misty(o,t,1-(1-dim)*t),X,y+g.integers(-7,8)*(y<BASE),g.random()<.5);at+=step+g.integers(-10,11)
for y,gap,step,dim,off in((60,0,72,.62,0),(104,34,76,.68,0),(148,10,78,.76,0),(196,40,84,.84,0)):row(y,gap,step,T[:2],dim,off)
# crowns only, so no trunks cross the dark opening
row(240,92,96,OLD[:2],.92,0);row(BASE,118,118,OLD,1,0)

# Bushes, stones and the log between the trees, then the mushrooms.
def bush(w,h):
    """A round, leafy bush cut from a tree's crown, with a ragged edge."""
    b=misty(crown,1,.94);y0,x0=g.integers(4,20),g.integers(10,max(11,126-w));b=b[y0:y0+h,x0:x0+w].copy();Y,X=np.mgrid[0:b.shape[0],0:b.shape[1]].astype(float);a=np.arctan2(Y-h,X-w/2);r=np.hypot((X-w/2+.5)/(w/2),(Y-h)/h)
    b[(r>.97-.07*(np.sin(a*17)>.2)-.05*(np.sin(a*29+1)>.3))|(b[...,3]<128)]=0;al=b[...,3]>0;p=np.pad(al,1);rim=al&~(p[:-2,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);b[rim,:3]=LEAF[0];return b
for X,w,h in((-62,40,24),(-182,58,36),(-216,38,24),(-300,54,32),(-366,62,38),(-436,44,28),(-486,56,34),(58,38,24),(176,60,36),(218,40,26),(296,56,34),(330,36,22),(412,62,38),(452,42,26),(492,54,34)):put(c,bush(w,h),MID+X,BASE+3+g.integers(-3,4),g.random()<.5)
stone,tall,small,log=[load('forest/'+n) for n in('stone-large-1','stone-tall-1','stone-small-1','log-1')]
def cool(o):q=o.copy();q[...,:3]=q[...,:3]*np.array((.74,.8,.9));return q
for o,X,y in((tall,MID-322,BASE+10),(small,MID-290,BASE+14),(log,MID+262,BASE+12),(stone,MID+392,BASE+10),(small,MID+150,BASE+8),(small,MID-462,BASE+10)):put(c,cool(o),X,y)
for w,col,X,y,lean in((34,GOLD,-118,2,0),(66,RED,-84,8,-.1),(26,RED,-50,12,.1),(58,GOLD,86,8,.1),(30,RED,120,6,0),(22,GOLD,56,12,-.1),(24,RED,-250,10,0),(18,RED,-232,12,.1),(26,GOLD,318,10,0),(18,GOLD,338,12,0),(22,GOLD,-392,8,0),(20,RED,214,10,0)):
    o,q=mushroom(w,col,lean=lean);put(c,o,MID+X,BASE+y);hit=np.zeros_like(c);put(hit,q,MID+X,BASE+y);now=np.zeros_like(c);put(now,o,MID+X,BASE+y);gl[now[...,3]>0]=0;gl[hit[...,3]>0]=hit[hit[...,3]>0]
c[c[...,3]<128]=0
Image.fromarray(c.clip(0,255).round().astype('uint8')).save(R+'/art/valley/entrance-misty-forest.png');Image.fromarray(gl.clip(0,255).round().astype('uint8')).save(R+'/art/valley/entrance-misty-forest-glow.png');print('size',W,H)
