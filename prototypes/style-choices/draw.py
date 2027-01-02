import sys;sys.path.insert(0,'/tmp/style/branch/tools')
import numpy as np
from PIL import Image
from scipy import ndimage as N
from cottage_style import *
WOOD=ramp('#43222c #5f332f #7c4a38 #94603f #ad7a4e #c6955f #dcb078');GREEN=ramp('#1f3a40 #2b4f48 #39664a #4b7f4a #639a4b #84b455 #aecb69')
PINK=ramp('#6a2049 #8b2f58 #b4466b #d55f7c #ef7c8e #fb9ea4 #feb9b8 #ffd3cc')
def put(c,o,x,y):
    h,w=o.shape[:2];ys,xs=np.nonzero(o[...,3]>127);Y,X=ys+int(y),xs+int(x);k=(Y>=0)&(Y<c.shape[0])&(X>=0)&(X<c.shape[1]);c[Y[k],X[k]]=o[ys[k],xs[k]]
def grid(w,h):return np.mgrid[0:h,0:w].astype(float)
def capsule(xx,yy,p,q,r0,r1):
    """A rounded limb from p to q, r0 thick at p and r1 at q. Gives how deep inside each pixel is."""
    d=np.array(q,float)-p;t=np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/(d@d),0,1);return r0+(r1-r0)*t-np.hypot(xx-p[0]-t*d[0],yy-p[1]-t*d[1]),t
def trunk(w,h,top,waist,foot,seed=1,limbs=(),toes=5,lines=4):
    """A plain, sturdy trunk: smooth bell shape, round toes, one light side and one dark side, a few long bark lines."""
    g=np.random.default_rng(seed);yy,xx=grid(w,h);cx=w/2;k=np.full((h,w),-1.);toe=h*.16;y0=0
    for p,q,a,b in limbs:                                                                 # branches first, they go behind
        d,t=capsule(xx,yy,p,q,a,b);m=d>0;u=((xx-p[0])*-(q[1]-p[1])+(yy-p[1])*(q[0]-p[0]))/np.hypot(q[0]-p[0],q[1]-p[1])/max(a,b);f=np.where(u*(1 if q[1]<p[1] else -1)<-.25,5,np.where(u*(1 if q[1]<p[1] else -1)>.35,2.6,4));k[m]=f[m];k[rim(m)]=0
    v=yy/(h-toe);half=waist+(top-waist)*np.clip(1-v*1.8,0,1)**2+(foot-waist)*np.clip((v-.45)/.55,0,1)**2.2;body=(abs(xx-cx+.5)<half)&(yy<h-toe*.75)&(yy>=y0)
    order=sorted(range(toes),key=lambda i:-abs(i-(toes-1)/2));T=[]
    for i in order:                                                                       # toes: outer ones first, the middle one in front
        s=(i-(toes-1)/2)/((toes-1)/2);e=(cx+s*(foot*1.34),h-5-4*abs(s)**1.5*(h/90)-2*(1-abs(s)));st=(cx+s*foot*.62,h-toe*1.55);d,t=capsule(xx,yy,st,e,foot*.3,max(4,foot*.15));T.append((d>0,s))
    allm=body.copy()
    for m,s in T:allm|=m
    u=(xx-cx+.5)/np.maximum(half,1);wob=N.gaussian_filter1d(g.normal(size=h),5)[:,None]*.45
    f=np.where(u+wob<-.5,5.,np.where(u+wob<.22,4.,np.where(u+wob<.66,3.,2.)));k[body]=f[body]
    for m,s in T:
        p=m&~N.binary_erosion(m,iterations=1);d=N.distance_transform_edt(m);hi=np.roll(np.roll(m,2,0),2,1);lo=np.roll(np.roll(m,-3,0),-2,1);b=4-(s>.3)-(s>.75)+(s<-.6)*.5;q=np.full((h,w),b);q[m&~hi&(yy>h-toe*1.25)]=min(5.6,b+1.2);q[m&~lo]=b-1;new=m&((yy>h-toe*1.3-3*np.sin(xx*1.1))|~body);k[new]=q[new];edge=p&(yy>h-toe*1.35)&(yy>h-toe*.9-abs(s)*3);k[edge]=1
    ln=[(-.62,.1,.72),(-.2,.3,.95),(.18,.05,.6),(.5,.28,.9),(.02,.62,.98),(-.42,.5,.9)][:lines]   # a few long lines, each with a lighter edge on its left
    for o_,a,b in ln:
        for y in range(int(a*(h-toe)),int(b*(h-toe))):
            hw=half[y,0];x=int(round(cx-.5+o_*hw+1.2*np.sin(y/11+o_*9)));
            if body[y,x]:k[y,x]=max(1.4,k[y,x]-2);
            if body[y,x-1] and y<b*(h-toe)-4:k[y,x-1]=min(6,k[y,x-1]+.9)
    k[rim(allm)|(k<0)&False]=0;k[rim(k>=0)&(yy>0)]=0;o=np.zeros((h,w,4));al=k>=0;o[al,:3]=WOOD[np.clip(np.round(k[al]),0,6).astype(int)];o[al,3]=255;return o
