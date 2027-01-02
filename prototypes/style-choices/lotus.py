import sys;sys.path.insert(0,'/tmp/style/opt')
from draw3 import *
MISTC=ramp('#3f6f86 #5b8f9f #7db0b8 #a1cac7 #c4e0d6 #e2f1e2')
def finish_sheet(S,col):
    k=S.k.copy();al=k>=0;k[rim(al)]=0;o=np.zeros((S.h,S.w,4));o[al,:3]=col[np.clip(np.round(k[al]),0,9).astype(int)];o[al,3]=255;return o
def door(o,X,Y,rw,hh,ring=None,kind='mist'):
    """A round-topped doorway with its foot at Y. ring: color of the frame, if it has one."""
    h,w=o.shape[:2];yy,xx=grid(w,h);arch=lambda r,t:(abs(xx-X)<r)&(yy<Y)&((yy>Y-hh+r)|((xx-X)**2+(yy-(Y-hh+r))**2<r*r))&(yy>Y-hh-t)
    if ring is not None:
        m=arch(rw+6,6);m=(abs(xx-X)<rw+6)&(yy<Y)&((yy>Y-hh+rw)|((xx-X)**2+(yy-(Y-hh+rw))**2<(rw+6)**2));o[m,:3]=ring[4];o[m,3]=255;lit=m&(xx-X+(yy-Y+hh-rw)*.6<-rw*.7);o[lit,:3]=ring[5];dk=m&(xx-X>rw*.55);o[dk,:3]=ring[3];o[rim(m),:3]=ring[0]
        for a in np.linspace(-np.pi,0,7)[1:-1]:
            for r in np.arange(rw+1,rw+6,.5):y,x=int(Y-hh+rw+np.sin(a)*r),int(X+np.cos(a)*r);o[y,x,:3]=ring[1]
    m=(abs(xx-X)<rw)&(yy<Y)&((yy>Y-hh+rw)|((xx-X)**2+(yy-(Y-hh+rw))**2<rw*rw));v=(Y-yy)/hh+.035*np.sin(xx/4.5+yy/9);k=np.clip(np.floor(1+v*4.6),1,5);d=N.distance_transform_edt(m);k=np.where(d<5,k-1,k);k=np.where(d<2.5,0,k);o[m,:3]=MISTC[np.clip(k[m],0,5).astype(int)];o[m,3]=255;e=rim(m);o[e,:3]=(94,32,62) if ring is None else ring[0]
def pad(w,h,light=True,seed=1):
    yy,xx=grid(w,h);cx,cy=w/2,h/2;u,v=(xx-cx+.5)/(w/2),(yy-cy+.5)/(h/2);a=np.arctan2(v,u);m=(u*u+v*v<1)&~((abs(a+2.0)<.16)&(u*u+v*v>.02));col=MOSS if light else WATERLEAF;k=np.where(u*.5+v*.7<-.15,4.6,np.where(u*.5+v*.7<.45,4,3.))
    for b in np.linspace(-np.pi,np.pi,8)[:-1]+.35:
        for r in np.arange(.12,.78,.02):
            y,x=int(cy+np.sin(b)*r*h/2),int(cx+np.cos(b)*r*w/2);k[y,x]=2.6
    d=N.distance_transform_edt(m);k[m&(d<=2)&(u+v<-.2)]=5.6;k[m&(d<=3)&(v>.35)]=2.2;k[rim(m)]=0;o=np.zeros((h,w,4));o[m,:3]=col[np.clip(np.round(k[m]),0,6).astype(int)];o[m,3]=255;return o
def lotusA():
    """A: the same flower, drawn from scratch with clean petals: a plain middle, three neat veins and a pale lip."""
    S=Sheet(250,225);g=np.random.default_rng(3);yy,xx=grid(250,225);B=(125,176)
    for ang,ln,wd,b in((-90,150,58,-1.0),(-122,138,54,-.6),(-58,138,54,-1.3),(-106,126,56,-.1),(-74,126,56,-.6),(-150,118,46,0),(-30,118,46,-.8),(-136,104,50,.4),(-44,104,50,-.3),(-172,104,40,.3),(-8,104,40,-.5),(-90,122,76,.9)):
        t=np.radians(ang);S.petal(g,B[0]+np.cos(t)*ln,B[1]+np.sin(t)*ln*.96,ang,ln,wd,b,lip=3.4,veins=3,line=1.,shadow=3,streaks=.25,narrow=.35)
    for x,ang,b in((72,152,.5),(178,28,-.3)):t=np.radians(ang);S.petal(g,B[0]+np.cos(t)*84,B[1]+6+np.sin(t)*60,ang,76,36,b,lip=3.,veins=3,shadow=2,streaks=.25,narrow=.4)
    return finish_sheet(S,PETAL)
