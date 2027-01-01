"""Three lamp post options, drawn at true size with a night glow picture for each."""
import sys,math,os;os.chdir('/home/claude/art');sys.path.insert(0,'/home/claude/art')
import numpy as np,acorn_options as ao
from PIL import Image
from scipy import ndimage as N
ao.W,ao.H=64,100;W,H=64,100;hx=ao.hx;ramp=ao.ramp;OUT='/home/claude/lamps/'
WOOD=ramp('#54303a #7a4a42 #9c6549 #bb8258 #d6a673');WL=hx('#3f2230');GR=ramp('#3a6a55 #4f8a55 #74ad57 #a3cf6c');GL=hx('#274a48');GOLD=ramp('#c9782f #eda53c #ffcb56 #ffe48a #fff6c9');GOL=hx('#7a3a2c');ST=ramp('#7d6070 #a08592 #bea2a8 #d9c3bc #efe0d2');SL=hx('#5d4256')
yy,xx=np.mgrid[:H,:W]
def new():return np.zeros((H,W,4),int),np.zeros((H,W,4),int)
def solid(d,m,rp,line,lev,g=None,glow=False):        # a shape with a one pixel outline; lev gives the shade, 0 dark to 1 light
    o=N.binary_dilation(m)&~m;d[o]=[*line,255];i=np.clip((lev*len(rp)).astype(int),0,len(rp)-1);d[m]=np.c_[np.array(rp)[i][m],np.full(m.sum(),255)]
    if g is not None:
        g[o]=0;g[m]=d[m] if glow else 0
def stone(d,cx,cy,rx,ry,moss=False):
    u=(xx-cx)/rx;v=(yy-cy)/ry;m=u*u+v*v<=1;solid(d,m,ST,SL,.56-.3*u-.42*v)
    if moss:
        k=m&(v<-.15+.25*np.sin(xx*1.7));i=np.clip(((.6-.25*u-.3*v)*4).astype(int),0,3);d[k]=np.c_[np.array(GR)[i][k],np.full(k.sum(),255)]
def base(d,cx):stone(d,cx-7,93,5.2,3.6);stone(d,cx+7,93.4,5.4,3.3,True);stone(d,cx,94,5.6,3.8)
def leaf(d,x,y,a,L,w,rp=GR,line=GL):
    dx=xx-x;dy=yy-y;c,s=math.cos(a),math.sin(a);t=(dx*c+dy*s)/L;n=(-dx*s+dy*c);wd=w*np.sin(np.pi*np.clip(t*.9+.06,0,1))**.8;m=(t>=0)&(t<=1)&(np.abs(n)<=wd)
    solid(d,m,rp,line,np.where(n*(1 if c>0 else -1)<0,.8,.4));r=m&(np.abs(n)<.5)&(t>.12)&(t<.85);d[r]=[*rp[0],255]
def save(n,d,g):
    g[(g[...,3]>0)&(d[...,3]>0)&(np.abs(d[...,:3]-hx('#3a6a55')).sum(-1)<1)]=0
    for c in [GL,WL,GOL,*GR]:g[(d[...,:3]==c).all(-1)]=0
    al=d[...,3]>0;e=al&~N.binary_erosion(al);bad=e&(ao.lum(d[...,:3].astype(float))>105);d[bad,:3]=GL if 0 else WL;g[e]=0
    b=Image.fromarray(d.astype('uint8')).getbbox();cx=32;m=max(cx-b[0],b[2]-cx);b=(cx-m,b[1],cx+m,b[3])
    Image.fromarray(d.clip(0,255).astype('uint8')).crop(b).save(OUT+n+'.png');Image.fromarray(g.clip(0,255).astype('uint8')).crop(b).save(OUT+n+'-glow.png');print(n,b[2]-b[0],b[3]-b[1],'closed gaps',bad.sum())
def curve(P,n=40):                                    # smooth path through 4 points
    a,b,c,e=map(np.array,P);return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e) for t in np.linspace(0,1,n)]
# A: a tall bellflower that bows over, glowing inside
def A():
    d,g=new();p=curve([(23,93),(19,55),(17,10),(33,11)])+curve([(33,11),(42,11.5),(45,15),(45,22)],16)[1:]
    ao.stroke(d,p,list(np.linspace(2.7,1.3,len(p))),GR,GL);leaf(d,21,62,-2.5,13,3.6);leaf(d,22,50,-.55,13,3.6);leaf(d,20,79,-.35,12,3.4)
    cx,top,bot=45,24,47;t=(yy-top)/(bot-top);hw=3.2+7.2*np.clip(t,0,1)**.55+2.6*np.clip((t-.72)/.28,0,1)**2
    lip=bot-2.2*np.abs(np.sin((xx-cx)*math.pi/8.4))*0+1.8*np.cos((xx-cx)*2*math.pi/8.3)-1.5
    m=(yy>=top)&(yy<=lip)&(np.abs(xx-cx)<=hw);u=(xx-cx)/np.maximum(hw,1)
    solid(d,m,GOLD,GOL,.34+.42*np.clip(t,0,1)-.20*u+.12*(np.abs(u)<.35),g,True)
    for k in(-.36,.36):
        r=m&(np.abs(u-k)<.07)&(t>.12)&(t<.92);d[r]=[*GOLD[1],255];g[r]=[*GOLD[1],255]
    for x,y in((45,47),(45,48),(44,49),(45,49),(46,49)):d[y,x]=[*(hx('#fff6c9')),255];g[y,x]=d[y,x]
    for x,y in((44,48),(46,48),(43,49),(47,49),(44,50),(45,50),(46,50)):d[y,x]=[*GOL,255]
    for a in(2.55,1.57,.6):leaf(d,45,22.5,a,8,2.2)
    base(d,23);save('lamp-bellflower',d,g)
