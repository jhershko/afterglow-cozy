"""Draws a rounded two-part wing and renders its flap as clean pixel frames.
The wing's outline and veins are curves traced from the original drawing, softened into petals. Settings first, so they are easy to tune."""
import sys,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
OUT=sys.argv[1]
S=dict(size=.115,frames=12,back=54,forward=-14,lift=9,hind_lift=7,lag=.11,hind_lag=.05,tilt=.5,secondsPerFlap=.66)
ROOT=np.array([54,195.])
FORE=[(54,195),(66,150),(102,104),(156,68),(208,48),(250,48),(276,72),(281,112),(270,154),(243,194),(204,226),(150,240),(92,226)]
HIND=[(54,195),(100,200),(155,208),(210,222),(238,246),(246,280),(240,316),(248,352),(270,392),(286,430),(284,462),(262,472),(243,448),(216,404),(174,368),(126,342),(88,308),(64,254)]
VF=[[(54,195),(98,140),(150,104),(204,84),(250,80)],[(54,195),(106,164),(166,142),(222,126),(262,122)],[(54,195),(110,188),(172,184),(228,178)]]
VH=[[(54,195),(100,236),(158,262),(222,276)],[(54,195),(92,262),(142,310),(204,350),(250,406),(270,452)]]
# The lower wings are drawn shorter than the original so the tails end above her feet.
SHORT=lambda P:[(54+(x-54)*.96,195+(y-195)*.64) for x,y in P]
HIND=SHORT(HIND);VH=[SHORT(v) for v in VH]
STOPS=[(0,'#a9659a'),(.14,'#c98bbb'),(.3,'#e6b4d8'),(.5,'#f8cfe8'),(.72,'#ffe2f0'),(.9,'#fff0dc')]
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def curve(p,n=500,closed=False):
    p=np.array(p,float);N=len(p);t=np.linspace(0,N if closed else N-1,n,endpoint=False);g=(lambda i:p[i%N]) if closed else (lambda i:p[min(max(i,0),N-1)]);out=[]
    for u in t:
        i=int(u);f=u-i;a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);out.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(out)
def fill(p):
    im=Image.new('L',(380,520));ImageDraw.Draw(im).polygon([tuple(q) for q in curve(p,closed=True)],fill=255);return np.asarray(im)>0
k=S['size'];R=[fill(HIND),fill(FORE)];xmax=(286-54)*k
ease=lambda p:.5-.5*np.cos(2*np.pi*(p-.06*np.sin(2*np.pi*p)))
def place(x,y,p,fo):
    """x,y: distance from the shoulder in game pixels. Returns where it lands on screen, and how much the wing faces us."""
    e=ease(p-S['lag']*np.clip(x/xmax,0,1)**1.5-(0 if fo else S['hind_lag']))
    th=np.radians(S['forward']+(S['back']-S['forward'])*e);ph=np.radians((S['lift'] if fo else S['hind_lift'])*(e-.35))
    X=x*np.cos(ph)+y*np.sin(ph);Y=y*np.cos(ph)-x*np.sin(ph)
    return X*np.cos(th),Y-X*np.sin(th)*S['tilt'],np.cos(th)
Wd,Ht,ox,oy,ss=34,80,2,40,4
LINE=rgb('#7d4675')
def frame(p):
    out=np.zeros((Ht,Wd,4))
    for fo in (0,1):
        yy,xx=np.where(R[fo]);x=(xx-ROOT[0])*k;y=(yy-ROOT[1])*k;X,Y,l=place(x,y,p,fo)
        d=np.hypot(x,y)/((FORE[6][0]-54)*k*1.08 if fo else 31)
        ix=((X+ox)*ss).astype(int);iy=((Y+oy)*ss).astype(int);ok=(ix>=0)&(iy>=0)&(ix<Wd*ss)&(iy<Ht*ss);n=np.zeros((Ht*ss,Wd*ss));D=n.copy();L=n.copy()
        for A,v in ((n,1.),(D,d),(L,l)):np.add.at(A,(iy[ok],ix[ok]),v if np.isscalar(v) else v[ok])
        f=nd.binary_closing(np.pad(n>0,4),np.ones((3,3)))[4:-4,4:-4];g=lambda q:q.reshape(Ht,ss,Wd,ss).sum((1,3))
        N=np.maximum(g(n),1);dd=g(D)/N;ll=g(L)/N;s=(g(f.astype(float))/ss**2>=.45)&(g(n)>0)
        for _ in range(2):e=np.pad(s,1).astype(int);s=s&(e[:-2,1:-1]+e[2:,1:-1]+e[1:-1,:-2]+e[1:-1,2:]>=2)   # drop stray single pixels
        lay=np.zeros((Ht,Wd,3))
        for t,c in STOPS:lay[dd>=t]=rgb(c)
        for lim,q in ((.9,.12),(.78,.3)):                                 # turned away from the light: two darker steps
            z=ll<lim;lay[z]=lay[z]*(1-q)+rgb('#8a4f92')*q if lim==.9 else lay[z]*(1-q*.6)+rgb('#8a4f92')*q*.6
        vein=np.zeros((Ht,Wd),bool)
        for pts in (VF if fo else VH):
            q=curve(pts)-ROOT;VX,VY,_=place(q[:,0]*k,q[:,1]*k,p,fo);path=[]
            for z in zip(np.floor(VY+oy).astype(int),np.floor(VX+ox).astype(int)):
                if not path or path[-1]!=z:
                    if len(path)>1 and abs(path[-2][0]-z[0])==1 and abs(path[-2][1]-z[1])==1:path.pop()
                    path.append(z)
            for yv,xv in path[3:]:
                if 0<=yv<Ht and 0<=xv<Wd:vein[yv,xv]=True
        e=np.pad(s,1);edge=s&~(e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:])
        w=vein&s&~edge;lay[w]=lay[w]*.5+rgb('#b877aa')*.5
        lay[edge]=LINE;out[s]=np.dstack([lay,np.full((Ht,Wd),255.)])[s]
    return out.astype('uint8')
fr=[frame(i/S['frames']) for i in range(S['frames'])]
Image.fromarray(np.hstack(fr),'RGBA').save(OUT)
json.dump(dict(frames=S['frames'],frameWidth=Wd,frameHeight=Ht,shoulder=[ox,oy],secondsPerFlap=S['secondsPerFlap'],settings=S),open(OUT.replace('.png','.json'),'w'),indent=1)
if len(sys.argv)>2:
    b=Image.open('art/faerie-1/body-front.png');o=Image.new('RGBA',(76*4,84*3),'#8abb48')
    for i,f in enumerate(fr):
        w=Image.fromarray(f,'RGBA');X=(i%4)*76+38;Y=(i//4)*84+78
        o.alpha_composite(w,(X+2-ox,Y-54+25-oy));o.alpha_composite(w.transpose(Image.FLIP_LEFT_RIGHT),(X-2-Wd+ox,Y-54+25-oy));o.alpha_composite(b,(X-16,Y-54))
    o.resize((76*4*5,84*3*5),0).save(sys.argv[2])
