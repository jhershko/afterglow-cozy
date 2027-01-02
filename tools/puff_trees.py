"""Makes the valley's trees from Gemini's leafy puff trees (art/source/gemini/11-puff-tree-1.png and so on), the same way the cottages were made:
Gemini draws each one about 1.25 times bigger than the game needs, and tools/resize_lines.py shrinks it without losing its thin lines.
Each tree also gets a pink blossom version: the same light and shade, in the pinks of the Blossom cottage's roof. Trunk, moss and roots stay as they are.
usage: python3 tools/puff_trees.py"""
import os,sys,glob,subprocess,tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe
LUM=np.array([.3,.59,.11]);SHRINK=1.25
PINKS=np.array([(106,32,73),(134,46,86),(172,64,104),(205,88,122),(232,114,140),(247,146,162),(254,180,184),(255,206,200),(255,228,214)],float)
def small(f):
    o=read(f,4);o,k=unfringe(o,[(lambda n:n[1]>n[0]+4,(38,62,64)),(lambda n:True,(74,42,50))]);ys=np.nonzero(o[...,3].any(1))[0];tall=round((ys[-1]-ys[0]+1)/SHRINK)
    with tempfile.TemporaryDirectory() as d:
        Image.fromarray(o.clip(0,255).round().astype('uint8')).save(d+'/a.png');subprocess.run([sys.executable,R+'/tools/resize_lines.py',d+'/a.png',d+'/b.png',str(tall),'120'],check=True,stdout=subprocess.DEVNULL);return np.asarray(Image.open(d+'/b.png').convert('RGBA')).astype(float)
def crown(o):
    """Which pixels are leaves, and which belong to the little pale blossoms among them. Everything else is wood and moss."""
    c=o[...,:3];al=o[...,3]>0;h=o.shape[0];yy=np.mgrid[0:h,0:o.shape[1]][0];wood=al&(c[...,0]>c[...,1]+26)&(c[...,0]>c[...,2]+8);lab,n=N.label(wood,np.ones((3,3)));trunk=lab==1+np.argmax(N.sum(wood,lab,range(1,n+1)))
    top=al&~trunk&(yy<h*.66);flower=top&(c[...,0]>c[...,1]+16)&(c@LUM>120)&(c[...,2]>c[...,1]-45);return top&~flower,flower
def pink(o):
    """The blossom version: every leaf keeps its light and shade but takes the petal roof's pinks, and the little blossoms turn cream."""
    m,fl=crown(o);l=o[...,:3]@LUM;q=o.copy();a,b=np.percentile(l[m],[1,99.2]);k=np.clip((l-a)/(b-a),0,1)**.92*(len(PINKS)-1);q[m,:3]=PINKS[np.round(k).astype(int)[m]];q[fl,:3]=(255,244,228);return q
def deep(o,much=1.):
    """The same tree standing in the shade of a thick forest: darker and a little cooler leaves. The woods mix these in, so they have depth."""
    m,fl=crown(o);q=o.copy();q[m,:3]=o[m,:3]*(1-much*(1-np.array((.66,.8,.84))));q[fl,:3]=o[fl,:3]*(1-much*.16);return q
def planted(o):
    """Gives the first tree a quieter foot. Gemini drew five equal roots that looked like toes. Here the trunk's own wood widens into the ground, with one
    clear root on the left and a low bump on the right, and a little moss and grass where it meets the soil."""
    top,end=133,157;q=o.copy();q[top:]=0;src=o[118:133];al=src[...,3]>0;rng=np.random.default_rng(4)
    row=np.nonzero(o[131,:,3]>0)[0];xl,xr=row[0],row[-1];cx=(xl+xr)/2;dark=np.array((84,46,42.));edge={}
    for y in range(top,end+1):
        t=(y-top)/(end-top);l=xl-19*t**2.1;r=xr+13*t**1.9;s=o[int(round(132-t*15))]
        for x in range(int(round(l)),int(round(r))+1):
            u=(x-l)/(r-l);low=end-(7*((cx-x)/(cx-xl+19))**2 if x<cx else 8*((x-cx)/(xr+13-cx))**1.8)-.7*np.sin(x*.55)
            if y>low:continue
            k=int(round(xl+2+u*(xr-xl-4)));c=s[k,:3].copy()
            # the crease beside each root, and the shade where the foot turns under
            c1=.36-.08*t;c2=.72+.04*t
            if t>.42 and abs(u-c1)*(r-l)<.75:c=c*.66
            elif t>.5 and 0<(c1-u)*(r-l)<4:c=c*.5+np.array((205,148,90))*.5
            if t>.68 and abs(u-c2)*(r-l)<.7:c=c*.72
            if y>low-2:c=c*.8
            q[y,x,:3]=c;q[y,x,3]=255
    a=q[...,3]>0;p=np.pad(a,1);rim=a&~(p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);rim[:top]=False;q[rim,:3]=dark
    wood=a&~rim
    MOSS=[(58,112,84),(84,148,80),(126,178,78),(164,200,96)]
    for mx,my,w,h in((44,148,7,4.5),(50,144,4,5),(87,148,5,3)):          # moss, in uneven patches
        for y in range(top,end+1):
            for x in range(int(mx-w),int(mx+w)+1):
                d=((x-mx)/w)**2+((y-my)/h)**2+.34*np.sin(x*1.9+mx)*np.cos(y*1.3)
                if d<1 and wood[y,x]:q[y,x,:3]=MOSS[int(np.clip(2.7-(x-mx)/w*.9-(y-my)/h*1.3-(1 if mx>80 else 0),0,3))]
    def foot(x):
        c=np.nonzero(a[:,int(np.clip(x,0,a.shape[1]-1))])[0];return c[-1] if len(c) and c[-1]>top else 151
    for gx,tall,lean in((35,4,-.5),(37,6,-.3),(38,8,-.1),(40,6,.15),(42,4,.4),(44,3,.3),(57,3,-.4),(59,5,-.1),(60,4,.3),(62,3,.5),(86,3,-.4),(88,5,-.25),(90,7,-.05),(91,6,.2),(93,4,.5)):      # grass in three uneven tufts
        b=foot(min(max(gx,38),91))+1;light=0 if gx>75 else 1
        for i in range(tall):
            x=int(round(gx+lean*i*i/tall*1.5));y=b-i;k=int(np.clip(i/tall*3+light*.8,1-(1-light),3))
            for dx in((0,1) if i<tall*.45 else (0,)):q[y,x+dx,:3]=MOSS[k];q[y,x+dx,3]=255
    return q[:np.nonzero(q[...,3].any(1))[0][-1]+1]
save=lambda o,f:Image.fromarray(o.clip(0,255).round().astype('uint8')).save(f'{R}/art/{f}.png')
if __name__=='__main__':
    for f in sorted(glob.glob(R+'/art/source/gemini/11-puff-tree-[0-9].png')):
        n=f[-5];o=small(f);o=planted(o) if n=='1' else o;save(o,f'forest/tree-puff-{n}');save(pink(o),f'valley/tree-puff-pink-{n}');save(deep(o),f'forest/tree-puff-deep-{n}');save(deep(o,.5),f'forest/tree-puff-shade-{n}');print(n,o.shape[1],o.shape[0])
