"""Draws faerie wings and renders their flap as clean pixel frames.
Top and bottom wings come from the same petal recipe, so they always look like a pair.
usage: wing_flap.py outputfolder"""
import sys,json,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
# ribbon_*: tails are springy ribbons. A low tip number makes the end looser and later; more damping makes it calmer.
# Motion. Times are fractions of one flap. follow = how long the bottom wing waits after the top one.
S=dict(frames=30,secondsPerFlap=1.1,back=40,forward=-10,lift=6,tip_lag=.08,follow=.07,tilt=.4,ribbon_base=26,ribbon_tip=9,ribbon_damping=1.0)
# Three amounts of movement to choose from. follow is the bottom wing's wait, about 0.08 seconds in each.
MOTIONS={
 'gentle':dict(frames=30,secondsPerFlap=1.1,back=40,forward=-10,lift=6,follow=.072,ribbon_tip=9),
 'calm':dict(frames=38,secondsPerFlap=1.5,back=29,forward=-7,lift=4,follow=.055,ribbon_tip=7),
 'drifting':dict(frames=50,secondsPerFlap=2.2,back=21,forward=-5,lift=3,follow=.038,ribbon_tip=5),
}
TOP=dict(angle=-31,length=31,width=8.2,widest=.60,tip=.55,bend=-1.5);BOT=dict(angle=33,length=27,width=7.0,widest=.60,tip=.55,bend=1.5)
PINK=[(0,'#a9659a'),(.2,'#c98bbb'),(.38,'#e6b4d8'),(.55,'#f8cfe8'),(.74,'#ffe2f0'),(.9,'#fff0dc')]
BLOOM=[(0,'#d98a4a'),(.17,'#ffcf6e'),(.32,'#fff0c4'),(.47,'#ffdfe0'),(.64,'#ffbfd3'),(.8,'#ff9cbf'),(.93,'#f4739f')]
STAR=[(0,'#5a458f'),(.2,'#735bb0'),(.38,'#8f76cc'),(.54,'#ae90de'),(.7,'#cda9e8'),(.86,'#eec4ec')]
GOLD,MINT,WHITE='#ffe06a','#a8ffd0','#fffbe6'
# lobes: a petal can be split into two halves for a heart-shaped tip. tail: points in game pixels from the shoulder, then its width at each end.
# stars: how far out, how far across, size, color, when it twinkles.
WINGS={
 'blossom':dict(colors=BLOOM,line='#963a68',vein='#f08fb0',
   top=dict(TOP,length=31,lobes=[(-11,.66),(11,.66)],tip=.42,widest=.68),bottom=dict(BOT,length=26,lobes=[(-12,.66),(12,.66)],tip=.42,widest=.68)),
 'blossomtails':dict(colors=BLOOM,line='#963a68',vein='#f08fb0',
   top=dict(TOP,length=31,lobes=[(-11,.66),(11,.66)],tip=.42,widest=.68),
   bottom=dict(BOT,angle=22,length=24,width=7.4,lobes=[(-11,.66),(11,.66)],tip=.42,widest=.66,tails=[
     dict(points=[(7,5),(12,10.5),(16,14.2),(20.6,17.4),(25.6,18.6),(30.4,16.2)],thick=(12,2.8),petal=1.5)])),
 'tails':dict(colors=PINK,line='#7d4675',vein='#b877aa',
   top=dict(TOP,length=30,tails=[dict(points=[(13,-8),(20,-12.6),(26,-17),(31,-21.5)],thick=(12,2.6))]),
   bottom=dict(BOT,angle=31,length=22,tails=[dict(points=[(7,5),(13,10.6),(18,14.4),(23.4,17.8),(29,18.8),(34.6,16)],thick=(12,2.6),spark=(1.7,GOLD))])),
}
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
Wd,Ht,ox,oy,ss=52,80,2,40,4
ROOT={'top':(0,0),'bottom':(0,3)}
def local(w,u,v,turn=0,slim=1):
    """u: 0 at the body to 1 at the tip. v: -1 to 1 across. Returns game pixels from the shoulder."""
    b=w['tip'];a=b*w['widest']/(1-w['widest']);f=np.clip(u,0,1)**a*np.clip(1-u,0,1)**b/(w['widest']**a*(1-w['widest'])**b)
    X=u*w['length'];Y=v*w['width']*slim*f+w['bend']*u**2;t=np.radians(w['angle']+turn);return X*np.cos(t)-Y*np.sin(t),X*np.sin(t)+Y*np.cos(t)
ease=lambda p:.5-.5*np.cos(2*np.pi*(p-.06*np.sin(2*np.pi*p)))
def place(x,y,u,p,part):
    e=ease(p-S['tip_lag']*u**1.5-(S['follow'] if part=='bottom' else 0))
    th=np.radians(S['forward']+(S['back']-S['forward'])*e);ph=np.radians(S['lift']*(e-.35))
    X=x*np.cos(ph)+y*np.sin(ph);Y=y*np.cos(ph)-x*np.sin(ph)
    return X*np.cos(th),Y-X*np.sin(th)*S['tilt'],np.cos(th)
