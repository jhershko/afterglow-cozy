"""Makes the valley gate, and the barrier it is built into, from Gemini's page of four ideas.
Gemini drew them from the front, but the road reaches the gate from the right. So each column of pixels slides up as it goes right (1 pixel
every 2 columns). Trees and doors stay upright while the wall turns to face the road. The picture is cut into three parts, left, door and
right, so that trees can stand in front of one end and behind the other.
usage: python3 tools/gemini_valley_gate.py roots|cliff [folder]"""
import os,sys,json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,shrink
which=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else R+'/art/valley'
TALL,WIDE=1.25,1.42                                   # how much smaller than Gemini's picture, down and across (turned walls look narrower)
# box: where it is on the page. feet: where the wall meets the ground, read off a picture of that box enlarged 3 times. Everything below goes.
I=dict(cliff=dict(box=(608,40,1124,406),feet=[(0,900),(80,945),(210,983),(380,985),(430,962),(510,928),(600,898),(935,898),(950,922),(1010,940),(1130,950),(1180,985),(1380,985),(1440,930),(1548,895)],base=898,door=(600,936)),
       roots=dict(box=(28,24,548,406),feet=[(0,960),(110,1012),(210,1040),(300,1062),(480,1045),(520,1000),(620,968),(650,945),(935,945),(960,975),(1000,1030),(1140,1050),(1290,1050),(1380,1012),(1560,955)],base=945,door=(615,945)))[which]
x0,y0,x1,y1=I['box'];a=np.asarray(Image.open(R+'/art/source/gemini/3-valley-gate-ideas.png').convert('RGB')).astype(float)[y0:y1,x0:x1].copy()
m=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(m).polygon([(x/3,y/3) for x,y in I['feet']]+[(x1-x0,y1),(0,y1)],fill=255);a[np.asarray(m)>0]=(0,0,255)
if which=='roots':                                    # the trees are cut off flat at the top, so give them rounded, leafy tops
    w=x1-x0;top=np.full(w,40.)
    for cx,cy,r in((40,34,30),(85,26,26),(135,22,24),(185,24,26),(228,34,26),(290,32,24),(330,24,26),(385,20,24),(435,24,26),(485,32,28)):
        X=np.arange(w);d=np.sqrt(np.maximum(0,r*r-(X-cx)**2));top=np.where(abs(X-cx)<r,np.minimum(top,cy-d*.8),top)
    g=np.random.default_rng(4);top=top+np.repeat(g.integers(-2,3,w//4+1),4)[:w]
    for x in range(w):
        t=int(max(0,top[x]));a[:t,x]=(0,0,255)
        if t>4:a[t:t+2,x]=(26,52,58)
o=shrink(a,(WIDE,TALL));o,k=unfringe(o,[(lambda n:n[1]>n[0]+2 and n[1]>n[2]-10,(30,60,52)),(lambda n:True,(58,36,48))]);o=calm(o,128)
h,w=o.shape[:2];rise=(w-1)//2;q=np.zeros((h+rise,w,4))
for x in range(w):q[rise-x//2:rise-x//2+h,x]=o[:,x]
if which=='roots':                                    # crowns from the valley's own forest trees, so the two giants belong to the same woods
    t=np.asarray(Image.open(R+'/art/forest/tree-mature-1.png').convert('RGBA')).astype(float)[:118];g=t[...,1]>t[...,0]-4;g=N.binary_opening(g&(t[...,3]>0),iterations=1);lab,n=N.label(g);leaf=lab==1+np.argmax(N.sum(g,lab,range(1,n+1)));leaf=N.binary_fill_holes(N.binary_dilation(leaf,iterations=1))&(t[...,3]>0)
    pad=70;q=np.concatenate([np.zeros((pad,w,4)),q]);rise+=pad
    for cx,dy in((50,-26),(150,-34),(95,-48),(215,-30),(325,-30),(270,-50),(20,-6),(118,-8),(242,-6),(345,-4)):
        c=t[:,::-1] if cx%20 else t;f=leaf[:,::-1] if cx%20 else leaf;X=cx-68;Y=int(rise-cx/2)+dy-20
        for y,x in zip(*np.nonzero(f)):
            if 0<=Y+y<q.shape[0] and 0<=X+x<w:q[Y+y,X+x]=c[y,x]
ys=np.nonzero(q[...,3].any(1))[0];cut=ys[0];q=q[cut:ys[-1]+1]
base=lambda x:I['base']/3/TALL+rise-x/2-cut
d0,d1=[round(v/3/WIDE) for v in I['door']];L,S=d0-34,d1+34;print('size',q.shape[1],q.shape[0],'door',d0,d1,'fringe',k)
for n,(l,r) in dict(left=(0,L),door=(L,S),right=(S,w)).items():
    p=q[:,l:r].copy();y=np.nonzero(p[...,3].any(1))[0];p=p[y[0]:y[-1]+1];Image.fromarray(p.clip(0,255).round().astype('uint8')).save(f'{out}/valley-gate-{n}.png')
    print(json.dumps({n:dict(offset=[l,int(y[0])],size=[r-l,p.shape[0]],line=[[0,round(base(l)-y[0])],[r-l,round(base(r)-y[0])]])}))