def puff(rx,ry,col,seed,leaf=8,dark=0.,marks=3):
    """A: a round puff of leaves. Flat shades, and every border between two shades is a row of round leaf tips."""
    g=np.random.default_rng(seed);w,h=int(rx*2+12),int(ry*2+12);yy,xx=grid(w,h);cx,cy=w/2,h/2
    def scallop(X,Y,R1,R2,n,amp,ph):
        a=np.arctan2((yy-Y)/R2,(xx-X)/R1);r=np.hypot((xx-X)/R1,(yy-Y)/R2);return r-(1-amp+amp*abs(np.sin(a*n/2+ph))**.7)
    n=max(8,int(np.pi*(rx+ry)/leaf));m=scallop(cx,cy,rx,ry,n,.11,g.uniform(0,3))<0;k=np.where(m,2.,-1);top=len(col)-1
    for i,(sh,sx,sy) in enumerate(((.9,-.05,-.07),(.72,-.13,-.17),(.5,-.22,-.28),(.27,-.28,-.38))):
        b=scallop(cx+sx*rx,cy+sy*ry,rx*sh,ry*sh,max(5,int(n*sh)),.13,g.uniform(0,3))<0;b&=m;und=np.roll(b,1,0)&~b&m;k[und]=np.maximum(k[und]-.9,1);k[b]=3+i*(top-3)/3
    for _ in range(marks):                                                                 # a few single leaves, two tips side by side
        a=g.uniform(-.6,3.7);r=g.uniform(.45,.72);X,Y=int(cx+np.cos(a)*rx*r),int(cy+np.sin(a)*ry*r)
        for dx,dy in((-3,0),(-2,1),(-1,1),(0,0),(1,1),(2,1),(3,0)):
            if 0<=Y+dy<h and 0<=X+dx<w and m[Y+dy,X+dx]:k[Y+dy,X+dx]=max(k[Y+dy,X+dx]-1.1,1)
    k=np.where(m,np.maximum(k-dark,1),-1);k[rim(m)]=0;o=np.zeros((h,w,4));o[m,:3]=col[np.clip(np.round(k[m]),0,top).astype(int)];o[m,3]=255;return o
def shingle(rx,ry,col,seed,lw=11,lh=11,dark=0.,lip=True):
    """B: a dome covered in tidy rows of hanging leaves or petals, like the cottage roofs."""
    g=np.random.default_rng(seed);w,h=int(rx*2+lw+6),int(ry*2+lh+6);S=Sheet(w,h);cx,cy=w/2,ry+3;rows=max(3,int(round(ry*2/(lh*.62))))
    for r in range(rows-1,-1,-1):
        v=(r+.9)/rows;y=3+v*ry*2;half=rx*np.sqrt(max(0,1-((v*2-1)**2)*.96)) if v>.5 else rx*np.sin(v*np.pi);half=max(half,lw*.3);n=max(1,int(round(half*2/(lw*.86))));
        for i in sorted(range(n),key=lambda i:abs(i-(n-1)/2),reverse=True):
            s=0 if n==1 else (i+(.0 if r%2 else .0))/(n-1)*2-1;x=cx+s*half*.96;ang=90+s*-26*(1-.3*v);b=1.0-s*.9-v*1.5-dark+(.4 if r==0 else 0)
            S.petal(g,x,y+lh*.35+(1-abs(s))*2,ang,lh*1.35,lw*g.uniform(.96,1.1),b,lip=1.5 if lip else 0,veins=1,line=1.,shadow=1,streaks=.45)
    k=S.k.copy();al=k>=0;k[rim(al)]=0;t=len(col)-1;o=np.zeros((h,w,4));q=np.where(k<=1.5,k,1+(k-1)*(t-1)/8);o[al,:3]=col[np.clip(np.round(q[al]),0,t).astype(int)];o[al,3]=255;return o
