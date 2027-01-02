import sys;sys.path.insert(0,'/tmp/style/opt')
import draw2
from draw2 import *
def bent(w,h,seed):
    """The same trunk, with two short branches that curve up into the crown."""
    t=trunk(w,h,15,12.5,22,seed);yy,xx=grid(w,h);o=np.zeros_like(t)
    for s in(-1,1):
        k=np.full((h,w),-1.);P=[(w/2+s*7,50),(w/2+s*16,40),(w/2+s*25,26),(w/2+s*31,8),(w/2+s*33,-6)];D=np.full((h,w),-9.);U=np.zeros((h,w))
        for i in range(4):
            d,_=capsule(xx,yy,P[i],P[i+1],7-i*.7,6.3-i*.7);p,q=np.array(P[i]),np.array(P[i+1]);n=np.hypot(*(q-p));u=((xx-p[0])*-(q[1]-p[1])+(yy-p[1])*(q[0]-p[0]))/n/6.5;b=d>D;U[b]=u[b];D=np.maximum(D,d)
        m=D>0;k[m]=np.where(U<-.3,5,np.where(U>.35,3 if s<0 else 2.4,4))[m]-(.6 if s>0 else 0);k[rim(m)]=0;o[m,:3]=WOOD[np.clip(np.round(k[m]),0,6).astype(int)];o[m,3]=255
    put(o,t,0,0);return o
def leafA(col,seed,parts=None,w=150,h=118):
    """A: puffs. Each has a plain light top and, lower down, three rows of round leaves, every leaf a small finished shape."""
    g=np.random.default_rng(seed);parts=parts or [(75,32,33,25),(38,54,30,23),(112,56,30,23),(75,60,35,26),(47,82,28,19),(103,84,29,19)];S=Sheet(w,h);yy,xx=grid(w,h)
    for (X,Y,rx,ry) in parts:
        b0=.7-(X-w/2)/w*1.9-(Y-50)/h*1.5;m=((xx-X)/rx)**2+((yy-Y)/ry)**2<1;S.lay(0,0,m,np.full((h,w),6+b0),1.,2)
        rows=[]
        for v,sc in((1.0,1.),(.66,1.02),(.3,1.04)):
            n=int(round(rx*2*sc*np.sqrt(max(.2,1-(v*.55)**2))/10.5))
            for i in range(n):
                s=(i+.5*(round(v*3)%2)*.5+.25)/(n-.5)*2-1;half=rx*np.sqrt(max(0,1-(v*.98)**2*.72));rows.append((v,s,X+s*half,Y+v*ry+1.5-2*s*s))
        for v,s,px,py in sorted(rows,key=lambda q:-q[0]):S.petal(g,px+g.uniform(-.8,.8),py+g.uniform(-.8,.8),90-s*34,13,12.5*g.uniform(.92,1.1),b0-.8*s-(v-.3)*1.7,lip=1.3 if b0-.8*s-(v-.3)*1.7>-.9 else 0,veins=0,line=1.6,shadow=1,streaks=.3)
        top=((xx-X+rx*.1)/(rx*.86))**2+((yy-Y+ry*.3)/(ry*.64))**2+.05*np.sin(np.arctan2(yy-Y+ry*.3,xx-X)*13)<1;d=top&(yy<Y+ry*.28);S.k[d]=6+b0;S.line[d]=0;hi=((xx-X+rx*.26)/(rx*.48))**2+((yy-Y+ry*.48)/(ry*.34))**2+.1*np.sin(np.arctan2(yy-Y+ry*.48,xx-X+rx*.26)*9)<1;S.k[hi]=7.4+b0
        o_=rim(m|False)&(yy<Y);S.k[o_&d|(o_&m)]=1
    k=S.k.copy();al=k>=0;k[rim(al)]=0;t=len(col)-1;q=np.where(k<=1.6,k,1+(k-1)*(t-1)/8);o=np.zeros((h,w,4));o[al,:3]=col[np.clip(np.round(q[al]),0,t).astype(int)];o[al,3]=255;return o
WHITE=[(176,112,132),(255,226,214),(255,246,236)];ROSE=[(150,46,92),(250,150,166),(255,190,192)]
def domeC(col,seed,fl,w=150,h=116):
    o=dome(col,seed);yy,xx=grid(w,h)
    k0=dome.__globals__;base=o.copy();al=o[...,3]>0
    # paint the old prints over with the plain shade around them, then set clear blossoms on top
    for X,Y,R in((75,30,7),(45,42,6),(101,45,7),(70,58,8),(30,64,6),(119,68,5.5),(94,74,6.5),(52,78,6)):
        q=(np.hypot(xx-X,(yy-Y)*1.1)<R+4)&al;ring=(np.hypot(xx-X,(yy-Y)*1.1)<R+6)&~q&al;v=o[ring][:,:3];u,c=np.unique(v,axis=0,return_counts=True);o[q,:3]=u[c.argmax()]
    for X,Y,R in((82,31,6.5),(49,43,5.5),(108,50,6),(73,59,7),(31,66,5),(124,72,4.5),(97,78,5.5),(53,80,5)):
        m=np.zeros((h,w),bool)
        for j in range(5):a=-np.pi/2+j*2*np.pi/5;m|=((xx-X-np.cos(a)*R*.55)**2+((yy-Y-np.sin(a)*R*.5)*1.1)**2)<(R*.52)**2
        m&=al;o[m,:3]=fl[1];o[m&((xx-X)+(yy-Y)<-R*.1),:3]=fl[2];p=np.pad(m,1);r=~m&(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&al;o[r,:3]=fl[0];c=((xx-X)**2+(yy-Y)**2)<(R*.24)**2;o[c,:3]=(250,200,96)
    return o
def tree3(kind,col,seed,fl=None):
    c=np.zeros((184,150,4));put(c,bent(104,94,seed),23,90);o=leafy([(75,34,35,27),(37,57,30,24),(113,59,30,24),(75,61,37,27),(48,84,27,18),(103,86,28,18)],col,seed) if kind=='A' else roof(col,seed) if kind=='B' else domeC(col,seed,fl);put(c,o,0,{'A':8,'B':10,'C':8}[kind]);return c
if __name__=='__main__':
    R=[(art('village/cottage-blossom'),8,14),(art('village/cottage-toadstool'),4,222)]
    for i,k in enumerate('ABC'):R+=[(tree3(k,GREEN,1+i,WHITE),172+i*160,2),(tree3(k,PINK,4+i,ROSE if 0 else WHITE),172+i*160,200)]
    scene(R,'/tmp/style/opt/trees.png')
