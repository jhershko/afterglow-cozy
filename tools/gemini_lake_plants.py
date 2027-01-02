"""Cuts Gemini's page of giant water plants into four pieces at game size, plus a mirrored copy of each and their night glows.
They make the wall around the royal lake entrance."""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,shrink,trim
from declutter import declutter
SCALE=2.7;LUM=np.array([.3,.59,.11]);out=R+'/art/lake/';os.makedirs(out,exist_ok=True)
a=np.asarray(Image.open(R+'/art/source/gemini/9-lake-plants.png').convert('RGB')).astype(float)
def alone(box):
    """Only the plant in this box: loose bits that touch nothing (small pads) stay, since shrink keeps just the biggest shape."""
    x0,y0,x1,y1=box;c=a[y0:y1,x0:x1].copy();return c
for name,box in {'lake-leaves':(50,20,465,496),'lake-reeds':(557,28,962,500),'lake-vines':(66,526,452,1004),'lake-pads':(527,696,1009,990)}.items():
    o=shrink(alone(box),SCALE);o,k=unfringe(o,[(lambda n:n[0]>n[1]+40 and n[2]>n[1]-8,(104,34,70)),(lambda n:n[0]>n[2]+45,(92,52,44)),(lambda n:True,(26,52,62))]);o=calm(o,72);t,_=trim(o)
    c=t[...,:3];al=t[...,3]>0;pink=al&(c[...,0]>150)&(c[...,0]>c[...,1]+48)&(c[...,2]>c[...,1]+4);gold=al&(c[...,0]>185)&(c[...,1]>130)&(c[...,2]<c[...,1]-35)
    g=np.zeros_like(t);g[pink,:3]=255-(255-c[pink])*1.08;g[gold,:3]=c[gold];g[pink,3]=255;g[gold,3]=190
    for i,f in enumerate((1,-1)):
        for q,s in((declutter(t,colors=18,patch=7,times=2,lo=44,hi=196,sat=1.12),''),(g,'-glow')):
            Image.fromarray(q[:,::f].clip(0,255).round().astype('uint8')).save(f'{out}{name}-{i+1}{s}.png')
    print(name,t.shape[1],t.shape[0],'fringe',k,'glowing',int((pink|gold).sum()))