def smooth(P,n=300):
    P=np.array(P,float);N=len(P);o=[]
    for t in np.linspace(0,N-1,n):
        i=min(int(t),N-2);f=t-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def splat(x,y,u,p,part,cut=.45,at3=None):
    X,Y,l=at3 if at3 else place(x,y,u,p,part);ix=np.floor((X+ox)*ss).astype(int);iy=np.floor((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss)
    n=np.zeros((Ht*ss,Wd*ss));D=n.copy();L=n.copy();at=(iy[ok],ix[ok]);np.add.at(n,at,1);np.add.at(D,at,u[ok]);np.add.at(L,at,l[ok])
    f=nd.binary_closing(np.pad(n>0,4),np.ones((3,3)))[4:-4,4:-4];g=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3));N=np.maximum(g(n),1)
    return (g(f.astype(float))/ss**2>=cut)&(g(n)>0),g(D)/N,g(L)/N
def ribbon(t,part,N=48):
    """Runs a springy ribbon through several flaps until it repeats, and returns where its middle line is in every frame."""
    rx,ry=ROOT[part];c=smooth(t['points'],N)+[rx,ry];s=np.linspace(0,1,N);A=c[0];soft=np.clip((s-.12)/.5,0,1);soft=soft*soft*(3-2*soft);u=.35+.3*np.minimum(1,s*2)
    def aim(p):
        X,Y,l=place(c[:,0],c[:,1],u,p,part);AX,AY,la=place(np.full(N,A[0]),np.full(N,A[1]),u,p,part)
        th=np.arccos(np.clip(la,-1,1));fx=AX+(c[:,0]-A[0])*(.45+.55*la);fy=AY+(c[:,1]-A[1])-(c[:,0]-A[0])*np.sin(th)*.22
        return np.c_[X+(fx-X)*soft,Y+(fy-Y)*soft],la
    F=S['frames'];sub=24;dt=S['secondsPerFlap']/F/sub;w=S['ribbon_base']*(S['ribbon_tip']/S['ribbon_base'])**np.clip((s-.1)/.9,0,1)**.8;w=w[:,None];z=S['ribbon_damping'];x,_=aim(0);v=np.zeros_like(x);seg=np.hypot(*np.diff(c,axis=0).T);out=[]
    for k in range(7*F*sub):
        p=k/(F*sub);g,la=aim(p%1)
        if k>=6*F*sub and k%sub==0:
            q=x.copy();q[s<.1]=g[s<.1]                                        # the base stays fixed to the wing
            for i in range(1,N):                                              # keep the ribbon close to its true length
                d=q[i]-q[i-1];n=np.hypot(*d)+1e-9;lim=np.clip(n,seg[i-1]*(.6+.3*la[i]),seg[i-1]*1.08);q[i]=q[i-1]+d/n*lim
            q=nd.gaussian_filter1d(q,1.6,axis=0,mode='nearest');out.append((q,la.copy()))
        v+=dt*(w*w*(g-x)-2*z*w*v);x=x+dt*v
    return out