def cap(rx,ry,col,seed,marks,flower=None):
    """C: one big smooth crown like a mushroom cap, with a few leaf prints instead of leaves everywhere."""
    g=np.random.default_rng(seed);w,h=int(rx*2+12),int(ry*2+12);yy,xx=grid(w,h);cx,cy=w/2,h/2;u,v=(xx-cx)/rx,(yy-cy)/ry;a=np.arctan2(v,u);r=np.hypot(u,v*np.where(v>0,1.18,1));edge=.95-.06*abs(np.sin(a*7+.6))**.6*-1-.05;m=r<edge+.0
    s=u*.55+v*.85+.05*np.sin(a*9+1);top=len(col)-1;k=np.full((h,w),-1.);f=np.interp(s,[-.95,-.6,-.1,.35,.75],[top-.2,top-1,top-2,top-3,top-4]);f=np.round(f);k[m]=np.maximum(f,1.6)[m];spots=[]
    for _ in range(4000):
        if len(spots)>=marks:break
        X,Y=g.uniform(8,w-8),g.uniform(8,h-8);
        if r[int(Y),int(X)]>.82 or any(np.hypot(X-p,Y-q)<15 for p,q in spots):continue
        spots.append((X,Y));t=g.uniform(-.5,.5)+u[int(Y),int(X)]*.6+np.pi/2
        for dt,sz in((-.95,5),(.95,5),(0,6.5)):                                            # three leaves from one point
            d,tt=capsule(xx,yy,(X,Y),(X+np.cos(t+dt)*sz,Y+np.sin(t+dt)*sz),1.,2.6);l=(d>0)&m;k[l]=np.minimum(k[l]+1.15,top);e=rim(l)&(yy>Y-1);k[e]=np.maximum(k[e]-2.1,1.2)
    k[rim(m)]=0;o=np.zeros((h,w,4));o[m,:3]=col[np.clip(np.round(k[m]),0,top).astype(int)];o[m,3]=255;return o
def tree(kind,col,seed=1):
    c=np.zeros((180,150,4));t=trunk(110,84,15,13,24,seed,limbs=(((48,34),(24,8),6,4),((62,34),(88,8),6,4)));put(c,t,20,94);g=np.random.default_rng(seed+5)
    if kind=='A':
        for X,Y,rx,ry,d in((75,34,36,27,0),(36,60,29,23,0),(114,62,29,23,1),(74,64,33,25,.3),(50,90,27,19,.7),(100,92,27,19,1.3)):o=puff(rx,ry,col,int(X+Y)+seed,8,d);put(c,o,X-o.shape[1]/2,Y-o.shape[0]/2)
    if kind=='B':
        for X,Y,rx,ry,d in((75,36,34,28,0),(36,62,28,23,.2),(114,64,28,23,1),(75,72,32,26,.5)):o=shingle(rx,ry,col,int(X+Y)+seed,12,12,d);put(c,o,X-o.shape[1]/2,Y-o.shape[0]/2)
    if kind=='C':o=cap(66,50,col,seed+3,15);put(c,o,75-o.shape[1]/2,54-o.shape[0]/2)
    return c
if __name__=='__main__':
    G=np.asarray(Image.open('/tmp/style/after/d.png').convert('RGB')).astype(float)
    s=1480/980;back=Image.fromarray(G.astype('uint8')).resize((980,551),0).crop((560,300,980,540))
    W=Image.new('RGB',(660,390))
    for X in range(0,660,420):
        for Y in range(0,390,240):W.paste(back,(X,Y))
    c=np.dstack([np.asarray(W).astype(float),np.full((390,660),255.)])
    for i,k in enumerate('ABC'):put(c,tree(k,GREEN,1+i),170+i*160,6);put(c,tree(k,PINK,4+i),170+i*160,200)
    h=np.asarray(Image.open('/tmp/style/branch/art/village/cottage-blossom.png').convert('RGBA')).astype(float);put(c,h,8,14);h=np.asarray(Image.open('/tmp/style/branch/art/village/cottage-toadstool.png').convert('RGBA')).astype(float);put(c,h,4,218)
    Image.fromarray(c[...,:3].clip(0,255).astype('uint8')).resize((1980,1170),0).save('/tmp/style/opt/trees.png')
