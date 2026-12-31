"""Draws faerie wings and renders their flap as clean pixel frames.
Top and bottom wings come from the same petal recipe, so they always look like a pair.
usage: wing_flap.py outputfolder"""
import sys,json,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
# Motion. Times are fractions of one flap. follow = how long the bottom wing waits after the top one.
S=dict(frames=16,secondsPerFlap=.8,back=56,forward=-16,lift=10,tip_lag=.15,follow=.085,tilt=.5)
# Shape. angle: 0 is straight out, minus is up. widest: 0 near the body, 1 near the tip. tip: small is blunt and round, large is slim. bend: how far the tip curls.
WINGS={
 'petal':   dict(top=dict(angle=-31,length=31,width=8.2,widest=.60,tip=.55,bend=-1.5),bottom=dict(angle=33,length=27,width=7.0,widest=.60,tip=.55,bend=1.5)),
 'ribbon':  dict(top=dict(angle=-28,length=34,width=7.6,widest=.48,tip=.78,bend=-5),  bottom=dict(angle=27,length=31,width=6.8,widest=.48,tip=.78,bend=5)),
 'round':   dict(top=dict(angle=-32,length=28,width=11,widest=.62,tip=.5,bend=0),     bottom=dict(angle=35,length=23,width=9.2,widest=.62,tip=.5,bend=0)),
 'dragonfly':dict(top=dict(angle=-27,length=35,width=4.9,widest=.66,tip=.42,bend=-1), bottom=dict(angle=14,length=32,width=4.6,widest=.66,tip=.42,bend=1)),
}
STOPS=[(0,'#a9659a'),(.2,'#c98bbb'),(.38,'#e6b4d8'),(.55,'#f8cfe8'),(.74,'#ffe2f0'),(.9,'#fff0dc')]
LINE='#7d4675'
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
Wd,Ht,ox,oy,ss,Z=40,80,2,40,4,10
ROOT={'top':(0,0),'bottom':(0,3)}
def local(w,u,v):
    """u: 0 at the body to 1 at the tip. v: -1 to 1 across. Returns game pixels from the shoulder."""
    b=w['tip'];a=b*w['widest']/(1-w['widest']);f=np.clip(u,0,1)**a*np.clip(1-u,0,1)**b/(w['widest']**a*(1-w['widest'])**b)
    X=u*w['length'];Y=v*w['width']*f+w['bend']*u**2;t=np.radians(w['angle']);return X*np.cos(t)-Y*np.sin(t),X*np.sin(t)+Y*np.cos(t)
ease=lambda p:.5-.5*np.cos(2*np.pi*(p-.06*np.sin(2*np.pi*p)))
def place(x,y,u,p,part):
    e=ease(p-S['tip_lag']*u**1.5-(S['follow'] if part=='bottom' else 0));sgn=1
    th=np.radians(S['forward']+(S['back']-S['forward'])*e);ph=np.radians(S['lift']*(e-.35))
    X=x*np.cos(ph)+y*np.sin(ph);Y=y*np.cos(ph)-x*np.sin(ph)
    return X*np.cos(th),Y-X*np.sin(th)*S['tilt'],np.cos(th)
def frame(W,p):
    out=np.zeros((Ht,Wd,4))
    for part in ('bottom','top'):
        w=W[part];rx,ry=ROOT[part];U,V=np.meshgrid(np.linspace(0,1,560),np.linspace(-1,1,320));U=U.ravel();V=V.ravel();x,y=local(w,U,V);X,Y,l=place(x+rx,y+ry,U,p,part)
        ix=np.floor((X+ox)*ss).astype(int);iy=np.floor((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss)
        n=np.zeros((Ht*ss,Wd*ss));D=n.copy();L=n.copy();at=(iy[ok],ix[ok]);np.add.at(n,at,1);np.add.at(D,at,U[ok]);np.add.at(L,at,l[ok])
        f=nd.binary_closing(np.pad(n>0,4),np.ones((3,3)))[4:-4,4:-4];g=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3))
        N=np.maximum(g(n),1);dd=g(D)/N;ll=g(L)/N;s=(g(f.astype(float))/ss**2>=.45)&(g(n)>0)
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)   # drop stray single pixels
        lay=np.zeros((Ht,Wd,3))
        for t,c in STOPS:lay[dd>=t]=rgb(c)
        for lim,q in ((.9,.12),(.76,.18)):z=ll<lim;lay[z]=lay[z]*(1-q)+rgb('#8a4f92')*q                      # turned away from the light: darker
        vein=np.zeros((Ht,Wd),bool);t=np.linspace(.1,.93,400)
        for v in ((-.5,0,.5) if w['width']>6 else (0,)):
            a,b=local(w,t,np.full_like(t,v)*np.minimum(1,t*2));VX,VY,_=place(a+rx,b+ry,t,p,part);path=[]
            for z in zip(np.floor(VY+oy).astype(int),np.floor(VX+ox).astype(int)):
                if not path or path[-1]!=z:
                    if len(path)>1 and abs(path[-2][0]-z[0])==1 and abs(path[-2][1]-z[1])==1:path.pop()
                    path.append(z)
            for yv,xv in path:
                if 0<=yv<Ht and 0<=xv<Wd:vein[yv,xv]=True
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:]);k=vein&s&~edge
        lay[k]=lay[k]*.55+rgb('#b877aa')*.45;lay[edge]=rgb(LINE);out[s]=np.dstack([lay,np.full((Ht,Wd),255.)])[s]
    return out.astype('uint8')
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True)
    for name,W in WINGS.items():
        fr=np.hstack([frame(W,i/S['frames']) for i in range(S['frames'])]);Image.fromarray(fr,'RGBA').save(f'{O}/{name}.png')
        low=max(np.where(fr[...,3].any(1))[0])-oy+25-53;print(name,'lowest point vs feet:',low)
    json.dump(dict(frames=S['frames'],frameWidth=Wd,frameHeight=Ht,shoulder=[ox,oy],secondsPerFlap=S['secondsPerFlap'],motion=S,shapes=WINGS),open(f'{O}/wings.json','w'),indent=1)
