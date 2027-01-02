"""Makes the royal lake entrance from the lotus in Gemini's page of four ideas. That page was drawn finer than game pixels, so this shrinks it
to true size (see SCALE), keeping the dark lines, then cuts the front layer a faerie walks under, and the night glow."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import unfringe,calm
SCALE=1.55;X0,Y0,X1,Y1=66,22,512,418;LUM=np.array([.3,.59,.11])
a=np.asarray(Image.open(R+'/art/source/gemini/7-royal-lake-ideas.png').convert('RGB')).astype(float)[Y0:Y1,X0:X1]
sky=(a[...,2]>140)&(a[...,2]-np.maximum(a[...,0],a[...,1])>95);lab,n=N.label(~sky);big=1+np.argmax(N.sum(~sky,lab,range(1,n+1)));keep=N.binary_dilation(lab==big,iterations=1)&~sky
H,W=int((Y1-Y0)/SCALE),int((X1-X0)/SCALE);o=np.zeros((H,W,4));L=a@LUM
for y in range(H):
    for x in range(W):
        ys=np.arange(int(y*SCALE),min(a.shape[0],int(np.ceil((y+1)*SCALE))));xs=np.arange(int(x*SCALE),min(a.shape[1],int(np.ceil((x+1)*SCALE))))
        wy=np.minimum(ys+1,(y+1)*SCALE)-np.maximum(ys,y*SCALE);wx=np.minimum(xs+1,(x+1)*SCALE)-np.maximum(xs,x*SCALE);w=np.outer(wy,wx).ravel();k=keep[np.ix_(ys,xs)].ravel()
        if w[k].sum()<.5*w.sum():continue
        c=a[np.ix_(ys,xs)].reshape(-1,3)[k];v=w[k];l=c@LUM;m=(c*v[:,None]).sum(0)/v.sum();dark=v[l<m@LUM-20].sum()/v.sum()
        o[y,x,:3]=c[l.argmin()] if dark>.42 else c[((c-m)**2).sum(1).argmin()];o[y,x,3]=255
o,k=unfringe(o,[(lambda n:n[1]>n[0]+2 and n[1]>n[2]-16,(28,60,62)),(lambda n:n[0]>n[1]+35 and n[2]>n[1]-6,(104,34,78)),(lambda n:n[0]>n[2]+40,(108,62,44)),(lambda n:True,(44,44,66))]);o=calm(o,128)
ys,xs=np.nonzero(o[...,3]);x0,y0=xs.min(),ys.min();t=o[y0:ys.max()+1,x0:xs.max()+1];h,w=t.shape[:2];print('size',w,h,'fringe',k)
P=lambda Q:[((120+x/5-X0)/SCALE-x0,(140+y/5-Y0)/SCALE-y0) for x,y in Q]       # points were read off a picture enlarged five times
r=lambda Q:[[round(x),round(y)] for x,y in P(Q)]
save=lambda q,nm:Image.fromarray(q.clip(0,255).round().astype('uint8')).save(f'{R}/art/valley/{nm}.png')
save(t,'entrance-royal-lake-angled')
inside=Image.new('L',(w,h));d=ImageDraw.Draw(inside);d.polygon(P([(515,455),(470,520),(330,590),(262,660),(238,760),(250,850),(290,930),(322,1000),(330,1042),(240,1056),(215,1010),(160,1040),(118,1085),(125,1160),(210,1262),(330,1320),(560,1330),(800,1230),(800,1185),(690,1170),(700,1120),(770,1040),(806,960),(800,880),(778,760),(700,660),(600,575)]),fill=255);inside=np.asarray(inside)>0
c=t[...,:3];vine=(c[...,1]>c[...,0]+12)&(c[...,1]>c[...,2]+28);yy,xx=np.mgrid[:h,:w];floor=yy>P([(0,1000)])[0][1]
f=t.copy();f[inside&~(vine&~floor)]=0;
lab,n=N.label(f[...,3]>0);s=N.sum(f[...,3]>0,lab,range(1,n+1))
for i in range(n):
    if s[i]<40:f[lab==i+1]=0
save(f,'entrance-royal-lake-front')
c=f[...,:3];al=f[...,3]>0;petal=al&(c[...,0]>185)&(c[...,0]>c[...,1]+52)&(c[...,2]>c[...,1]-30);gold=al&(c[...,0]>214)&(c[...,1]>140)&(c[...,2]<c[...,1]-38);blush=al&(c[...,0]>190)&(c[...,0]>c[...,1]+14)&(c[...,0]>c[...,2]+30);fill=N.binary_closing(petal|gold,iterations=2)&blush;g=np.zeros_like(f);g[fill,:3]=c[fill];g[petal,:3]=255-(255-c[petal])*1.1;g[gold,:3]=c[gold];g[petal|gold|fill,3]=255;save(g,'entrance-royal-lake-front-glow')
print('door',r([(325,1045),(695,1172)]));print('back',r([(0,905)])[0][1]);print('pad',r([(130,1085),(210,1245),(330,1290),(560,1300),(785,1200)]));print('inside',r([(330,1045),(300,905),(790,905),(690,1172)]))
