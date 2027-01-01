"""Drawing kit for big scenery: trunks with bark, leafy crowns, moss, roots. True size, one pixel outlines, light from the upper left."""
import numpy as np,math
from PIL import Image
from scipy import ndimage as N
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)]);R=lambda s:np.array([hx(c) for c in s.split()])
lum=lambda a:a[...,:3]@np.array([.3,.59,.11])
BARK=R('#40202f #5c3038 #7b4540 #9a5d4a #b97b5c #d6a07a');BL=hx('#331a2b')
PINK=R('#8f3a68 #b9507f #dd6f99 #f58fb2 #ffb3c6 #ffd5d6 #fff0e6');PL=hx('#64244e')
TEAL=R('#1f4550 #2a5f5c #38796a #4d9676 #74b383 #a6d096');TL=hx('#173640')
MOSS=R('#3c5f45 #4f7a45 #6a9443 #8aae4c #b4cd68');ML=hx('#2f4c40')
STONE=R('#5f4659 #7f6275 #a08592 #bea2a8 #d9c3bc #efe0d2');SL=hx('#4b3348')
class Art:
    def __init__(s,w,h,seed=1):
        s.w,s.h=w,h;s.d=np.zeros((h,w,4),int);s.g=np.zeros((h,w,4),int);s.r=np.random.default_rng(seed);s.y,s.x=np.mgrid[:h,:w].astype(float)
    def noise(s,a,b=None,k=0):
        n=N.gaussian_filter(np.random.default_rng(k+7).normal(size=(s.h,s.w)),(b or a,a));return n/n.std()
    def lay(s,m,rp,lev,line=None,glow=False):
        m=m.astype(bool);lev=np.zeros((s.h,s.w))+lev
        if line is not None:
            o=N.binary_dilation(m)&~m;s.d[o]=[*line,255];s.g[o]=0
        i=np.clip((lev*len(rp)).astype(int),0,len(rp)-1);s.d[m]=np.c_[rp[i][m],np.full(m.sum(),255)];s.g[m]=s.d[m] if glow else 0
    def trunk(s,P,rad,rp=BARK,line=BL,k=0,groove=1.0,open_top=False):  # thick limb along a path with a width at each point
        P=np.array(P,float);rad=np.array(rad,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(8,int(L[-1]/1.5));t=np.linspace(0,L[-1],n)
        from scipy.interpolate import PchipInterpolator as I
        X,Y,Q=I(L,P[:,0])(t),I(L,P[:,1])(t),I(L,rad)(t);best=np.full((s.h,s.w),9.);side=np.zeros((s.h,s.w));al=np.zeros((s.h,s.w));dx=np.gradient(X);dy=np.gradient(Y);ln=np.hypot(dx,dy);nx,ny=-dy/ln,dx/ln
        for i in range(n):
            a,b=max(0,int(Y[i]-Q[i]-2)),min(s.h,int(Y[i]+Q[i]+3));c,e=max(0,int(X[i]-Q[i]-2)),min(s.w,int(X[i]+Q[i]+3))
            if a>=b or c>=e:continue
            yy,xx=s.y[a:b,c:e],s.x[a:b,c:e];q=np.hypot(xx-X[i],yy-Y[i])/Q[i];w=q<best[a:b,c:e];best[a:b,c:e][w]=q[w];sd=((xx-X[i])*nx[i]+(yy-Y[i])*ny[i])/Q[i];side[a:b,c:e][w]=sd[w];al[a:b,c:e][w]=t[i]
        m=best<=1;flip=1 if nx.mean()>0 else -1;u=side*flip;rr=np.interp(al,t,Q);ang=np.arcsin(np.clip(u,-1,1))
        g=np.sin(ang*(1.6+rr*.20)+2.2*np.sin(al/23+k)+1.3*np.sin(al/9.+k*2))*np.clip(rr/9,.25,1)
        lev=.56-.40*u+groove*(-.17*(g<-.62)+.11*(g>.72))
        if open_top:                                     # a root that grows out of the trunk: no line across its top
            j=np.interp(np.arange(s.w),np.arange(0,s.w+2,2),np.random.default_rng(int(P[0,0])).uniform(-.5,.75,len(np.arange(0,s.w+2,2))));cut=s.y>P[0,1]+(np.round(j*Q[0]))[None,:];o=N.binary_dilation(m)&~m&(s.y>P[0,1]+Q[0]*.5);s.d[o]=[*line,255];s.lay(m&(cut|(s.d[...,3]==0)),rp,lev)
        else:s.lay(m,rp,lev,line)
        return m
    def crown(s,C,rp=PINK,line=PL,cell=7.0,lift=0,glow=.0):   # C: list of (x,y,rx,ry), drawn from back to front
        for(cx,cy,rx,ry) in C:
            a,b=max(0,int(cy-ry-6)),min(s.h,int(cy+ry+7));c,e=max(0,int(cx-rx-6)),min(s.w,int(cx+rx+7));yy,xx=s.y[a:b,c:e],s.x[a:b,c:e]
            J=s.r;gx=np.arange(c-cell,e+cell,cell);gy=np.arange(a-cell,b+cell,cell*.86);pts=np.array([(x+(j%2)*cell/2+J.uniform(-1.3,1.3),y+J.uniform(-1.2,1.2)) for j,y in enumerate(gy) for x in gx])
            from scipy.spatial import cKDTree as T
            dd,ii=T(pts).query(np.c_[xx.ravel(),yy.ravel()],k=2);gap=(dd[:,1]-dd[:,0]).reshape(xx.shape);ii=ii[:,0].reshape(xx.shape);px,py=pts[:,0],pts[:,1];u,v=(px-cx)/rx,(py-cy)/ry;q=u*u+v*v;inside=q<1+J.uniform(-.13,.10,len(q));m=inside[ii]
            z=np.sqrt(np.clip(1-q,0,1));lv=.16+.34*(-u*.62-v*.78)+.44*z+J.uniform(-.085,.085,len(q))+lift-.10*(v>.45);lx,ly=xx-px[ii],yy-py[ii];lev=lv[ii]-.13*((gap<1.25)&(lx+ly>.5))+.12*((np.hypot(lx+cell*.16,ly+cell*.2)<cell*.2)&(lv[ii]>.42))
            M=np.zeros((s.h,s.w),bool);M[a:b,c:e]=m;E=np.zeros((s.h,s.w));E[a:b,c:e]=lev;al=s.d[...,3]>0;o=N.binary_dilation(M)&~M;s.d[o&al]=[*rp[0],255];s.d[o&~al]=[*line,255];s.g[o]=0;s.lay(M,rp,E)
            if glow:
                gl=(J.random(len(q))<glow)&(lv>.55);k=np.zeros((s.h,s.w),bool);k[a:b,c:e]=gl[ii]&m;s.g[k]=s.d[k]
    def leafy(s,m,rp=MOSS,line=ML,lift=0,k=3):         # moss or ground plants, soft clumps
        n=s.noise(1.5,1.3,k);e=N.distance_transform_edt(m);top=np.clip(e-N.shift(e,(2,1),order=0),-2,2);s.lay(m,rp,.48+.09*n+.11*top+lift-.0012*(s.x-s.w/2),line)
    def stone(s,cx,cy,rx,ry,moss=False):
        u,v=(s.x-cx)/rx,(s.y-cy)/ry;m=u*u+v*v<=1;s.lay(m,STONE,.56-.3*u-.42*v,SL)
        if moss:s.lay(m&(v<-.12+.22*np.sin(s.x*.9+cx)),MOSS,.58-.25*u-.3*v)
    def dot(s,x,y,c,glow=None):
        x,y=int(round(x)),int(round(y))
        if 0<=x<s.w and 0<=y<s.h:
            s.d[y,x]=[*hx(c),255];s.g[y,x]=[*hx(glow or c),255] if glow is not False else 0
    def flower(s,x,y,pal=('#ffe6ec','#ff9fc0','#ffd25e','#7d2f5c')):
        x,y=int(round(x)),int(round(y))
        P={(0,-2):0,(-1,-2):0,(1,-2):0,(-2,-1):0,(-1,-1):0,(0,-1):0,(1,-1):1,(2,-1):1,(-2,0):0,(-1,0):0,(1,0):1,(2,0):1,(-2,1):0,(-1,1):0,(0,1):1,(1,1):1,(2,1):1,(-1,2):1,(1,2):1,(0,0):2}
        for (a,b) in P:
            for i,j in((1,0),(-1,0),(0,1),(0,-1)):
                if (a+i,b+j) not in P:s.dot(x+a+i,y+b+j,pal[3],False)
        for (a,b),c in P.items():s.dot(x+a,y+b,pal[c])
    def save(s,n,out='out/',sheet=True):
        al=s.d[...,3]>0;ring=al&~N.binary_erosion(al);bad=ring&(lum(s.d)>105);src=al&~N.binary_dilation(ring);i=N.distance_transform_edt(~src,return_distances=False,return_indices=True);s.d[bad,:3]=(s.d[...,:3][i[0],i[1]][bad]*.30+hx('#3a1a3a')*.35).astype(int);s.g[ring]=0
        im=Image.fromarray(s.d.clip(0,255).astype('uint8'));b=im.getbbox();im.crop(b).save(out+n+'.png');print(n,b[2]-b[0],b[3]-b[1],'box',b,'closed',bad.sum())
        if (s.g[...,3]>0).any():Image.fromarray(s.g.clip(0,255).astype('uint8')).crop(b).save(out+n+'-glow.png')
        return b
