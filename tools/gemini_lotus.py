"""Makes the royal lake entrance. The design (shape, size, layers, doorway) comes from Gemini's calm lotus (art/source/gemini/7-royal-lake-calm.png).
The big lily pad is slid up until it touches the doorway. Then every surface is drawn again on top of those same shapes, the way the cottages are drawn
(tools/cottage_style.py): each petal gets a dark root, broad streaks from root to tip, a folded side, a pale lip and a one-pixel line; the pads get leaf
ribs; the mist gets soft drifting bands.
It saves three pictures: the whole thing, the front layer (the flower without the mist in its doorway, so a faerie walks in behind the petals), and the
night glow. The outside shape of every picture is exactly Gemini's, so the game's walking numbers still fit. usage: python3 tools/gemini_lotus.py"""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe,calm
from declutter import join
from cottage_style import PETAL,MOSS,WATERLEAF,rim,fingers,ramp
LUM=np.array([.3,.59,.11])
o=read(R+'/art/source/gemini/7-royal-lake-calm.png',4);o,k=unfringe(o,[(lambda n:n[0]>n[1]+25,(112,38,76)),(lambda n:n[2]>n[1]+4 and n[1]>120,(112,38,76)),(lambda n:True,(44,92,78))]);o=calm(o,40);print('fringe',k)
H,W=o.shape[:2];yy,xx=np.mgrid[0:H,0:W];c=o[...,:3];al=o[...,3]>0;green=al&(c[...,1]>c[...,0]+4)
pad=al&(yy>189)&(xx<126)&(c[...,0]<=c[...,1]+8);lab,n=N.label(pad);pad=lab==lab[215,70];assert pad.sum()>2000
mist=green&~pad&(xx>78)&(xx<134)&(yy>106)&(yy<200);l2,_=N.label(mist);mist=N.binary_fill_holes(l2==l2[150,105])
UP=12;q=np.zeros_like(o);fl=pad.copy();fo=o.copy();X0,X1=np.nonzero(pad.any(0))[0][[0,-1]];fl[:,X0:X1+1]=pad[:,X0:X1+1][:,::-1];fo[:,X0:X1+1]=o[:,X0:X1+1][:,::-1]      # mirrored, so its notch points away from the doorway
ys,xs=np.nonzero(fl);rest=al&~pad;q[rest]=o[rest]
box=(xx>82)&(xx<126)&(yy>178)&(yy<202);rest&=~(box&~mist&~green&~N.binary_opening(rest&~mist&~green,np.ones((3,3))))      # the thin line along the bottom of the doorway
under=np.zeros((H,W),bool);under[ys-UP,xs]=1;t=under&~(rest&~mist);p=np.zeros_like(o);p[ys-UP,xs]=fo[ys,xs];q[t]=p[t]      # the pad goes in front of the mist and behind the petals
front=rest&~mist&~green;leaf=rest&green&~mist;l3,_=N.label(front);front=l3==np.bincount(l3[front]).argmax()
padded=t;ys,xs=np.nonzero(q[...,3]);ox,oy=xs.min(),ys.min()                    # all positions below are counted from the picture's own corner
# ---------------------------------------------------------------- the petals
# name: root, bend, tip, how light (0 is the roof's main pink), how near (higher is in front), which side is folded over (-1, 1 or 0), the spot used to find it
PETALS=dict(back_left=((82,104),(78,60),(88,14),-.5,1,-1,(86,45)),back_right=((138,92),(141,56),(153,16),.35,1,1,(146,45)),left=((64,150),(34,112),(36,49),-.1,2,-1,(46,93)),
 right=((156,166),(188,126),(206,50),-.5,2,1,(185,98)),near_right=((132,176),(168,116),(145,58),-.9,4,0,(153,112)),low_left=((72,166),(40,146),(4,135),.25,3,1,(36,148)),
 low_right=((154,168),(196,160),(231,146),-.2,3,1,(197,155)),front=((117,180),(154,184),(187,200),.35,6,1,(153,188)),middle=(None,None,None,.9,5,0,(135,120)))
