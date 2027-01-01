"""Draws four Acorn cottage options. Keeps Gemini's door, windows and body; the roofs, stems and trims are drawn here, one pixel at a time."""
import numpy as np,math,sys
from PIL import Image
from scipy import ndimage as N
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)]);ramp=lambda s:[hx(c) for c in s.split()]
W,H,OX,OY=176,192,19,20;CX=OX+69;rng=np.random.default_rng
lum=lambda c:c@np.array([.3,.59,.11])
B0=np.asarray(Image.open('acorn.png').convert('RGBA')).astype(int);bh,bw=B0.shape[:2];yy0,xx0=np.mgrid[:bh,:bw]
door=(xx0>=48)&(xx0<=90)&(yy0>=109)&((yy0>=128)|(((xx0-69)/21.5)**2+((yy0-129)/20.5)**2<=1.03))
winL=(xx0>=15)&(xx0<=37)&(yy0>=104)&(yy0<=139);winR=(xx0>=100)&(xx0<=122)&(yy0>=104)&(yy0<=139)
for w,c in((winL,26.5),(winR,111)):w&=(yy0>=115)|(((xx0-c)/11)**2+((yy0-115)/11.5)**2<=1.05);w&=~((yy0<132)&(np.abs(xx0-c)>(10.5 if c<50 else 9.5)));w&=(yy0<(136+(xx0-15)/22*3.4 if c<50 else 139.4-(xx0-100)/22*3.4))
body=(B0[...,3]>0)&(yy0>=89);ringb=body&~N.binary_erosion(B0[...,3]>0);wall=body&~door&~winL&~winR
pane=(winL|winR)&(B0[...,0]>225)&(B0[...,1]>175)
def blank():return np.zeros((H,W,4),int)
def put(d,s,x,y,m=None):
    h,w=s.shape[:2];m=(s[...,3]>0) if m is None else m&(s[...,3]>0);ys,xs=np.where(m);k=(ys+y>=0)&(ys+y<H)&(xs+x>=0)&(xs+x<W);d[ys[k]+y,xs[k]+x]=s[ys[k],xs[k]]
def remap(s,m,rp,lo=70,hi=190):                     # keep the light and grain, swap the colors
    o=s.copy();t=np.clip((lum(s[...,:3].astype(float))-lo)/(hi-lo),0,.999);i=(t*len(rp)).astype(int);r=np.array(rp);o[m,:3]=r[i[m]];return o
def base(wallramp,lineC,frame=None,doorR=None,lo=78,hi=168):
    s=remap(B0,wall,wallramp,lo,hi);s[ringb&wall,:3]=lineC
    if frame:
        fm=(winL|winR)&~pane;s=remap(s,fm,frame,45,140)
    if doorR:
        dm=door&~((xx0>73)&(xx0<84)&(yy0>136)&(yy0<152)&(B0[...,0]-B0[...,2]>88)&(B0[...,1]>100))&~((B0[...,2]>B0[...,0]-12));s=remap(s,dm,doorR,45,150)
    s[~body]=0;return s
def shadow(s,m,f=.72,tint=(70,30,70)):
    s[m,:3]=(s[m,:3]*f+np.array(tint)*(1-f)*.5).astype(int)
