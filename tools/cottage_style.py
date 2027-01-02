"""The cottages' way of drawing, in one place, so every new or restyled picture looks like the same person drew it.
It holds the colors (dark to light), and small helpers that recolor a picture, draw the dark outline, and draw one petal, leaf or clump.
Everything here follows the recipe measured from the cottages: each part is a small finished object with a dark line, a darker root, one plain
main shade, a few streaks that run from root to tip, and a pale edge. Light comes from the upper left. Other tools import this file."""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LUM=np.array([.3,.59,.11])
ramp=lambda s:np.array([[int(h[i:i+2],16) for i in(1,3,5)] for h in s.split()],float)
# ---------------------------------------------------------------- colors, dark to light
PETAL=ramp('#702042 #862e48 #ae4262 #c24d69 #d55872 #e96d80 #f7828e #fc9ea1 #feb2b4 #ffc6c4')      # 0 outline, 1 line between parts, 2-9 surface; 6 is the main shade
MOSS =ramp('#26403a #2f4c40 #3c5f45 #4f7a45 #6a9443 #8aae4c #a9c65c')                               # small leaves beside houses and flowers
TREE =ramp('#1f3a40 #27494a #2f5c4b #3c724b #528c4f #76a957 #a2c86b')                               # the same greens, cooler and darker, so trees stand out from the grass
FLOWERLEAF=ramp('#26403a #2d5043 #396746 #4c7e46 #69984a #8cb252')                                  # flower leaves: moss without its palest shade, which is the color of the grass
WATERLEAF=ramp('#1d3843 #264a4d #306152 #417854 #599156 #7aab60 #a0c474')                           # the big plants around the lake
TREEPINK=ramp('#6a2049 #8b3059 #b0486c #cd5f7f #e57a91 #f497a6 #fbb3b9 #ffcfcd')                    # leaves of the pink trees
# ---------------------------------------------------------------- pictures
def load(f):return np.asarray(Image.open(f'{R}/art/{f}.png').convert('RGBA')).astype(float)
def save(o,f):
    o=o.clip(0,255).round().astype('uint8');o[o[...,3]==0]=0;Image.fromarray(o,'RGBA').save(f'{R}/art/{f}.png')
def first(f):
    """The picture as it was before it was restyled. The first time, a copy is kept in art/source/first-style, so a tool can be run again and again."""
    k=f'{R}/art/source/first-style/{f}.png'
    if not os.path.exists(k):os.makedirs(os.path.dirname(k),exist_ok=True);Image.open(f'{R}/art/{f}.png').save(k)
    return load('source/first-style/'+f)
def rim(m):
    """The outermost pixels of a shape."""
    p=np.pad(m,1);return m&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])
def shade_of(l,colors,lo,hi):
    """Turns brightness into a shade number. lo and hi: the brightness that becomes the darkest and the lightest shade."""
    return np.clip(np.round((l-lo)/(hi-lo)*(len(colors)-1)),0,len(colors)-1).astype(int)
def recolor(o,m,colors,lo,hi):
    """Gives the marked pixels new colors and keeps their light and shade."""
    q=o.copy();q[m,:3]=colors[shade_of(o[m,:3]@LUM,colors,lo,hi)];return q
# ---------------------------------------------------------------- drawing one petal or leaf
def fingers(g,across,width,size):
    """A wobble that changes across a part but not along it, so the border between two shades breaks into little streaks that run from root to tip."""
    n=g.normal(0,size,257);return n[np.floor(across/width).astype(int)%257]
def petal_shape(wd,ln,v,narrow=.6):
    """Half the width of a petal at v (0 root, 1 tip): narrower at the root, widest past the middle, round at the end."""
    vv=np.clip(v,0,1);return wd/2*np.where(vv<.6,narrow+(1-narrow)*np.sin(vv/.6*np.pi/2),np.sqrt(np.clip(1-((vv-.6)/.4)**2,0,1)))
