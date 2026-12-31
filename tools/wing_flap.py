"""Draws faerie wings and renders their flap as clean pixel frames.
Top and bottom wings come from the same petal recipe, so they always look like a pair.
usage: wing_flap.py outputfolder"""
import sys,json,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
# Motion. Times are fractions of one flap. follow = how long the bottom wing waits after the top one.
S=dict(frames=16,secondsPerFlap=.8,back=56,forward=-16,lift=10,tip_lag=.13,follow=.085,tilt=.5,tail_wave=1.3)
TOP=dict(angle=-31,length=31,width=8.2,widest=.60,tip=.55,bend=-1.5);BOT=dict(angle=33,length=27,width=7.0,widest=.60,tip=.55,bend=1.5)
PINK=[(0,'#a9659a'),(.2,'#c98bbb'),(.38,'#e6b4d8'),(.55,'#f8cfe8'),(.74,'#ffe2f0'),(.9,'#fff0dc')]
BLOOM=[(0,'#d98a4a'),(.17,'#ffcf6e'),(.32,'#fff0c4'),(.47,'#ffdfe0'),(.64,'#ffbfd3'),(.8,'#ff9cbf'),(.93,'#f4739f')]
STAR=[(0,'#5a458f'),(.2,'#735bb0'),(.38,'#8f76cc'),(.54,'#ae90de'),(.7,'#cda9e8'),(.86,'#eec4ec')]
GOLD,MINT,WHITE='#ffe06a','#a8ffd0','#fffbe6'
# lobes: a petal can be split into two halves for a heart-shaped tip. tail: points in game pixels from the shoulder, then its width at each end.
# stars: how far out, how far across, size, color, when it twinkles.
WINGS={
 'curls':dict(colors=PINK,line='#7d4675',vein='#b877aa',
   top=dict(TOP,length=29,tail=[(18,-11.5),(25,-17),(30,-19.5),(34.2,-17.6),(34.6,-13.2),(31.2,-11.4),(29,-13.6)],thick=(6,2.7)),
   bottom=dict(BOT,angle=30,length=25,tail=[(14,9),(21,14),(27,17),(33,16),(35.4,11.4),(32.2,7.6),(28.2,9),(29,12)],thick=(6,2.7))),
 'blossom':dict(colors=BLOOM,line='#963a68',vein='#f08fb0',
   top=dict(TOP,length=31,lobes=[(-11,.66),(11,.66)],tip=.42,widest=.68),bottom=dict(BOT,length=26,lobes=[(-12,.66),(12,.66)],tip=.42,widest=.68)),
 'starlight':dict(colors=STAR,line='#5c4796',vein=None,
   top=dict(TOP,length=32,stars=[(.80,-.05,2,GOLD,0),(.60,-.5,1,WHITE,.35),(.62,.45,1,MINT,.6),(.9,.5,0,GOLD,.2),(.86,-.6,0,WHITE,.8),(.45,.05,0,GOLD,.5)]),
   bottom=dict(BOT,length=28,stars=[(.78,.05,2,GOLD,.5),(.58,-.45,1,MINT,.1),(.6,.5,0,WHITE,.75),(.9,-.45,0,GOLD,.4)])),
 'tails':dict(colors=PINK,line='#7d4675',vein='#b877aa',
   top=dict(TOP,length=29,tail=[(15,-9.5),(22,-14.5),(27,-18.5),(31,-22.5)],thick=(11,2.8)),
   bottom=dict(BOT,angle=31,length=24,tail=[(11,7.5),(18,12.5),(23,17),(28,20),(33.5,19.6),(38,17)],thick=(11,2.8),bead=(38.6,16.6,1.7,GOLD))),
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
def wave(s,p):return S['tail_wave']*s**1.3*np.sin(2*np.pi*(p-.55*s))
def splat(x,y,u,p,part,cut=.45,at3=None):
    X,Y,l=at3 if at3 else place(x,y,u,p,part);ix=np.floor((X+ox)*ss).astype(int);iy=np.floor((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss)
    n=np.zeros((Ht*ss,Wd*ss));D=n.copy();L=n.copy();at=(iy[ok],ix[ok]);np.add.at(n,at,1);np.add.at(D,at,u[ok]);np.add.at(L,at,l[ok])
    f=nd.binary_closing(np.pad(n>0,4),np.ones((3,3)))[4:-4,4:-4];g=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3));N=np.maximum(g(n),1)
    return (g(f.astype(float))/ss**2>=cut)&(g(n)>0),g(D)/N,g(L)/N