# ---- roof of overlapping scales ----
def roof(d,top,bot,hw,bend,rows,ramps,line,per=9,shape='round',dip=7,seed=1,rim=None,glow=None,light=1.0,hmul=1.9):
    R=rng(seed);span=bot-top;cap=np.zeros((H,W),bool)
    cxf=lambda y:CX+bend*max(0,(bot-y)/span)**3
    for y in range(top,bot+1):
        w=hw((y-top)/span);c=cxf(y);cap[y,max(0,int(round(c-w))):int(round(c+w))+1]=True
    cu=(np.mgrid[:H,:W][1]-CX)/hw(1.0);yyy=np.mgrid[:H,:W][0];cap&=yyy<=bot+dip*(1-cu**2)-dip*.35;sil=N.distance_transform_edt(~cap)
    rl=ramps(1,0,R);ci=np.clip(((.5-.42*cu)*len(rl)).astype(int),0,len(rl)-1);d[cap]=np.c_[np.array(rl)[ci][cap],np.full(cap.sum(),255)]
    rowsY=[top+span*((j+1)/rows)**.92 for j in range(rows)]
    for j in range(rows-1,-1,-1):
        yb=rowsY[j];t=(yb-top)/span;w=hw(min(1,t));pitch=yb-(rowsY[j-1] if j else top-4);h=pitch*hmul
        for i in range(-per,per+1):
            th=(i+(.5 if j%2 else 0))*math.pi/per
            if abs(th)>math.pi/2*1.02:continue
            u=math.sin(th);sw=max(2.2,w*math.pi/per*math.cos(th)*.56+.9);sx=cxf(yb)+w*u*.985;tip=yb+dip*t*(1-u*u)-dip*.35*t;rp=ramps(t,u,R);n=len(rp)
            L=(.60-.34*u-.10*t)*light+R.uniform(-.05,.05)
            y0,y1=int(tip-h),int(round(tip));m={}
            for y in range(y0,y1+1):
                v=(tip-y)/h
                if v<0:v=0
                if shape=='round':k=math.sqrt(max(0,1-(1-min(1,v/.42))**2))
                elif shape=='leaf':k=min(1,(v/.5)**.72)
                else:k=min(1,(v/.34)**.55)
                for x in range(int(round(sx-sw*k)),int(round(sx+sw*k))+1):
                    if 0<=x<W and 0<=y<H and (sil[y,x]<1.5 or(v<.22 and sil[y,x]<2.3)or y>bot):m[(y,x)]=((x-sx)/max(sw,1),v)
            for (y,x),(a,v) in m.items():
                out=((y+1,x) not in m)or((y,x-1) not in m)or((y,x+1) not in m)
                if out:d[y,x]=[*line,255];continue
                near=((y+2,x) not in m)or((y+1,x-1) not in m)or((y+1,x+1) not in m)
                q=L-.26*a*.6-.55*max(0,v-.42)
                if near and v<.4:
                    q+=.2
                    if rim is not None and u<.97:
                        d[y,x]=[*rim[min(len(rim)-1,int(max(0,1-L)*len(rim)))],255]
                        if glow is not None:glow[y,x]=[*rim[0],255]
                        continue
                if abs(x-sx)<.6 and v>.18 and sw>4:q-=.13
                d[y,x]=[*rp[int(np.clip(q,0,.999)*n)],255]
                if glow is not None:glow[y,x]=0
            if glow is not None:
                for (y,x) in m:
                    if (d[y,x,:3]==line).all():glow[y,x]=0
    return cxf
def stroke(d,pts,rad,rp,line):                     # a twig: round brush along a path, lit from the left
    P=[];
    for (x0,y0,r0),(x1,y1,r1) in zip([(*p,r) for p,r in zip(pts,rad)][:-1],[(*p,r) for p,r in zip(pts,rad)][1:]):
        n=int(max(abs(x1-x0),abs(y1-y0))*3)+1
        for k in range(n):t=k/n;P.append((x0+(x1-x0)*t,y0+(y1-y0)*t,r0+(r1-r0)*t))
    m=np.zeros((H,W));yy,xx=np.mgrid[:H,:W];bst=np.full((H,W),9.);side=np.zeros((H,W))
    for x,y,r in P:
        q=np.hypot(xx-x,yy-y)/max(r,.6);c=q<bst;side[c]=((xx-x)/max(r,.6))[c];bst[c]=q[c]
    m=bst<=1;ms=N.binary_dilation(m);d[ms]=[*line,255]
    i=np.clip(((.62-side*.5+((yy*3+xx)%7==0)*-.16)*len(rp)).astype(int),0,len(rp)-1);d[m,:3]=np.array(rp)[i][m]
def spiral(x,y,r,turn,a0,sgn=1):
    return [(x+r*(1-k/26)*math.cos(a0+sgn*k/26*turn),y+r*(1-k/26)*math.sin(a0+sgn*k/26*turn)) for k in range(24)]