def tail_shape(t,line,la):
    """Gives the middle line its width. Returns many points covering the ribbon, how far along each one is, and how much it faces us."""
    s=np.linspace(0,1,len(line));S2=np.linspace(0,1,300);c=np.c_[np.interp(S2,s,line[:,0]),np.interp(S2,s,line[:,1])];l=np.interp(S2,s,la)
    d=np.gradient(c,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;n=np.c_[-d[:,1],d[:,0]];h=(t['thick'][0]+(t['thick'][1]-t['thick'][0])*S2**.62)/2+t.get('petal',0)*np.exp(-((S2-.88)/.09)**2);h=np.maximum(h*(.6+.4*l),1.15)
    P=[];
    for q in np.linspace(-1,1,44):P.append(c+n*(h*q)[:,None])
    P=np.concatenate(P);return P[:,0],P[:,1],np.tile(S2,44),np.tile(l,44)
def disc(cx,cy,r):
    a,b=np.meshgrid(np.linspace(-1,1,40),np.linspace(-1,1,40));k=a*a+b*b<=1;return cx+a[k]*r,cy+b[k]*r
def frame(W,f):
    p=f/S['frames']
    out=np.zeros((Ht,Wd,4))
    for part in ('bottom','top'):
        w=W[part];rx,ry=ROOT[part];U,V=np.meshgrid(np.linspace(0,1,560),np.linspace(-1,1,320));U=U.ravel();V=V.ravel();xs=[];ys=[];us=[]
        for turn,slim in w.get('lobes',[(0,1)]):x,y=local(w,U,V,turn,slim);xs.append(x+rx);ys.append(y+ry);us.append(U)
        x,y,u=map(np.concatenate,(xs,ys,us));pos=place(x,y,u,p,part);sparks=[]
        for t in w.get('tails',[]):
            line,la=t['sim'][f];tx,ty,ts,tl=tail_shape(t,line,la);pos=tuple(np.concatenate(z) for z in zip(pos,(tx,ty,tl)));u=np.concatenate((u,.5+.46*ts))
            if 'spark' in t:sparks.append((line[-1],t['spark']))
        s,dd,ll=splat(None,None,u,p,part,at3=pos);gold=np.zeros_like(s)
        for (bx,by),(br,bc) in sparks:
            for rr in (br,br+1):
                q=disc(bx,by,rr);one=np.ones_like(q[0]);k=splat(None,None,one,p,part,.4,at3=(q[0],q[1],one))[0]
                if rr==br:gold|=k
                s=s|k
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)   # drop stray single pixels
        lay=np.zeros((Ht,Wd,3));line=rgb(W['line'])
        for t,c in W['colors']:lay[dd>=t]=rgb(c)
        for lim,q in ((.88,.1),(.76,.16)):z=ll<lim;lay[z]=lay[z]*(1-q)+rgb('#8a4f92')*q                      # turned away from the light: darker
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:])
        if W['vein'] and not w.get('tails'):
            vein=np.zeros((Ht,Wd),bool);t=np.linspace(.1,.9,400);cols=[(tn,sl,v) for tn,sl in w.get('lobes',[(0,1)]) for v in ((0,) if 'lobes' in w else (-.5,0,.5))]
            for tn,sl,v in cols:
                a,b=local(w,t,np.full_like(t,v)*np.minimum(1,t*2),tn,sl);VX,VY,_=place(a+rx,b+ry,t,p,part);path=[]
                for z in zip(np.floor(VY+oy).astype(int),np.floor(VX+ox).astype(int)):
                    if not path or path[-1]!=z:
                        if len(path)>1 and abs(path[-2][0]-z[0])==1 and abs(path[-2][1]-z[1])==1:path.pop()
                        path.append(z)
                for yv,xv in path:
                    if 0<=yv<Ht and 0<=xv<Wd:vein[yv,xv]=True
            k=vein&s&~edge;lay[k]=lay[k]*.55+rgb(W['vein'])*.45
        for u0,v0,r,c,when in w.get('stars',[]):                         # little stars that twinkle in turn
            a,b=local(w,np.array([u0]),np.array([v0]));X,Y,l=place(a+rx,b+ry,np.array([u0]),p,part);cx,cy=int(X[0]+ox),int(Y[0]+oy);R=max(0,r-(1 if np.cos(2*np.pi*(p-when))<0 else 0))
            for dx in range(-R,R+1):
                for dy in range(-R,R+1):
                    if (dx==0 or dy==0) and 0<=cy+dy<Ht and 0<=cx+dx<Wd and s[cy+dy,cx+dx] and not edge[cy+dy,cx+dx]:lay[cy+dy,cx+dx]=rgb(WHITE) if dx==dy==0 and R else rgb(c)
        lay[edge]=line
        if sparks:lay[gold&s]=rgb(sparks[0][1][1])
        out[s]=np.dstack([lay,np.full((Ht,Wd),255.)])[s]
    return out.astype('uint8')
def steady(fr):
    """Removes pixels that pop on or off for only a frame or two, which the eye reads as jitter."""
    A=np.stack(fr);n=len(A);same=lambda a,b:(a==b).all(-1)
    for _ in range(3):
        for gap in (2,3):
            for i in range(n):
                a,b=A[i-1],A[(i+gap-1)%n]
                for k in range(gap-1):
                    m=same(a,b)&~same(A[(i+k)%n],a);A[(i+k)%n][m]=a[m]
    return list(A)
def flicker(fr):
    """How many pixels change and change straight back within three frames, per second."""
    A=np.stack(fr);n=len(A);t=0
    for g in (2,3):t+=((A==np.roll(A,-g,0)).all(-1)&~(A==np.roll(A,-1,0)).all(-1)).sum()
    return t/S['secondsPerFlap']
def render(name):
    W=WINGS[name];parts=[t for p in ('top','bottom') for t in W[p].get('tails',[])]
    for p in ('top','bottom'):
        for t in W[p].get('tails',[]):t['sim']=ribbon(t,p)
    fr=[frame(W,i) for i in range(S['frames'])]
    for t in parts:t.pop('sim')
    return fr
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);name=sys.argv[2] if len(sys.argv)>2 else 'blossomtails';info={}
    for m,change in MOTIONS.items():
        S.update(change);raw=render(name);fr=steady(raw);strip=np.hstack(fr);Image.fromarray(strip,'RGBA').save(f'{O}/{name}-{m}.png')
        info[m]=dict(S);print(m,'flicker before and after cleanup: %d, %d'%(flicker(raw),flicker(fr)),' lowest vs feet:',max(np.where(strip[...,3].any(1))[0])-oy+25-53)
    json.dump(dict(frameWidth=Wd,frameHeight=Ht,shoulder=[ox,oy],motions=info,shapes=WINGS),open(f'{O}/wings.json','w'),indent=1)
