"""One shared cottage door (plain black hinges) with a different carving for each cottage.
usage: doors.py  (edit the pictures made of letters below to change a carving: # line, + light, o middle, - shade, v vein, . nothing)"""
import numpy as np
from PIL import Image
from scipy import ndimage as N
hx=lambda s:[int(s[i:i+2],16) for i in(1,3,5)]
C={'#':'#54291f','+':'#d9a06c','o':'#c2855a','-':'#a56a47','v':'#7d4631'}
ART={
'mushroom':""".....######.....
...##++++oo##...
..#++##ooooo-#..
.#++#--#oo##o-#.
.#oo#--#o#--#-#.
#oooo##oo#--#o-#
#oooooooooo##o-#
#-o--------oo--#
.##############.
....#+ooo--#....
....#+oo---#....
...#++ooo---#...
...#+oooo---#...
....########....""",
}
def shape(blobs,w,h):                                # smooth outline around a few overlapping circles, lit from the upper left
    y,x=np.mgrid[:h,:w];k=np.zeros((h,w),int)-1;q=np.full((h,w),9.)
    for n,(cx,cy,r) in enumerate(blobs):
        d=np.hypot(x-cx,y-cy)/r;c=(d<1)&(d<q);k[c]=n;q[c]=d[c]
    g=np.full((h,w),'.',dtype='<U1');I=k>=0;O=N.binary_dilation(I)&~I;g[O]='#'
    for yy,xx in zip(*np.where(I)):
        cx,cy,r=blobs[k[yy,xx]];l=-((xx-cx)+(yy-cy)*1.1)/r;g[yy,xx]='+' if l>.35 else '-' if l<-.75 else 'o'
    return g,k
def flower():
    import math
    P=[(8.5+4.7*math.sin(i*math.tau/5),8.8-4.7*math.cos(i*math.tau/5),3.25) for i in range(5)];g,k=shape(P,18,18)
    y,x=np.mgrid[:18,:18];d=np.hypot(x-8.5,y-8.8)
    for yy in range(18):
        for xx in range(18):
            if k[yy,xx]>=0 and d[yy,xx]<6.2 and any(0<=xx+a<18 and k[yy,xx+a]>=0 and k[yy,xx+a]>k[yy,xx] for a in(1,-1)):g[yy,xx]='v'
    g[d<3.1]='#';g[d<2.2]='+';return [''.join(r) for r in g]
def leaf():
    c=8.5;P=[(c,3,2.3),(c-3.7,6.3,2.35),(c+3.7,6.3,2.35),(c-4.8,12,2.6),(c+4.8,12,2.6),(c,6,2.5),(c,9.2,2.1),(c,12.4,2.9),(c,15,1.9)]
    g,k=shape(P,18,20)
    for yy in range(20):
        for xx in range(18):
            if k[yy,xx]>=0:g[yy,xx]='+' if xx<8 and yy<12 else '-' if xx>11 and yy>9 else 'o'
    for yy in range(4,17):g[yy,8]='v';
    for yy,l in((7,5),(13,6)):
        for n in range(1,l):
            for X in(8-n,8+n):
                if k[yy-n//2+1,X]>=0:g[yy-n//2+1,X]='v'
    g[16:20,8]='#';g[16:19,9]='#';return [''.join(r) for r in g]
S=np.asarray(Image.open('toad-olddoor.png')).astype(int);X0,Y0,DW,DH=59,100,42,59
D=S[Y0:Y0+DH,X0:X0+DW].copy();y,x=np.mgrid[:DH,:DW]
m=(D[...,3]>0)&(D[...,2]<138);m[14:,:]=D[14:,:,3]>0
for r in range(14):
    k=np.where(m[r])[0];k=k[(k>20-21)&(k<42)];m[r]=False;half=(k.max()-k.min())//2;m[r,20-half:21+half+1]=True
def clear(r0,r1,off):                                # planks run up and down, so the wood beside the arrows can be copied from above or below
    D[r0:r1,6:26]=D[r0+off:r1+off,6:26]
clear(16,28,12);clear(40,52,-12)
ed=m&~N.binary_erosion(np.pad(m,1))[1:-1,1:-1];ed[DH-1]=ed[DH-1];D[ed,:3]=hx('#54291f')
H1,H2,H3=hx('#2f2733'),hx('#54485c'),hx('#8d8296')
for t in(19,43):                                     # the hinge plates
    D[t:t+8,5:9,:3]=H1;D[t+1:t+7,6:8,:3]=H2;D[t+2,6,:3]=H3;D[t+5,6,:3]=H3
pale=m&~ed&(D[...,2]>104)&(y<20)&(D[...,0]>150);D[pale,:3]=hx('#b87a52');D[~m]=0
def door(kind):
    d=D.copy();rows=ART[kind].split('\n') if kind in ART else {'flower':flower,'leaf':leaf}[kind]();h=len(rows);top=17-h//2;left=21-len(rows[0])//2
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c!='.':d[top+j,left+i,:3]=hx(C[c])
    return d
def hang(src,dst,kind):
    a=np.asarray(Image.open(src)).astype(int).copy();h,w=a.shape[:2];ox={'toad':59,'blos':53,'acor':50}[dst[:4]];oy=h-DH;d=door(kind)
    M=np.zeros((h,w),bool);M[oy:oy+DH,ox:ox+DW]=m;v=a[...,:3]
    old=(a[...,3]>0)&~M&N.binary_dilation(M,iterations=3)&(v[...,2]<150)&(v[...,0]-v[...,2]>45)&((np.mgrid[:h,:w][0]<oy+18)|((v[...,0]>v[...,1]+28)&(v[...,2]<100)))
    near=(a[...,3]>0)&~M&~old;i=N.distance_transform_edt(~near,return_distances=False,return_indices=True);a[old]=a[i[0],i[1]][old]
    a[oy:oy+DH,ox:ox+DW][m]=d[m];Image.fromarray(a.astype('uint8'),'RGBA').save(dst);print(dst,w,h,'old bits cleared',old.sum())
hang('toad-olddoor.png','toad.png','mushroom');hang('blossom-olddoor.png','blossom.png','flower');hang('acorn-a.png','acorn-final.png','leaf')
