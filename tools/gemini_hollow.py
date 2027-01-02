"""Makes the firefly hollow entrance from Gemini's picture: the whole thing, a front layer (everything except the inside of the log, drawn over
a faerie walking in) and the front layer's night glow. Gemini's blocks came out 2.909 wide, so each block's inner pixels are averaged."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,trim
G=2.909;a=np.asarray(Image.open(R+'/art/source/gemini/6-firefly-hollow.png').convert('RGB')).astype(float);n=int(1024/G);S=[np.arange(int(np.ceil(k*G-.05)),max(int(np.ceil(k*G-.05))+1,int((k+1)*G+.05))) for k in range(n)]
o=np.zeros((n,n,4))
for y in range(n):
    for x in range(n):o[y,x,:3]=np.median(a[S[y]][:,S[x]].reshape(-1,3),axis=0)
c=o[...,:3];o[...,3]=np.where((c[...,2]>120)&(c[...,2]-np.maximum(c[...,0],c[...,1])>105)&(c[...,0]<95)&(c[...,1]<95),0,255)
LUM=np.array([.3,.59,.11]);o,k=unfringe(o,[(lambda n:n[1]>n[0]+4 and n[1]>n[2]-12,(30,66,62)),(lambda n:n[0]>n[1]+45 and n[2]>n[1]-6,(112,32,72)),(lambda n:True,(64,36,48))]);o=calm(o,150);t,(x0,y0)=trim(o);h,w=t.shape[:2];print('size',w,h,'fringe fixed',k,'corner',x0,y0)
P=lambda L:[((x/G-x0),(y/G-y0)) for x,y in L]                          # source picture to finished picture
save=lambda q,nm:Image.fromarray(q.clip(0,255).round().astype('uint8')).save(f'{R}/art/valley/{nm}.png')
save(t,'entrance-firefly-hollow-angled')
m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(P([(202,560),(203,690),(226,722),(250,742),(300,756),(365,760),(392,748),(402,705),(430,662),(440,560),(425,505),(385,470),(330,452),(250,470),(214,520)]),fill=255);m=np.asarray(m)>0
c=t[...,:3];al=t[...,3]>0;green=(c[...,1]>c[...,0]+3)&(c@LUM>34);pink=(c[...,0]>c[...,1]+62)&(c[...,2]>c[...,1]+6)|(c[...,0]>205)&(c[...,2]>120)&(c[...,0]>c[...,1]+30);f=t.copy();f[m&~green&~pink]=0
save(f,'entrance-firefly-hollow-front')
c=f[...,:3];al=f[...,3]>0;petal=al&(c[...,0]>168)&(c[...,0]>c[...,1]+74);near=N.binary_dilation(petal,iterations=2);gold=al&near&~petal&(c[...,0]>205)&(c[...,1]>120)&(c[...,2]<c[...,1]-30);
g=np.zeros_like(f);g[petal,:3]=255-(255-c[petal])*1.12;g[gold,:3]=c[gold];g[petal|gold,3]=255;save(g,'entrance-firefly-hollow-front-glow')
r=lambda L:[[round(x),round(y)] for x,y in P(L)]
print('doorway',r([(228,740),(400,757)]));print('backLine',r([(0,686)])[0][1],'frontLine',r([(0,752)])[0][1])
print('solid',r([(50,560),(120,450),(700,440),(880,430),(1000,680),(960,735),(690,762),(625,770),(420,786),(398,764),(402,700),(402,688),(226,688),(232,736),(210,747),(150,750),(50,725)]))
