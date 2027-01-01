"""Draws faerie wings and renders their flap as clean pixel frames.
usage: wing_flap.py outputfolder

How it works: each wing is ONE flat picture in its resting pose. To animate, every point of that picture moves by one smooth
rule: swing around the shoulder, with points farther out moving a little later. Nothing is glued on or simulated separately,
so the outline can bend but parts can never slide against each other."""
import sys,json,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
# Motion. back/forward/lift are degrees. wait and tip_lag are fractions of one flap. tilt = how far a wing rises on screen as it swings back.
MOTION=dict(frames=32,secondsPerFlap=1.1,
 top=   dict(back=40,forward=-10,lift=6,tilt=.40,wait=0,   tip_lag=.08),
 bottom=dict(back=34,forward=-9, lift=6,tilt=.30,wait=.07,tip_lag=.12))
# COPY of the approved tool for walking. Only what follows was added: while walking, wings rest farther back and swing less.
STILL={k:dict(MOTION[k]) for k in ('top','bottom')}
WALKING=dict(top=dict(back=40,forward=7),bottom=dict(back=34,forward=6))    # same farthest point as standing, so the approved back view seal still fits
def trail(amount):
    """0 = the approved standing flap, 1 = the full walking flap. In between is used while starting and stopping."""
    for part,goal in WALKING.items():
        for k,v in goal.items():MOTION[part][k]=STILL[part][k]+(v-STILL[part][k])*amount
BLOOM=[(0,'#d98a4a'),(.17,'#ffcf6e'),(.32,'#fff0c4'),(.47,'#ffdfe0'),(.64,'#ffbfd3'),(.8,'#ff9cbf'),(.93,'#f4739f')]
TWILIGHT=[(0,'#ffcf6e'),(.13,'#e59ab0'),(.27,'#b583c4'),(.45,'#9a6cbd'),(.63,'#7d52a6'),(.79,'#66408f'),(.92,'#f0b545')]
LEAF=[(0,'#ffe08a'),(.15,'#dcea9a'),(.33,'#b0d878'),(.52,'#7fbf6e'),(.7,'#54a072'),(.86,'#3b8074')]
DUSK=[(0,'#ffd98a'),(.15,'#f7c3c4'),(.32,'#d9b3e6'),(.5,'#b5a4ea'),(.68,'#8f92e0'),(.84,'#6f7fcf'),(.94,'#ffd45e')]
SHADE='#6a3f86'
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
def closed(P,n=900):
    P=np.array(P,float);N=len(P);o=[]
    for t in np.linspace(0,N,n,endpoint=False):
        i=int(t);f=t-i;a,b,c,d=(P[(i+k)%N] for k in (-1,0,1,2));o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def fill(P):
    """Fills a hand-drawn outline."""
    im=Image.new('L',(70*HR,90*HR));ImageDraw.Draw(im).polygon([((a+10)*HR,(b+45)*HR) for a,b in closed(P)],fill=255);y,x=np.where(np.asarray(im)>0);return [((x+.5)/HR-10,(y+.5)/HR-45)]
line=lambda P:tuple(smooth(P,400).T)
heart=dict(shape=[lobe(U,V,-31,31,8.2,t) for t in (-11,11)],veins=[lobe(np.linspace(.1,.9,400),np.zeros(400),-31,31,8.2,t) for t in (-11,11)])
# Outlines at rest, in game pixels from the wing's root. x goes out from the body, y goes down.
hanging=dict(shape=fill([(0,0),(6,-2.6),(13.5,-3.2),(20.5,-1.2),(24.8,3),(24.6,7.8),(21.2,10.8),(18.6,13.4),(18.9,16.2),(20.9,18.4),(21.4,20.2),(19.2,20.7),(15.5,18.8),(12,15.2),(8.2,10.2),(4,4.8)]),
 veins=[line([(3,.4),(10,.6),(16.5,1.6),(21.5,4.6)]),line([(3,1.6),(9,6),(14,11.6),(16,15.4),(18.8,18.8)])])
