"""Makes the Blossom cottage's night picture: light only from under the lowest petals, spilling down the wall, plus the windows
and window boxes. usage: blossom_underglow.py old-glow.png cottage.png new-glow.png
old-glow is the first version, which outlined every petal on the roof (in git before Jan 1, 2027, 5 pm)."""
import sys
import numpy as np
from PIL import Image
g=np.asarray(Image.open(sys.argv[1]).convert('RGBA')).copy();art=np.asarray(Image.open(sys.argv[2]).convert('RGBA')).astype(int)
ROOF=106;h,w=g.shape[:2];new=g.copy();new[:ROOF]=0                 # everything above this row is roof
edge=np.full(w,-1)
for x in range(w):
    lit=np.nonzero(g[:ROOF,x,3])[0]
    if len(lit):
        b=lit[-1];edge[x]=b
        for k in range(3):                                          # the petal's bright rim, 3 pixels at most
            if g[b-k,x,3]:new[b-k,x]=g[b-k,x]
            else:break
xs=np.nonzero(edge>=0)[0];full=np.interp(np.arange(w),xs,edge[xs])
for x in range(w):
    for y in range(int(full[x])+1,min(h,int(full[x])+24)):           # soft pink light on the wall under the petals
        r,gr,b,a=art[y,x]
        if a>200 and r>150 and gr>110 and gr>b and new[y,x,3]==0:     # only on the cream wall
            new[y,x]=(255,158,176,int(150*(1-(y-full[x])/24)**1.5))
Image.fromarray(new).save(sys.argv[3])
