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
    """Which pixels are leaves: everything in the crown that isn't wood or one of the little blossoms."""
    c=o[...,:3];al=o[...,3]>0;h=o.shape[0];yy=np.mgrid[0:h,0:o.shape[1]][0];wood=al&(c[...,0]>c[...,1]+18)&(c[...,0]>c[...,2]+14);lab,n=N.label(wood,np.ones((3,3)));big=lab==1+np.argmax(N.sum(wood,lab,range(1,n+1)));low=h*.66;leaf=al&~big&(yy<low)
    flower=wood&~big&(yy<low)|(al&(c.min(2)>150)&(c[...,0]>c[...,1]+8)&(yy<low));return leaf&~N.binary_dilation(flower)|(leaf&~flower&False),flower&leaf
def pink(o):
    leaf,fl=crown(o);c=o[...,:3];l=c@LUM;q=o.copy();m=(crown(o)[0])|((o[...,3]>0)&False);a,b=np.percentile(l[m],[1,99.2]);k=np.clip((l-a)/(b-a),0,1)**.92*(len(PINKS)-1);i=np.round(k).astype(int);q[m,:3]=PINKS[i[m]]
    near=N.binary_dilation(fl,iterations=1)&~m&(o[...,3]>0);q[fl&(l>120),:3]=(255,246,232);return q
save=lambda o,f:Image.fromarray(o.clip(0,255).round().astype('uint8')).save(f'{R}/art/{f}.png')
if __name__=='__main__':
    for f in sorted(glob.glob(R+'/art/source/gemini/11-puff-tree-[0-9].png')):
        n=f[-5];o=small(f);save(o,f'forest/tree-puff-{n}');save(pink(o),f'valley/tree-puff-pink-{n}');print(n,o.shape[1],o.shape[0])
