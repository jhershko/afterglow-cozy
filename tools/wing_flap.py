"""Draws faerie wings and renders their flap as clean pixel frames.
usage: wing_flap.py outputfolder

How it works: each wing is ONE flat picture in its resting pose. To animate, every point of that picture moves by one smooth
rule: swing around the shoulder, with points farther out moving a little later. Nothing is glued on or simulated separately,
so the outline can bend but parts can never slide against each other."""
import sys,json,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
# Motion. back/forward/lift are degrees. wait and tip_lag are fractions of one flap. tilt = how far a wing rises on screen as it swings back.
MOTION=dict(frames=32,secondsPerFlap=1.1,
 top=   dict(back=40,forward=-10,lift=6,tilt=.40,wait=0,   tip_lag=.08),
 bottom=dict(back=34,forward=-9, lift=6,tilt=.30,wait=.07,tip_lag=.12))
BLOOM=[(0,'#d98a4a'),(.17,'#ffcf6e'),(.32,'#fff0c4'),(.47,'#ffdfe0'),(.64,'#ffbfd3'),(.8,'#ff9cbf'),(.93,'#f4739f')]
LINE,VEIN,SHADE='#963a68','#f08fb0','#8a4f92'
ROOT={'top':(0,0),'bottom':(0,3)}
REACH={'top':31,'bottom':28}                                                   # distance from the shoulder where the color reaches its deepest pink
Wd,Ht,ox,oy,ss,HR=52,80,2,40,4,10
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def lobe(u,v,angle,length,width,turn,slim=.66,tip=.42,widest=.68,bend=-1.5):
    b=tip;a=b*widest/(1-widest);f=np.clip(u,0,1)**a*np.clip(1-u,0,1)**b/(widest**a*(1-widest)**b)
    X=u*length;Y=v*width*slim*f+bend*u**2;t=np.radians(angle+turn);return X*np.cos(t)-Y*np.sin(t),X*np.sin(t)+Y*np.cos(t)
def smooth(P,n=300):
    P=np.array(P,float);N=len(P);o=[]
    for t in np.linspace(0,N-1,n):
        i=min(int(t),N-2);f=t-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def paint(points,soften):
    """Rasterizes a resting wing at ten times game size and rounds off any kinks where its curves meet."""
    m=np.zeros((90*HR,70*HR));X,Y=map(np.concatenate,zip(*points));m[((Y+45)*HR).astype(int),((X+10)*HR).astype(int)]=1
    m=nd.binary_closing(m,np.ones((5,5)));m=nd.gaussian_filter(m.astype(float),soften)>.5;y,x=np.where(m);return (x+.5)/HR-10,(y+.5)/HR-45
U,V=[a.ravel() for a in np.meshgrid(np.linspace(0,1,700),np.linspace(-1,1,420))]
def rest(part):
    if part=='top':return paint([lobe(U,V,-31,31,8.2,t) for t in (-11,11)],3)
    from PIL import ImageDraw
    c=closed(BOTTOM);im=Image.new('L',(70*HR,90*HR));ImageDraw.Draw(im).polygon([((a+10)*HR,(b+45)*HR) for a,b in c],fill=255);y,x=np.where(np.asarray(im)>0)
    return paint([((x+.5)/HR-10,(y+.5)/HR-45)],3)
# The bottom wing's outline at rest, in game pixels from its root: a rounded petal that narrows into a hanging tail.
BOTTOM=[(0,0),(6,-2.6),(13.5,-3.2),(20.5,-1.2),(24.8,3),(24.6,7.8),(21.2,10.8),(18.6,13.4),(18.9,16.2),(20.9,18.4),(21.4,20.2),(19.2,20.7),(15.5,18.8),(12,15.2),(8.2,10.2),(4,4.8)]
def closed(P,n=900):
    P=np.array(P,float);N=len(P);o=[]
    for t in np.linspace(0,N,n,endpoint=False):
        i=int(t);f=t-i;a,b,c,d=(P[(i+k)%N] for k in (-1,0,1,2));o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
