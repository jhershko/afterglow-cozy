"""Draws the fog that rolls out of the misty forest: four long, puffy banks made of overlapping round puffs, in flat steps from thin to thick.
usage: python3 tools/fog.py"""
import os
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));COLOR=[(196,216,220),(214,230,230),(232,242,238)];SEE=[56,122,186]
for n,(w,h,seed) in enumerate(((300,64,1),(260,54,2),(340,70,3),(220,48,4))):
    g=np.random.default_rng(seed);yy,xx=np.mgrid[0:h,0:w].astype(float);f=np.zeros((h,w))
    for _ in range(26):
        u=np.clip(g.normal(0,.17),-.3,.3);x=w*(.5+u);r=h*(.34-.38*abs(u))*g.uniform(.75,1.15);y=h*.62-g.uniform(0,1)*h*.2+abs(u)*h*.3
        f=np.maximum(f,1-np.hypot((xx-x)/(r*2.1),(yy-y)/r))
    f=np.where(yy>h*.66,f-(yy-h*.66)/h*1.3,f);o=np.zeros((h,w,4))
    for t,c,a in zip((.02,.3,.56),COLOR,SEE):k=f>t;o[k]=(*c,a)
    Image.fromarray(o.astype('uint8')).save(f'{R}/art/valley/fog-{n+1}.png')