def dressed(kind):
    c=np.zeros((240,270,4))
    for x,y,w,h in((8,70,64,30),(196,58,66,32),(214,120,54,26)) if kind=='A' else ((2,150,70,32),(200,146,66,30)):put(c,pad(w,h,False),x,y)
    if kind=='A':o=lotusA();door(o,125,180,22,70);put(c,o,10,6);put(c,pad(96,42),88,180)
    if kind=='B':                                                       # a cottage-sized flower house: the roof is a lotus turned upside down, on a round green base
        yy,xx=grid(270,240);wall=(abs(xx-135)<66-4*np.clip((170-yy)/50,0,1))&(yy>112)&(yy<200-10*((xx-135)/66)**2*-1-10)&(yy<202-9*((xx-135)/66)**2);P=ramp('#68424c #c5977a #d4af8a #debb95 #f0d8ac #f9e6bc #fff2d4');k=np.where((xx-135)/66<-.55,4.6,np.where((xx-135)/66>.5,3,5.));k=np.where((xx-135)/66>.8,2.2,k);k=np.where(yy<126+4*np.sin(xx/6),k-1.3,k);k[rim(wall)]=0;c[wall,:3]=P[np.clip(np.round(k[wall]),0,6).astype(int)];c[wall,3]=255
        S=Sheet(270,150);g=np.random.default_rng(5)
        for y,half,n,ln,wd,b in((138,92,8,44,31,-.3),(112,74,7,42,29,.1),(86,52,5,40,28,.4),(62,28,3,38,27,.7)):
            for i in sorted(range(n),key=lambda i:-abs(i-(n-1)/2)):s=i/(n-1)*2-1;S.petal(g,135+s*half,y-7*abs(s)**2,90-s*46,ln,wd,b-.8*s,lip=3.2,veins=3,shadow=3,streaks=.4)
        put(c,finish_sheet(S,PETAL),0,0);b=finish_sheet((lambda S:[S.petal(np.random.default_rng(2),135+s*9,8+abs(s)*9,-90+s*24,34,19,.9-.5*s,lip=2.6,veins=1,shadow=2,streaks=.3) for s in(-1,1,0)] and S)(Sheet(270,150)),PETAL);put(c,b,0,0)
        o=c;door(o,135,200,21,64,WOOD);put(c,pad(96,40),88,192)
    if kind=='C':                                                       # an open water lily lying flat on its leaf, with a stone arch rising from the middle
        S=Sheet(270,240);g=np.random.default_rng(6)
        for ring,(n,ln,wd,b,sq,cy) in enumerate(((9,112,44,-.5,.62,138),(8,90,42,.2,.66,140))):
            A=[-180+360*(i+.5*ring)/n for i in range(n)]
            for a in sorted(A,key=lambda a:np.sin(np.radians(a))):
                t=np.radians(a);f=np.hypot(np.cos(t),np.sin(t)*sq);x,y=135+np.cos(t)*ln,cy+np.sin(t)*ln*sq;S.petal(g,x,y,np.degrees(np.arctan2(np.sin(t)*sq,np.cos(t))),ln*f,wd*(.62+.38*abs(np.sin(t))+.1),b-.5*np.cos(t)-.3*np.sin(t),lip=3.2,veins=3,shadow=3,streaks=.3,narrow=.45)
        put(c,finish_sheet(S,PETAL),0,8);ST=ramp('#423248 #59424d #765b65 #8e7274 #9e8c86 #b9a599 #cdbcae');door(c,135,166,22,72,ST);put(c,pad(84,36),93,164)
    return c
if __name__=='__main__':
    f=art('faerie-1/front');S=[(art('village/cottage-blossom'),4,70),(art('village/cottage-toadstool'),0,262)];x=160
    o=[dressed(k) for k in 'ABC'];R=S+[(o[0],160,0),(o[1],430,0),(o[2],300,222)]
    for X,Y in((166,190),(440,190),(312,402)):R.append((f,X,Y))
    scene(R,'/tmp/style/opt/lotus.png',710,464,3)