def finish(g,m,along,across,half,ln,main=6,root=2.4,bias=0.,lip=2.2,veins=3,wd=18,lit=1,streaks=1.,near=None):
    """Shade numbers for one petal, the way the Blossom cottage's roof does it.
    m: which pixels. along: distance from the root. across: distance from the middle line, minus on the lit side. half: half the width there.
    bias: how many shades lighter or darker the whole petal is. lip: how thick the pale edge at the tip is."""
    v=np.clip(along/ln,0,1);u=across/np.maximum(half,1);in_=N.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]
    f=root+(main-root)*np.clip((along+fingers(g,across+64,1.6,1.5)*streaks)/(ln*.36),0,1)**.7                       # out of the shadow at the root
    f=np.where((v>.36)&(v<.93)&(fingers(g,across+150,2,.8)*streaks-u*1.5-abs(v-.68)*3.4>-.15),f+1,f)                     # lighter streaks in the lower half, more on the lit side
    f=np.where((u*lit>.62+fingers(g,along+30,3,.1))&(v>.15),f-1,f)                                                   # the side turned away from the light
    for i in range(veins):                                                                                        # fine veins that start at the root and fade
        o=(i-(veins-1)/2)*wd*.25+g.uniform(-.6,.6);mid=abs(o)<wd*.1;L=ln*(g.uniform(.5,.66) if mid else g.uniform(.3,.5));f=np.where((abs(across-o*(.7+.4*v))<(.95 if mid else .55))&(along<L),f-(1.4 if mid else 1),f)
    thick=1.1+(lip-.6)*np.clip(1.15-abs(u)*.95,0,1)+fingers(g,across+220,1.7,.38)
    f=np.where(m&(v>.55)&(in_>1)&(in_<=1+thick)&(lip>0),np.where((in_<=2)&(abs(u)<.4)&(lip>2.4),main+1,main+3-.5*(u*lit>.45)),f)    # the pale lip; on big petals it curls under, so its last row is duller
    return f+bias
class Sheet:
    """A picture made of shade numbers. Parts are laid on top of each other; each one drops a small shadow on what lies below it."""
    def __init__(s,w,h):s.w,s.h=w,h;s.k=np.full((h,w),-1.);s.line=np.zeros((h,w),bool)
    def lay(s,x0,y0,m,f,line=1.,shadow=2,drop=2.):
        h,w=m.shape;Y0,X0=max(0,y0),max(0,x0);Y1,X1=min(s.h,y0+h),min(s.w,x0+w)
        if Y1<=Y0 or X1<=X0:return
        c=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0];m,f=m[c],f[c];K=s.k[Y0:Y1,X0:X1];J=s.line[Y0:Y1,X0:X1]
        if shadow:
            sh=np.zeros_like(m)
            for d in range(1,shadow+1):sh|=np.roll(m,d,0)&(np.arange(m.shape[0])[:,None]>=d)
            sh&=~m&(K>=0)&~J;K[sh]=np.maximum(K[sh]-drop,2)
        e=rim(np.pad(m,1))[1:-1,1:-1];K[m]=np.clip(f[m],2,9);K[e]=line;J[m]=False;J[e]=True
    def petal(s,g,tx,ty,ang,ln,wd,bias=0.,lip=2.2,veins=3,line=1.,shadow=2,streaks=1.,narrow=.6,notch=0.,root=2.4):
        """One petal with its tip at tx,ty, growing in direction ang (degrees, 90 is down)."""
        t=np.radians(ang);dx,dy=np.cos(t),np.sin(t);r=int(max(ln,wd))+3;x0,y0=int(tx-dx*ln/2)-r,int(ty-dy*ln/2)-r;yy,xx=np.mgrid[0:2*r+1,0:2*r+1];X=xs=xx+x0+.5-(tx-dx*ln);Y=yy+y0+.5-(ty-dy*ln)
        a=X*dx+Y*dy;c=-X*dy+Y*dx;v=a/ln;half=petal_shape(wd,ln,v,narrow);m=(v>=0)&(v<=1-notch*np.clip(1-abs(c)/(wd*.16),0,1))&(abs(c)<=half);m=N.binary_opening(m,np.ones((2,2)))
        lit=1 if (-dy*-.6+dx*-.8)<0 else -1                                                       # which side faces the upper left
        s.lay(x0,y0,m,finish(g,m,a,c*lit,half,ln,root=root,bias=bias,lip=lip,veins=veins,wd=wd,streaks=streaks),line,shadow)
    def picture(s,colors):
        o=np.zeros((s.h,s.w,4));al=s.k>=0;o[al,:3]=colors[np.clip(np.round(s.k[al]),0,len(colors)-1).astype(int)];o[al,3]=255;return o
