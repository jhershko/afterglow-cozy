"""Makes the misty forest entrance from the mushrooms in Gemini's page of four ideas: the whole picture, the front layer a faerie walks under,
and the night glow of the mushroom caps."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm,shrink
SCALE=1.5;X0,Y0,X1,Y1=112,388,606,746;LUM=np.array([.3,.59,.11])
o=shrink(np.asarray(Image.open(R+'/art/source/gemini/5-misty-forest-ideas.png').convert('RGB')).astype(float)[Y0:Y1,X0:X1],SCALE)
o,k=unfringe(o,[(lambda n:n[1]>n[0]+2 and n[1]>n[2]-10,(30,60,52)),(lambda n:n[0]>n[1]+45 and n[2]>n[1]-6,(108,34,66)),(lambda n:True,(58,36,48))]);o=calm(o,128)
ys,xs=np.nonzero(o[...,3]);x0,y0=xs.min(),ys.min();t=o[y0:ys.max()+1,x0:xs.max()+1];h,w=t.shape[:2];print('size',w,h,'fringe',k)
P=lambda Q:[((270+x/6-X0)/SCALE-x0,(470+y/6-Y0)/SCALE-y0) for x,y in Q]      # points were read off a picture enlarged six times
r=lambda Q:[[round(x),round(y)] for x,y in P(Q)]
save=lambda q,nm:Image.fromarray(q.clip(0,255).round().astype('uint8')).save(f'{R}/art/valley/{nm}.png')
def area(Q):
    m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(P(Q),fill=255);return np.asarray(m)>0
inside=area([(560,270),(350,345),(235,440),(190,560),(185,690),(135,770),(165,900),(195,1090),(275,1205),(380,1245),(700,1225),(830,1120),(890,1000),(955,880),(950,740),(890,560),(750,395),(640,285)]);ground=area([(-1000,1240),(150,1240),(380,1235),(700,1215),(1000,1240),(2100,1240),(2100,1800),(-1000,1800)])
c=t[...,:3];vine=(c[...,1]>c[...,0]+8)&(c[...,1]>c[...,2]+4)&(c@LUM>42);f=t.copy();f[(inside&~vine)|ground]=0
# the trail and grass in front melt into the game's own ground: no outline, and the dirt thins out toward the bottom
al=t[...,3]>0;yy=np.arange(h)[:,None]*np.ones((1,w));rng=np.random.default_rng(3);dirt=(c[...,0]>c[...,1]+14);edge=al&~N.binary_erosion(al,iterations=2)&ground&(c@LUM<92);gone=edge|(ground&dirt&(rng.random((h,w))<(yy-190)/22));b=t.copy();b[gone]=0
lab,n=N.label(b[...,3]>0);s=N.sum(b[...,3]>0,lab,range(1,n+1))
for i in range(n):
    if s[i]<6:b[lab==i+1]=0
save(b,'entrance-misty-forest')
lab,n=N.label(f[...,3]>0);s=N.sum(f[...,3]>0,lab,range(1,n+1))
for i in range(n):
    if s[i]<12:f[lab==i+1]=0
save(f,'entrance-misty-forest-front')
c=f[...,:3];al=f[...,3]>0;red=al&(c[...,0]>165)&(c[...,0]>c[...,1]+62)&(c[...,2]>40);gold=al&(c[...,0]>185)&(c[...,1]>105)&(c[...,2]<c[...,1]-52);core=N.binary_opening(red|gold);cap=N.binary_fill_holes(N.binary_closing(core,iterations=3))&al&(c[...,0]>c[...,1]+18)&(c[...,0]>120)
g=np.zeros_like(f);g[cap,:3]=255-(255-c[cap])*1.05;g[cap,3]=255;save(g,'entrance-misty-forest-front-glow')
print('door',r([(290,1215),(790,1215)]));print('back',r([(0,1110)])[0][1]);print('front line',r([(0,1235)])[0][1]);print('trail',r([(330,1230),(300,1110),(800,1110),(760,1220),(620,1330),(700,1600),(330,1600),(400,1400)]))