lum=o[...,:3]@LUM;lab,n=N.label(front&(lum>92));near=N.distance_transform_edt(lab==0,return_indices=True)[1];names=list(PETALS);who=np.full((H,W),-1)
for i,k in enumerate(names):X,Y=PETALS[k][6];assert lab[Y+oy,X+ox],k;who[lab==lab[Y+oy,X+ox]]=i
assert lab[130+oy,70+ox];sill=lab==lab[130+oy,70+ox];who[sill]=99;fill=N.distance_transform_edt(who<0,return_indices=True)[1];who=np.where(front,who[fill[0],fill[1]],-1)      # the thin lines between petals go to the nearest petal
order=np.full(120,-1);order[99]=7
for i,k in enumerate(names):order[i]=PETALS[k][4]
rank=np.where(who>=0,order[who],-1);line=np.zeros((H,W),bool)
for d in((0,1),(1,0),(0,-1),(-1,0)):r=np.roll(rank,d,(0,1));w2=np.roll(who,d,(0,1));line|=front&(w2>=0)&(w2!=who)&((rank>r)|((rank==r)&(who>w2)))
yy,xx=np.mgrid[0:H,0:W].astype(float);xx+=.5-ox;yy+=.5-oy;g=np.random.default_rng(8);k_=np.full((H,W),-1.)
def curve(a,b,c):t=np.linspace(0,1,160)[:,None];return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)
def strokes(f,m,a,c,ln,wd,n,wide,add,lo=.1,hi=.92):
    """Brush strokes that run from root to tip and thin out at both ends. a: how far along, 0 to 1. c: across, in pixels."""
    for _ in range(n):
        o_=g.uniform(-.46,.46)*wd;s0=g.uniform(lo,hi-.25);e0=s0+g.uniform(.2,.42);w_=g.uniform(*wide)*np.sqrt(np.clip(1-((a-(s0+e0)/2)/((e0-s0)/2))**2,0,1));f=np.where(m&(abs(c-o_)<w_/2),f+add,f)
    return f
