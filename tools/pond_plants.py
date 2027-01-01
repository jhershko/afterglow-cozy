"""Draws the pond plants: lily pads, water lilies and cattails, at true size, with night glow for the blooms."""
import numpy as np,math
from PIL import Image
from scipy import ndimage as N
hx=lambda s:[int(s[i:i+2],16) for i in(1,3,5)];R=lambda s:[hx(c) for c in s.split()]
PAD=R('#2c5a52 #3a7a58 #4f9a5c #74b766 #a5d47e');PK=R('#8a2f63 #d4608f #f58fb4 #ffbdd0 #ffe4e2');WH=R('#8a5470 #d9a4b8 #f5d2d6 #fff0e6 #fffaf0');RD=R('#33594a #4b7d4c #6fa052 #9cc665');CT=R('#4f2436 #7a3f3c #a05c45 #c98a5c')
def new(w,h):return np.zeros((h,w,4),'uint8')
def pad(d,cx,cy,rx,ry,cut):
    h,w=d.shape[:2];y,x=np.mgrid[:h,:w];u=(x-cx)/rx;v=(y-cy)/ry;q=u*u+v*v;a=np.arctan2(v,u);df=np.abs((a-cut+math.pi)%(2*math.pi)-math.pi)
    m=(q<=1)&(np.abs(v)<.96)&~((df<.30)&(q>.03));rim=m&~N.binary_erosion(m,border_value=0)
    for Y,X in zip(*np.where(m)):
        l=-u[Y,X]*.35-v[Y,X]*.55;c=3 if l>.22 else 2 if l>-.35 else 1
        k=(a[Y,X]-cut)/(2*math.pi)*9%1
        if (k<.13 or k>.87) and .1<q[Y,X]<.8:c=min(4,c+1)
        d[Y,X]=[*PAD[c],255]
    d[rim]=[*PAD[0],255]
    for Y,X in zip(*np.where(m&~rim&(q>.55)&(v<-.35)&(u<.3))):d[Y,X]=[*PAD[4],255]
    under=N.shift(m,(1,0),order=0)&~m&(v>.35)&((df>.5)|(v>.8));d[under]=[*hx('#25505a'),255]
def bloom(d,g,cx,cy,r,s=1):                          # back petals first, front petals last
    for ang,L,wd,sh in[(-90,7,2.3,2),(-130,7.3,2.3,2),(-50,7.3,2.3,1),(-160,7.6,2.2,2),(-20,7.6,2.2,1),(-112,5.2,2.2,3),(-68,5.2,2.2,2),(-145,5.2,2.3,3),(-35,5.2,2.3,2),(-90,3.6,2.3,3)]:
        a=math.radians(ang);L*=s;wd*=s;ex=math.cos(a);ey=math.sin(a)*.86;h,w=d.shape[:2];y,x=np.mgrid[:h,:w];dx=x-cx;dy=y-cy;t=(dx*ex+dy*ey)/L;n=(-dx*ey+dy*ex);W=wd*np.sin(np.pi*np.clip(t*.86+.12,0,1))**.75
        m=(t>=0)&(t<=1)&(np.abs(n)<=W);o=N.binary_dilation(m)&~m;d[o]=[*r[0],255];g[o]=0
        for Y,X in zip(*np.where(m)):
            c=sh+(1 if t[Y,X]>.72 else 0)-(1 if t[Y,X]<.3 else 0);c=max(1,min(4,c));d[Y,X]=[*r[c],255];g[Y,X]=[*r[c],255]
    for X,Y,c in((-1,0,'#ffc94a'),(0,0,'#ffe07a'),(1,0,'#ffc94a'),(0,-1,'#fff0a8')):d[int(cy)+Y,int(cx)+X]=[*hx(c),255];g[int(cy)+Y,int(cx)+X]=[*hx(c),255]
def save(n,d,g=None):
    im=Image.fromarray(d);b=im.getbbox();im.crop(b).save(f'out/{n}.png')
    if g is not None:Image.fromarray(g).crop(b).save(f'out/{n}-glow.png')
    print(n,b[2]-b[0],b[3]-b[1])
d=new(30,18);pad(d,14,8,11.5,5.6,-.5);save('lily-pad-large',d)
d=new(24,14);pad(d,10,6,7.5,3.7,2.4);save('lily-pad-small',d)
for n,r in(('pink',PK),('white',WH)):
    d=new(36,30);g=new(36,30);pad(d,17,21,12.5,6,.35);bloom(d,g,17,18,r,1.12);save('water-lily-'+n,d,g)
# cattails: a small stand of reeds
d=new(44,54);h,w=d.shape[:2]
def blade(x0,lean,H,wd):
    P=[]
    for k in range(H*2):
        f=k/(H*2-1);P.append((x0+lean*f**1.9,50-H*f,max(.35,wd*(1-f**2.2)*min(1,.55+f*2))))
    m=np.zeros((h,w),bool);L=np.zeros((h,w))
    for x,y,r in P:
        for i in range(int(round(x-r)),int(round(x+r))+1):
            Y=int(round(y))
            if 0<=Y<h and 0<=i<w:m[Y,i]=True;L[Y,i]=(i-x)/max(r,.5)
    o=N.binary_dilation(m)&~m;d[o]=[*RD[0],255]
    for Y,X in zip(*np.where(m)):d[Y,X]=[*RD[3 if L[Y,X]<-.2 and Y<40 else 2 if L[Y,X]<.5 else 1],255]
def tail(x0,lean,H,top):
    pts=[(x0+lean*(k/H)**1.5,50-k) for k in range(H)]
    for x,y in pts:
        X,Y=int(round(x)),int(round(y))
        for i in(-1,1):
            if d[Y,X+i,3]==0:d[Y,X+i]=[*RD[0],255]
        d[Y,X]=[*RD[2],255]
    d[int(50-H),int(round(pts[-1][0]))]=[*RD[0],255]
    for k in range(top):
        x,y=pts[H-5-k];X,Y=int(round(x)),int(round(y));e=k in(0,top-1)
        for i in range(-1 if e else -2,2 if e else 3):
            edge=abs(i)==(1 if e else 2) or e;d[Y,X+i]=[*(CT[0] if edge else CT[3] if i==-1 and 1<k<top-3 else CT[1] if i==1 else CT[2]),255]
blade(21,-15,31,1.3);blade(23,14,28,1.3);tail(20,-6,40,11);tail(24,7,34,10);blade(21,-8,26,1.3);tail(22,1,47,12);blade(23,6,22,1.4);blade(20,-11,17,1.2);blade(24,11,15,1.2)
for X in range(w):                                   # rounded foot
    lim=51-int(abs(X-22)*.45);d[lim:,X]=0
al=d[...,3]>0;e=al&~N.binary_erosion(al);d[e&(d[...,1]>100)]=[*RD[0],255]
save('cattails',d)