# Each design: colors from shoulder to edge, outline, vein, and its top and bottom wing.
DESIGNS={
 'blossomtails':dict(colors=BLOOM,line='#963a68',vein='#f08fb0',shade='#8a4f92',top=heart,bottom=hanging),
 'twilight':dict(colors=TWILIGHT,line='#3f1f50',vein='#d9a0dc',top=heart,bottom=hanging),
 'leaf':dict(colors=LEAF,line='#224b5d',vein='#e9f2a8',
   top=dict(shape=fill([(0,0),(3,-6),(8,-12.5),(14.5,-17),(21,-19),(26,-21),(30.5,-24.5),(31.4,-20),(30.6,-14),(27.4,-8),(21.5,-3),(14,-.4),(6,.8)]),veins=[line([(2,-1.2),(10,-7),(18,-12),(25,-16.5),(29.6,-21.5)]),line([(12,-8.4),(14,-13.4)]),line([(18,-12),(21,-16.5)]),line([(13,-9),(19,-6.4)]),line([(19,-12.7),(25.4,-10.6)])]),
   bottom=dict(shape=fill([(0,0),(6,-2.4),(13,-2.4),(19,.4),(22.6,5),(23.4,10),(22.6,14.4),(23,18),(24.4,20.8),(20.4,19.8),(15.4,17.4),(10.4,13.4),(6,8.4),(2.6,4)]),veins=[line([(2,1.2),(9,5),(15,9.6),(19.6,14.4),(22.6,18.8)]),line([(9,5),(14,1.8)]),line([(14.6,9.2),(20,6.6)]),line([(11,6.6),(11.6,11.4)])])),
 'dusk':dict(colors=DUSK,line='#3d3a78',vein='#cfd2ff',
   top=dict(shape=fill([(0,0),(4,-6.5),(10,-13),(17,-18.6),(24.5,-22.6),(31,-24),(34,-22.2),(33.4,-18),(30,-13.4),(29.6,-10),(27.4,-6),(22,-3),(14.5,-1.2),(6.5,.4)]),veins=[line([(3,-2),(12,-10),(21,-16.6),(30,-20.8)]),line([(3,-1),(13,-6),(22,-9.4),(27.6,-10.6)])]),
   bottom=dict(shape=fill([(0,0),(6,-2.2),(12.6,-2),(17.8,.6),(20.4,4.6),(19.6,8.8),(17.4,12),(17.4,15),(19.6,18),(22.4,20),(21.6,21.2),(17.6,20.6),(13.4,17.4),(9.8,12.6),(6.2,7.6),(2.8,3.6)]),veins=[line([(2.6,1.4),(8.4,5.8),(12.6,11),(15,15.6),(19,19)]),line([(3,.4),(10,.8),(16.6,3.4)])])),
}
ease=lambda p:.5-.5*np.cos(2*np.pi*(p-.06*np.sin(2*np.pi*p)))
def place(x,y,p,part,view='front'):
    """The one rule that moves every point of a wing. x,y are resting positions from the wing's own root.
    The swing is the same in every view; only where we look from changes."""
    M=MOTION[part];u=np.hypot(x,y)/REACH[part];e=ease(p-M['wait']-M['tip_lag']*u**1.5)
    th=np.radians(M['forward']+(M['back']-M['forward'])*e);ph=np.radians(M['lift']*(e-.35))
    X=x*np.cos(ph)+y*np.sin(ph);Y=y*np.cos(ph)-x*np.sin(ph);rx,ry=ROOT[part]
    if view=='front':return X*np.cos(th)+rx,Y-X*np.sin(th)*M['tilt']+ry,np.cos(th)
    if view=='back':return X*np.cos(th)+rx,Y+X*np.sin(th)*M['tilt']*.6+ry,np.cos(th)
    s2=th*.75+np.radians(SIDE_OPEN);near=view=='near'                       # from the side, wings point backward and look widest when swung back
    return X*np.sin(s2)+rx+(0 if near else -2),Y+X*np.cos(s2)*(.12 if near else -.16)+ry-(0 if near else 1),np.sin(s2)*.35+.65