def blob(d,m,rp,line,seed=3,sc=2.2):                # soft moss with its own outline
    R=rng(seed);n=N.gaussian_filter(R.normal(size=(H,W)),sc)*sc+N.gaussian_filter(R.normal(size=(H,W)),.75)*.55;n=(n-n.min())/(n.max()-n.min());yy,xx=np.mgrid[:H,:W]
    e=N.distance_transform_edt(m);up=e-N.shift(e,(2,1),order=0);q=.45+.35*(n-.5)*2+.10*np.clip(up,-2,2)-.0022*(xx-CX)
    i=np.clip((q*len(rp)).astype(int),0,len(rp)-1);d[m]=np.c_[np.array(rp)[i][m],np.full(m.sum(),255)];ed=m&~N.binary_erosion(m);d[ed,:3]=line
def flower(d,x,y,g,pal,big=1):
    pts=[(0,-1),(-1,0),(1,0),(0,1)] if not big else [(a,b) for a in range(-2,3) for b in range(-2,3) if not(abs(a)==2 and abs(b)==2) and (a,b) not in((0,-2),(0,2),(-2,0),(2,0),(0,0))]
    l=pal[2]
    for dx,dy in pts:
        for ax,ay in((1,0),(-1,0),(0,1),(0,-1)):
            if (dx+ax,dy+ay) not in pts and (dx+ax,dy+ay)!=(0,0) and d[y+dy+ay,x+dx+ax,3]:d[y+dy+ay,x+dx+ax,:3]=l;g[y+dy+ay,x+dx+ax]=0
    for dx,dy in pts:d[y+dy,x+dx]=[*pal[0 if dx+dy<1 else 1],255];g[y+dy,x+dx]=[*pal[0 if dx+dy<1 else 1],255]
    d[y,x]=[*pal[3],255];g[y,x]=[*pal[3],255]
def finish(d,g,tint):                               # closed outline all the way around
    al=d[...,3]>0;r=al&~N.binary_erosion(al);ok=al&~N.binary_dilation(r);i=N.distance_transform_edt(~ok,return_distances=False,return_indices=True)
    for y,x in zip(*np.where(r)):
        if lum(d[y,x,:3].astype(float))>92:d[y,x,:3]=tint(d[i[0][y,x],i[1][y,x],:3],y)
        g[y,x]=0
    return d,g
def eave(d,s):                                      # soft shadow where the roof hangs over the wall
    for x in range(W):
        c=[y for y in range(100,128) if d[y,x,3] and (0<=y-OY<bh and 0<=x-OX<bw and wall[y-OY,x-OX]) and (d[y,x,:3]==s[y-OY,x-OX,:3]).all()]
        if c:
            for k,f in((0,.62),(1,.66),(2,.74),(3,.82),(4,.9),(5,.95)):
                y=c[0]+k
                if wall[y-OY,x-OX]:d[y,x,:3]=(d[y,x,:3]*f+np.array([60,25,60])*(1-f)*.5).astype(int)
def foot(d,m):                                      # cut away wall that would show below the trim
    for x in range(W):
        ys=np.where(m[:,x])[0]
        if len(ys):d[ys.max()+1:,x]=0
def mound(seed,inner=21,outer=57,h=9,rag=2.2):      # ragged ground trim on both sides of the door
    yy,xx=np.mgrid[:H,:W];a=np.abs(xx-CX);n=N.gaussian_filter1d(rng(seed).normal(size=W),1.6);n/=n.std();t=(a-inner)/(outer-inner)
    top=187-(h*(.55+.6*t)+n[None,:]*rag)*np.sqrt(np.clip(1-t**5,0,1));bot=187-6*np.clip(t,0,1)**2.2;return (a>=inner)&(a<=outer)&(yy>=top)&(yy<=bot)&(t<=1)
def panes(g,d,s):
    m=np.zeros((H,W),bool);ys,xs=np.where(pane);m[ys+OY,xs+OX]=True;g[m]=d[m]
mossR=ramp('#3c5f45 #4f7a45 #6a9443 #8aae4c #a9c65c');
def crop(f,cond):
    a=np.asarray(Image.open(f).convert('RGBA')).astype(int).copy();y,x=np.mgrid[:a.shape[0],:a.shape[1]];a[~cond(a,y,x)]=0;return a