# B: a crooked twig post with a jar of fireflies
def B():
    d,g=new();p=curve([(22,93),(25,66),(16,38),(21,10)])
    ao.stroke(d,p,list(np.linspace(3.6,2.3,len(p))),WOOD,WL);ao.stroke(d,curve([(20,19),(27,9),(37,8),(45,15)],24),list(np.linspace(2.4,1.4,24)),WOOD,WL);ao.stroke(d,[(21,38),(14,32),(11,26)],[1.6,1.3,1],WOOD,WL)
    leaf(d,11,26,-1.9,8,2.6);leaf(d,22,11,-2.4,8,2.7);leaf(d,33,10,-.8,7.5,2.4)
    for y in range(16,23):d[y,45]=[*hx('#a06a3c'),255]
    for y in range(17,22):
        for x in(44,46):
            if d[y,x,3]==0:d[y,x]=[*hx('#5d3230'),255]
    cx=45;t=(yy-27)/22;hw=np.where(t<.16,6+18*np.clip(t,0,1),9)-np.where(t>.85,(t-.85)*16,0);m=(t>=0)&(t<=1)&(np.abs(xx-cx)<=hw);u=(xx-cx)/9
    JR=ramp('#4f8276 #69a088 #8cbd96 #b5d8a4 #d9eeb4');q=np.hypot((xx-cx)/9,(yy-40)/11);solid(d,m,JR,hx('#2f4f56'),.80-.52*q,g,True);g[m]=np.c_[np.array(ramp('#8f9a3a #b3b848 #d3d158 #ece374 #fbf3a8'))[np.clip(((.9-.55*q)*5).astype(int),0,4)][m],np.full(m.sum(),255)]
    hl=m&(np.abs(u+.62)<.09)&(t>.2)&(t<.72);d[hl]=[*hx('#fffdf0'),255];g[hl]=[*hx('#fff8c0'),255]
    for x,y in((41,35),(48,32),(46,39),(41,44),(50,43)): # the fireflies: bright dots with a soft ring
        for a in range(-2,3):
            for b in range(-2,3):
                k=abs(a)+abs(b);c='#fffef0' if k==0 else '#ffe44f' if k==1 else '#e3e57a' if k==2 and abs(a)<2 and abs(b)<2 else None
                if c and m[y+b,x+a]:d[y+b,x+a]=[*hx(c),255];g[y+b,x+a]=[*hx('#fffef0' if k<2 else '#fff27a'),255]
    lid=(yy>=23)&(yy<=26)&(np.abs(xx-cx)<=6);solid(d,lid,ramp('#8f5a3c #b9794a #dba064 #f0c489'),WL,.75-.07*(xx-cx)-.1*(yy-23));g[22:28,37:54]=0
    base(d,22);save('lamp-firefly-jar',d,g)
# C: a flower bud on a straight stem, petals cupping the light
def C():
    d,g=new();p=curve([(32,93),(30,75),(34,55),(32,34)]);ao.stroke(d,p,list(np.linspace(3,2.3,len(p))),WOOD,WL)
    tw=[(32+3.4*math.sin(k*.42+1.2)+ (p[min(39,int(k*.62))][0]-32),90-k*.9) for k in range(60)]
    for s in range(0,58):
        if math.cos(s*.42+1.2)>-.1:
            x,y=tw[s];X,Y=int(round(x)),int(round(y));d[Y,X]=[*GR[2],255];d[Y+1,X]=[*GR[0],255]
    leaf(d,35,72,-.5,11,3.3);leaf(d,29,60,-2.6,11,3.3)
    PK=ramp('#a83a6c #d95f91 #f58db2 #ffb9cd #ffe1e0');PL=hx('#6f2450')
    def petal(cx,cy,a,L,w,sh,gl=True,rp=PK,line=PL):
        c,s=math.cos(a),math.sin(a);dx=xx-cx;dy=yy-cy;t=(dx*c+dy*s)/L;n=-dx*s+dy*c;wd=w*np.sin(np.pi*np.clip(t,0,1)**.8*.93+.12)**.85;m=(t>=0)&(t<=1)&(np.abs(n)<=wd);solid(d,m,rp,line,sh+.38*np.clip(t,0,1)-.018*(xx-cx),g,gl)
    petal(25,32,-2.02,22,5.2,.22);petal(39,32,-1.12,22,5.2,.14);petal(32,33,-1.57,29,6.4,.2)
    q=np.hypot((xx-32)/6.4,(yy-21)/8.6);solid(d,q<=1,GOLD,GOL,1.02-.5*q,g,True)
    petal(28.5,34,-1.95,18,5.4,.42);petal(35.5,34,-1.19,18,5.4,.34);petal(32,35,-1.57,13.5,5.6,.5)
    for a in(2.75,2.1,1.57,1.04,.39):leaf(d,32,34.5,a,8 if a!=1.57 else 6,2.3)
    base(d,32);save('lamp-blossom-bud',d,g)
A();B();C()
o=Image.new('RGB',(3*56*9,2*96*9))
for i,n in enumerate(('lamp-bellflower','lamp-firefly-jar','lamp-blossom-bud')):
    for r,(s,b) in enumerate((('','#8fb56a'),('-glow','#2a1236'))):
        im=Image.open(OUT+n+s+'.png');q=Image.new('RGBA',(60,96),b);q.alpha_composite(im.crop((max(0,im.width//2-30),0,im.width//2+30,im.height)) if im.width>60 else im,(max(0,30-im.width//2),96-im.height));o.paste(q.crop((2,0,58,96)).resize((56*9,96*9),0).convert('RGB'),(i*56*9,r*96*9))
o.save('/tmp/c.png')