SIDE_OPEN=46
cells=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3))
def frame(name,p,view='front',cache={}):
    W=DESIGNS[name];COL=W['colors'];LINE,VEIN,SH=W['line'],W['vein'],W.get('shade',SHADE)
    out=np.zeros((Ht,Wd,4))
    for part in ('bottom','top'):
        key=(name,part)
        if key not in cache:
            x,y=paint(W[part]['shape'],3);far=np.percentile(np.hypot(x,y),99.7);u=np.hypot(x,y)/(REACH[part] if name=='blossomtails' else far);cache[key]=(x,y,np.searchsorted([t for t,_ in COL],u,side='right')-1)
        x,y,band=cache[key];X,Y,l=place(x,y,p,part,view);ix=((X+ox)*ss).astype(int);iy=((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss);at=(iy[ok],ix[ok])
        n=np.zeros((Ht*ss,Wd*ss));L=n.copy();np.add.at(n,at,1);np.add.at(L,at,l[ok]);votes=[]
        for b in range(len(COL)):q=np.zeros_like(n);k=band[ok]==b;np.add.at(q,(at[0][k],at[1][k]),1);votes.append(cells(q))
        s=cells((n>0).astype(float))/ss**2>=.5;ll=cells(L)/np.maximum(cells(n),1)
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)
        lay=np.array([rgb(c) for _,c in COL])[np.argmax(votes,0)]
        for lim,q in ((.88,.1),(.76,.16)):z=ll<lim;lay[z]=lay[z]*(1-q)+rgb(SH)*q
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:]);vein=np.zeros_like(s)
        for a,b in W[part]['veins']:
            VX,VY,_=place(np.asarray(a),np.asarray(b),p,part,view);path=[]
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
FW,FH,CX,CY=108,96,54,55                                                     # finished frame size, and where the shoulders sit in it
def paste(o,w,flip,dx=0,dim=0):
    """Puts one wing into the finished frame. flip mirrors it to the other side of the body."""
    w=w.astype(float)
    if dim:k=w[...,3]>0;w[k,:3]=w[k,:3]*(1-dim)+rgb('#5a3a78')*dim
    if flip:w=w[:,::-1]
    x0=(CX-Wd+ox-0 if flip else CX-ox)+dx;y0=CY-oy
    for y in range(Ht):
        if not 0<=y+y0<FH:continue
        for x in range(Wd):
            if w[y,x,3] and 0<=x+x0<FW:o[y+y0,x+x0]=w[y,x]
def views(name,n):
    """All frames for the front, back and right-facing side. The game mirrors the side for facing left."""
    out={}
    for view in ('front','back','side'):
        fr=[]
        parts=[steady([frame(name,i/n,v) for i in range(n)]) for v in (('far','near') if view=='side' else (view,))]
        for i in range(n):
            o=np.zeros((FH,FW,4))
            if view=='side':paste(o,parts[0][i],True,SIDE_ROOT,.22);paste(o,parts[1][i],True,SIDE_ROOT)
            else:paste(o,parts[0][i],False);paste(o,parts[0][i],True)
            fr.append(o.astype('uint8'))
        out[view]=np.hstack(fr)
    return out
SIDE_ROOT=-2
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);n=MOTION['frames']
    for name in (sys.argv[2:] or DESIGNS):
        for view,strip in views(name,n).items():Image.fromarray(strip,'RGBA').save(f'{O}/{name}-{view}.png');print(name,view,'lowest point vs feet:',max(np.where(strip[...,3].any(1))[0])-CY+25-53)
    json.dump(dict(frames=n,frameWidth=FW,frameHeight=FH,shoulders=[CX,CY],secondsPerFlap=MOTION['secondsPerFlap'],motion=MOTION),open(f'{O}/wings.json','w'),indent=1)