for i,k in enumerate(names):
    root,bend,tip,b,rk,fold,_=PETALS[k];m=who==i;inn=N.distance_transform_edt(m)
    if root is None:                                                                                                # the middle petal is an arch: its streaks run up both sides of the doorway and meet at the tip
        door=mist|(who==99);di=N.distance_transform_edt(~door);do=N.distance_transform_edt(m|door|~front);do=np.where(m,N.distance_transform_edt(m|door),0);u=np.where(m,do/(do+di+1e-6),0);a=np.clip((178-yy)/131,0,1);axis=109-.34*(yy-47);side=np.where(xx<axis,-1,1);c=side*(1-u)*26
        half=np.array([max(4.,(np.nonzero(m[j])[0].max()-np.nonzero(m[j])[0].min())/2) if m[j].any() else 4. for j in range(H)])[:,None];above=np.clip((104-yy)/22,0,1);c=c*(1-above)+np.clip((xx-axis)/half,-1,1)*26*above;wd=52      # above the doorway the streaks gather toward the tip;ln=131.;lit=np.where(side<0,1,-.6)
    else:
        P=curve(root,bend,tip);D=(xx[m][:,None]-P[:,0])**2+(yy[m][:,None]-P[:,1])**2;t=D.argmin(1);T=np.gradient(P,axis=0);T/=np.hypot(*T.T)[:,None];ac=-(xx[m]-P[t,0])*T[t,1]+(yy[m]-P[t,1])*T[t,0];seg=np.hypot(*np.diff(P,axis=0).T).sum()
        a=np.zeros((H,W));a[m]=t/159;lo,hi=(N.gaussian_filter1d(np.array([np.percentile(s_*ac[(abs(t-q)<5)&(s_*ac>0)],97) if ((abs(t-q)<5)&(s_*ac>0)).sum()>2 else 3. for q in range(160)]),5) for s_ in(-1,1))
        u=np.zeros((H,W));u[m]=np.where(ac<0,ac/np.maximum(lo[t],2),ac/np.maximum(hi[t],2)).clip(-1,1);wd=float(np.median(lo+hi));ln=seg;c=u*wd/2;lit=0
    al_=a*ln;f=2.3+3.7*np.clip((al_+fingers(g,c+80,2.2,3.5))/(ln*.36),0,1)**.75                                            # dark root, then the main shade
    f+=np.clip((a+fingers(g,c+160,2.2,.11)-.45)*2.2,0,1)*.8                                                                                   # a little lighter toward the tip
    f=strokes(f,m,a,c,ln,wd,int(wd/5),(4,7),1,.3,.95);f=strokes(f,m,a,c,ln,wd,int(wd/6),(3.5,6),-1,.05,.8)            # broad streaks: the middle-sized parts of a big petal
    f=strokes(f,m,a,c,ln,wd,int(wd/3.2),(1.2,2.2),1,.25,.95);f=strokes(f,m,a,c,ln,wd,int(wd/3.2),(1.2,2.2),-1,.02,.75)    # fine ones
    if root is not None:
        f=np.where(m&(abs(c-.6*np.sin(a*9))<1.05)&(a<.74),f-1.5,f)                                                       # one vein down the middle
        for o_ in(-.27,.27):f=np.where(m&(abs(c-o_*wd*(1.1-.5*a))<.6)&(a<g.uniform(.42,.6)),f-1,f)
        T0=np.array(tip)-np.array(root);left=1 if (-(-.6)*T0[1]+(-.8)*T0[0])>0 else -1                                     # which side faces the upper left
        f=np.where(m&(u*left<-.5+fingers(g,al_+40,4,.06))&(a>.12),f-.8,f);f=np.where(m&(u*left>.5)&(a>.3)&(a<.95),f+.35,f)
        if fold:                                                                                                    # one side is folded over: a pale edge, then a shaded strip that gets wider toward the middle
            s_=fold*u;at=1-.52*np.sin(np.clip(a,0,1)*np.pi)**.8;f=np.where(m&(s_>at),np.where(f>6,5.3,f-1.2)-.5*(s_>at+.28),f);f=np.where(m&(abs(s_-at)*wd/2<.5+.9*np.sin(a*np.pi))&(a>.16),7.6-b*.3,f)
    else:
        f=np.where(m&(abs(xx-axis-.5*np.sin(yy/5))<1.05)&(yy<87)&(a<.93),f-1.4,f)                                          # its middle vein, above the doorway
        for o_ in(-15,-8,8,15):f=np.where(m&(abs(c-o_)<.9)&(yy<88)&(a<.84-abs(o_)*.008),f-1,f)
        f=np.where(m&(c>15+fingers(g,al_+9,5,1.6))&(a<.86),f-1.1,f);f-=np.where(m&(c>0),1.,.3)*np.clip(1-(a+fingers(g,c+190,2.2,.1))*2,0,1)
        f=np.where(m&(di<2.2)&(a>.05),f+1.2,f)                                                                       # a pale edge around the doorway
    thick=1.1+np.clip((a-.5)*2,0,1)*(2.6+fingers(g,c+300,2.2,.8));f=np.where(m&(inn>1)&(inn<=1+thick)&(a>.42),np.maximum(f,8.6),f)            # the pale lip, thickest at the tip
    f+=b
    for reach,drop in((7,1),(3.6,1.2)):ahead=(rank>rk)&front;d=N.distance_transform_edt(~ahead);f=np.where(m&(d<reach+fingers(g,xx*.8+yy*.6,2.2,.9)),np.maximum(f-drop,2),f)     # shade from the petals in front
    k_[m]=np.clip(f,2,9)[m]