def trail(x,y,sv,A,p,part):
    u=.62+.75*sv;AX,AY,l=place(np.full_like(x,A[0]),np.full_like(x,A[1]),u,p,part);return AX+(x-A[0])*(.5+.5*l),AY+(y-A[1]),l
def disc(cx,cy,r):
    a,b=np.meshgrid(np.linspace(-1,1,40),np.linspace(-1,1,40));k=a*a+b*b<=1;return cx+a[k]*r,cy+b[k]*r
def frame(W,p):
    out=np.zeros((Ht,Wd,4))
    for part in ('bottom','top'):
        w=W[part];rx,ry=ROOT[part];U,V=np.meshgrid(np.linspace(0,1,560),np.linspace(-1,1,320));U=U.ravel();V=V.ravel();xs=[];ys=[];us=[]
        for turn,slim in w.get('lobes',[(0,1)]):x,y=local(w,U,V,turn,slim);xs.append(x+rx);ys.append(y+ry);us.append(U)
        bead=None;TL=[]
        if 'tail' in w:
            c=smooth(w['tail']);s=np.linspace(0,1,len(c));d=np.gradient(c,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;nrm=np.c_[-d[:,1],d[:,0]];wv=wave(s,p)
            h=(w['thick'][0]+(w['thick'][1]-w['thick'][0])*s**.7)/2
            for q in np.linspace(-1,1,40):z=c+nrm*(h*q)[:,None];TL.append((z[:,0]+rx,z[:,1]+ry+wv,s))
        x,y,u=map(np.concatenate,(xs,ys,us));pos=place(x,y,u,p,part)
        if TL:
            tx,ty,ts=map(np.concatenate,zip(*TL));A=(w['tail'][0][0]+rx,w['tail'][0][1]+ry);q=trail(tx,ty,ts,A,p,part);pos=tuple(np.concatenate(z) for z in zip(pos,q));u=np.concatenate((u,.62+.4*ts))
        s,dd,ll=splat(None,None,u,p,part,at3=pos)
        if 'bead' in w:
            bx,by,br,bc=w['bead'];M=[]
            for rr in (br,br+1):
                q=disc(bx+rx,by+ry+wave(1,p),rr);one=np.ones_like(q[0]);X,Y,l=trail(np.full_like(q[0],bx+rx),np.full_like(q[0],by+ry+wave(1,p)),one,A,p,part);M.append(splat(None,None,one,p,part,.4,at3=(X+q[0]-bx-rx,Y+q[1]-by-ry-wave(1,p),l))[0])
            bead,o2=M;s=s|o2
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)   # drop stray single pixels
        lay=np.zeros((Ht,Wd,3));line=rgb(W['line'])
        for t,c in W['colors']:lay[dd>=t]=rgb(c)
        for lim,q in ((.9,.12),(.76,.18)):z=ll<lim;lay[z]=lay[z]*(1-q)+rgb('#8a4f92')*q                      # turned away from the light: darker
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:])
        if W['vein']:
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
        if bead is not None:lay[bead&s]=rgb(w['bead'][3])
        out[s]=np.dstack([lay,np.full((Ht,Wd),255.)])[s]
    return out.astype('uint8')
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True)
    for name,W in WINGS.items():
        fr=np.hstack([frame(W,i/S['frames']) for i in range(S['frames'])]);Image.fromarray(fr,'RGBA').save(f'{O}/{name}.png')
        print(name,'lowest point vs feet:',max(np.where(fr[...,3].any(1))[0])-oy+25-53,' widest:',max(np.where(fr[...,3].reshape(Ht,S['frames'],Wd).any((0,1)))[0]))
    json.dump(dict(frames=S['frames'],frameWidth=Wd,frameHeight=Ht,shoulder=[ox,oy],secondsPerFlap=S['secondsPerFlap'],motion=S,shapes=WINGS),open(f'{O}/wings.json','w'),indent=1)