VEINS={'top':[lobe(np.linspace(.1,.9,400),np.zeros(400),-31,31,8.2,t) for t in (-11,11)],
 'bottom':[tuple(smooth(P,400).T) for P in ([(3,.4),(10,.6),(16.5,1.6),(21.5,4.6)],[(3,1.6),(9,6),(14,11.6),(16,15.4),(18.8,18.8)])]}
ease=lambda p:.5-.5*np.cos(2*np.pi*(p-.06*np.sin(2*np.pi*p)))
def place(x,y,p,part):
    """The one rule that moves every point of a wing. x,y are resting positions from the wing's own root."""
    M=MOTION[part];u=np.hypot(x,y)/REACH[part];e=ease(p-M['wait']-M['tip_lag']*u**1.5)
    th=np.radians(M['forward']+(M['back']-M['forward'])*e);ph=np.radians(M['lift']*(e-.35))
    X=x*np.cos(ph)+y*np.sin(ph);Y=y*np.cos(ph)-x*np.sin(ph);rx,ry=ROOT[part]
    return X*np.cos(th)+rx,Y-X*np.sin(th)*M['tilt']+ry,np.cos(th)
cells=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3))
def frame(p,cache={}):
    out=np.zeros((Ht,Wd,4))
    for part in ('bottom','top'):
        if part not in cache:
            x,y=rest(part);u=np.hypot(x,y)/REACH[part];cache[part]=(x,y,np.searchsorted([t for t,_ in BLOOM],u,side='right')-1)
        x,y,band=cache[part];X,Y,l=place(x,y,p,part);ix=((X+ox)*ss).astype(int);iy=((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss);at=(iy[ok],ix[ok])
        n=np.zeros((Ht*ss,Wd*ss));L=n.copy();np.add.at(n,at,1);np.add.at(L,at,l[ok]);votes=[]
        for b in range(len(BLOOM)):q=np.zeros_like(n);k=band[ok]==b;np.add.at(q,(at[0][k],at[1][k]),1);votes.append(cells(q))
        s=cells((n>0).astype(float))/ss**2>=.5;ll=cells(L)/np.maximum(cells(n),1)
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)
        lay=np.array([rgb(c) for _,c in BLOOM])[np.argmax(votes,0)]
        for lim,q in ((.88,.1),(.76,.16)):z=ll<lim;lay[z]=lay[z]*(1-q)+rgb(SHADE)*q
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:]);vein=np.zeros_like(s)
        for a,b in VEINS[part]:
            VX,VY,_=place(np.asarray(a),np.asarray(b),p,part);path=[]
            for z in zip(np.floor(VY+oy).astype(int),np.floor(VX+ox).astype(int)):
                if not path or path[-1]!=z:
                    if len(path)>1 and abs(path[-2][0]-z[0])==1 and abs(path[-2][1]-z[1])==1:path.pop()
                    path.append(z)
            for yv,xv in path:vein[yv,xv]=True
        k=vein&s&~edge;lay[k]=lay[k]*.6+rgb(VEIN)*.4;lay[edge]=rgb(LINE);out[s]=np.dstack([lay,np.full((Ht,Wd),255.)])[s]
    return out.astype('uint8')
def steady(fr):
    """Removes pixels that pop on or off for only a frame or two, which the eye reads as jitter."""
    A=np.stack(fr);n=len(A);same=lambda a,b:(a==b).all(-1)
    for _ in range(3):
        for gap in (2,3):
            for i in range(n):
                a,b=A[i-1],A[(i+gap-1)%n]
                for k in range(gap-1):m=same(a,b)&~same(A[(i+k)%n],a);A[(i+k)%n][m]=a[m]
    return list(A)
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);n=MOTION['frames'];fr=steady([frame(i/n) for i in range(n)]);strip=np.hstack(fr);Image.fromarray(strip,'RGBA').save(f'{O}/blossomtails.png')
    print('lowest point vs feet:',max(np.where(strip[...,3].any(1))[0])-oy+25-53)
    json.dump(dict(frames=n,frameWidth=Wd,frameHeight=Ht,shoulder=[ox,oy],secondsPerFlap=MOTION['secondsPerFlap'],motion=MOTION),open(f'{O}/wings.json','w'),indent=1)