m=who==99;k_[m]=np.clip(2.6+1.5*fingers(g,yy,4,.5)+(yy-150)*-.006,2,4)[m];k_[line]=1;k_[rim(front)]=0
q[front,:3]=PETAL[np.round(k_[front]).astype(int)]
# ---------------------------------------------------------------- lily pads: ribs that spread from the notch, each strip between them a little lighter on one side
green=(q[...,3]>0)&~front&~(mist&~padded);lab,n=N.label(green)
for (X,Y),near_ in(((67,180),True),((40,41),False),((174,17),False),((208,102),False)):
    l=lab[Y+oy,X+ox];m=lab==l;assert m.sum()>300,(X,Y);col=MOSS if near_ else WATERLEAF;dx,dy=xx-X,(yy-Y)*1.95;r=np.hypot(dx,dy);an=np.arctan2(dy,dx);size=np.percentile(r[m],96);w_=(an/(2*np.pi)*(11 if near_ else 9)+.35+.03*np.sin(r/5))%1
    f=3.9+(1 if near_ else .2)*0+np.where(w_<.45,.75,0)-np.where(w_>.8,.7,0);f+=np.where((fingers(g,(an+4)*size/2.4,1,.55)>.5)&(r>size*.35)&(r<size*.9),1,0);f-=np.where((fingers(g,(an+9)*size/2.4,1,.55)>.55)&(r<size*.6),1,0)
    f=np.where((np.minimum(w_,1-w_)*2*np.pi/(11 if near_ else 9)*r<.62)&(r<size*.82),f-1.4,f);f=np.where(r<5,2.6,f);f-=np.clip((dx*.6+dy*.5)/size,-.5,1)*1.1
    d=N.distance_transform_edt(m);up=-dx*.5-dy*.9>0;f=np.where((d>1)&(d<2.6+fingers(g,an*size/2,3,.5))&up,6,f);f=np.where((d<3)&~up,2.2,f);below=N.distance_transform_edt(~front);f=np.where(below<4+fingers(g,xx,2,.8),np.maximum(f-1.6,1.4),f)
    k=np.clip(np.round(f),1,6).astype(int);k[rim(m)]=0;q[m,:3]=col[k[m]]
# ---------------------------------------------------------------- the mist in the doorway: pale at the top, deeper toward the water, in soft drifting bands with a few curls
MIST=ramp('#3f6f86 #5b8f9f #74a8b1 #8ab9bc #a1cac7 #b8d9d0 #cee6d9 #e2f1e2');m=mist&~padded;h_=(yy-88)/88
drift=lambda s,a,b:N.gaussian_filter(np.random.default_rng(s).normal(size=(H,W)),(a,b))*np.sqrt(a*b)*3.5
f=4.9-4.6*np.clip(h_,0,1)**.9+.8*drift(3,4,8)+.3*drift(5,2,4)
for X,Y,L_,T_ in((90,113,10,3.2),(106,127,9,3),(86,143,10,3.4),(107,156,9,3)):
    e=((xx-X)/L_)**2+((yy-Y-1.3*np.sin((xx-X)/4.2))/T_)**2;f=np.where(e<1,f+1.1,f);f=np.where((e>=1)&(e<1.9)&(yy>Y),f-.5,f)
d=N.distance_transform_edt(~front);f=np.where(d<8+1.6*np.sin(yy/5+xx/7),f-1,f);f=np.where(d<4.2+1.1*np.sin(yy/4),f-1.5,f);far=N.distance_transform_edt(~(front&((yy<100)|(xx<100))));f=np.where(far<2.4,-1,f);k=join(np.clip(np.round(f)+2,0,7).astype(int),m,12);q[m,:3]=MIST[k[m]]
# ---------------------------------------------------------------- the front layer and the glow
f=np.zeros_like(o);f[front]=q[front];g=np.zeros_like(o);c=q[...,:3];L=c@LUM;hot=front&(L>142);g[hot,:3]=255-(255-c[hot])*.95;g[hot,3]=255
ys,xs=np.nonzero(q[...,3]);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1;print('offset',x0,y0,'size',x1-x0,y1-y0)
for im,n in((q,''),(f,'-front'),(g,'-front-glow')):
    Image.fromarray(im[y0:y1,x0:x1].clip(0,255).round().astype('uint8')).save(R+'/art/valley/entrance-royal-lake'+('-angled' if not n else n)+'.png')
m=np.nonzero(mist);b=[(x-x0,m[0][m[1]==x].max()-y0) for x in(m[1].min()+1,m[1].max()-1)];print('doorway',b)
