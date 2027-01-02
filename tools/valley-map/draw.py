# Draws map/valley-map.png from the positions in map/valley.json, and checks that every place can be reached on foot.
import numpy as np, json, os
from PIL import Image, ImageDraw
from scipy import ndimage as nd
S=12                                     # picture pixels per tile
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(os.path.dirname(HERE))
h=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
D=json.load(open(REPO+'/map/valley.json'));W,H=D['size'];places,stream,land=D['places'],D['river'],D['villageLand'];paths=D['paths']
rng=np.random.default_rng(5)
def curve(P,n=40):
    P=np.array([P[0]]+P+[P[-1]],float);o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=P[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-2]])
F=4; gw,gh=W*F,H*F                       # work finer than tiles for a smooth picture
yy,xx=np.mgrid[0:gh,0:gw]/F
def noise(s,seed):
    r=np.random.default_rng(seed);a=r.random((int(H/s)+4,int(W/s)+4));return nd.map_coordinates(a,[yy/s+1,xx/s+1],order=3,mode='nearest')-.5
def dist(P):
    m=np.ones((gh,gw),bool)
    for x,y in curve(P,160):
        i,j=int(y*F),int(x*F)
        if 0<=i<gh and 0<=j<gw:m[i,j]=0
    return nd.distance_transform_edt(m)/F
n1,n2=noise(9,1),noise(4,2)
edge=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy))
forest=edge<9+n1*7+n2*2
forest|=(xx-118)*.62+(8-yy)>9+n1*6+n2*2                       # the northeast corner is woods
forest&=~(np.hypot((xx-125)/9,(yy-17)/8)+n2*.3<1)            # except the clearing at the misty forest
lake=np.hypot((xx-155)/3.6,(yy-90.4)/2.6)+n2*.25<1                # the pool under the lotus, where the river ends
sd=dist(stream); water=lake|(sd<2.1+n2*.8)
sd=np.minimum(sd,dist(D['riverAboveFall']));water|=sd<2.1;fall=(abs(xx-11)<2.3)&(yy>3)&(yy<9.6)
pd=np.full((gh,gw),99.)
for P in paths.values():pd=np.minimum(pd,dist(P))
path=pd<1.15+n2*.6
green=np.hypot((xx-83)/10.5,(yy-58)/6.5)+n2*.25<1
forest&=~(pd<3.2); forest&=~(sd<3)
forest&=~lake
bridge=water&~lake&(pd<1.5)
village=((abs(xx-87)/35)**4+(abs(yy-59.5)/21)**4+n2*.25<1)&(sd>4)&~water&~((xx<56)&(yy>66))
solid=forest|(water&~bridge)|fall
# colors from the style guide
C=dict(grass='#8abb48',g2='#b2cf74',g3='#798d47',leaf='#46a064',l2='#48795b',l3='#85bd86',dirt='#ecc094',d2='#f2d2a6',water='#4cc0cf',w2='#89d2cd',w3='#4c90a8',bl='#f78bb0',b2='#faafb8',b3='#c76a92',stone='#c79aa8',wood='#a5533f',bark='#6c3050')
img=np.zeros((gh,gw,3),np.uint8);img[:]=h(C['grass'])
img[(n1+n2*.6)>.13]=h('#98c456');img[(n1+n2*.6)<-.17]=h('#7fae45')
img[village]=h('#a9cf63');img[village&((n1+n2*.6)>.13)]=h('#b4d874')
img[path|green]=h(C['dirt']);img[(path|green)&(n2>.08)]=h(C['d2'])
bank=nd.binary_dilation(water,iterations=3)&~water;img[bank&~path]=h(C['stone'])
img[water]=h(C['water']);img[water&(noise(1.6,8)>.16)]=h(C['w2']);img[nd.binary_dilation(~water,iterations=2)&water]=h(C['w3'])
img[bridge]=h(C['wood']);img[forest]=h('#3d6a50')
img[fall]=h('#bfe2cb');img[fall&((xx*F).astype(int)%4==0)]=h(C['w2'])
im=Image.fromarray(img).resize((W*S,H*S),0);d=ImageDraw.Draw(im)
k=S
def el(x,y,rx,ry,c):d.ellipse([(x-rx)*k,(y-ry)*k,(x+rx)*k,(y+ry)*k],fill=h(c))
def tree(x,y,r,cs):el(x+.15,y+.35,r,r*.9,'#4c314b');el(x,y,r,r*.9,cs[0]);el(x-.15*r,y-.2*r,r*.72,r*.62,cs[1]);el(x-.3*r,y-.38*r,r*.36,r*.3,cs[2])
LF=(C['l2'],C['leaf'],C['l3']);BF=(C['b3'],C['bl'],C['b2']);items=[]
def ok(x,y,m,t=.5):return m[min(gh-1,max(0,int(y*F))),min(gw-1,max(0,int(x*F)))]
free=~(solid|village|path|green|nd.binary_dilation(water,iterations=6)|(pd<2.3))
for y in np.arange(0,H,1.9):
    for x in np.arange(0,W,1.9):
        X,Y=x+rng.uniform(-.6,.6),y+rng.uniform(-.6,.6)
        if ok(X,Y,forest):items.append((Y,'t',X,rng.uniform(1.35,1.9),BF if rng.random()<.16 else LF))
def scatter(n,cx,cy,rx,ry,kind,gap):
    got=[]
    for _ in range(n*40):
        a,r=rng.uniform(0,6.28),rng.random()**.5;X,Y=cx+np.cos(a)*rx*r,cy+np.sin(a)*ry*r
        if 6<X<W-5 and 5<Y<H-5 and ok(X,Y,free) and all(np.hypot(X-p,Y-q)>gap for p,q in got):
            got.append((X,Y));items.append((Y,)+kind(X))
            if len(got)>=n:break
scatter(46,80,48,70,44,lambda X:('t',X,rng.uniform(1.3,1.8),LF if rng.random()<.6 else BF),6)
cols=['#ff6277','#ffc931','#ff9fd2','#fff3e4']
scatter(330,24,76,15,11,lambda X:('f',X,.38,cols[rng.integers(4)]),.75)
scatter(50,126,93,16,5,lambda X:('f',X,.34,cols[rng.integers(4)]),1)
scatter(230,80,50,72,44,lambda X:('f',X,.3,cols[rng.integers(4)]),1.6)
items.append((31,'big',80,0,0))
for x,y in D['cottages']:items.append((y,'house',x,0,0))
for y,kind,x,r,c in sorted(items,key=lambda i:i[0]):
    if kind=='t':tree(x,y,r,c)
    elif kind=='f':el(x,y,r,r,c)
    elif kind=='big':
        el(x,y-.2,2.2,1.5,'#5b214a');d.rectangle([(x-1.3)*k,(y-5)*k,(x+1.3)*k,y*k],fill=h('#93525f'))
        for a,b,r in((-4,-6,3.4),(4,-6,3.4),(0,-5,3.6),(-2.2,-8.6,3.4),(2.4,-8.6,3.4)):tree(x+a,y+b,r,BF)
    else:
        d.rectangle([(x-2)*k,(y-2.6)*k,(x+2)*k,y*k],fill=h('#ffe6b8'));d.rectangle([(x-.5)*k,(y-1.5)*k,(x+.5)*k,y*k],fill=h('#8c4241'))
        d.pieslice([(x-3)*k,(y-5.6)*k,(x+3)*k,(y+.6)*k],180,360,fill=h('#f0587c'));el(x,y-5.5,.6,.5,C['leaf'])
# plots: 7 by 6 tiles each, enough for a cottage and a small yard, kept off paths, water and the green
plots=[];homes=D['cottages']
for y in np.arange(land[1]+3.5,land[3]-2,.5):
    for x in np.arange(land[0]+3.5,land[2]-3,.5):
        box=(slice(int((y-3)*F),int((y+3)*F)),slice(int((x-3.5)*F),int((x+3.5)*F)))
        if not village[box].all() or (pd[box]<1.6).any() or green[box].any() or any(abs(x-a)<7 and abs(y-(b-2.5))<7 for a,b in homes) or any(abs(x-a)<8 and abs(y-b)<7 for a,b in plots):continue
        plots.append((x,y))
for x,y in plots:
    for q in np.arange(-3.5,3.5,.5):
        for Y in(-3,3):d.line([(x+q)*k,(y+Y)*k,(x+q+.25)*k,(y+Y)*k],fill=h('#fff6e6'),width=3)
    for q in np.arange(-3,3,.5):
        for X in(-3.5,3.5):d.line([(x+X)*k,(y+q)*k,(x+X)*k,(y+q+.25)*k],fill=h('#fff6e6'),width=3)
print('plots',len(plots))
# ways out of the valley: a dark hollow in the east, mist in the northeast, a gate in the west
from PIL import ImageFilter
el(154,48,6.5,5,'#241a38');el(153,48,4.6,3.6,'#150f26')
for i in range(40):
    a,r=rng.uniform(0,6.28),rng.random()**.5;el(151+np.cos(a)*7*r,48+np.sin(a)*5*r,.22,.22,'#fff27a')
def mist(blobs,c):
    global im,d
    m=Image.new('L',im.size,0)
    for x,y,rx,ry,a in blobs:
        t=Image.new('L',im.size,0);ImageDraw.Draw(t).ellipse([(x-rx)*k,(y-ry)*k,(x+rx)*k,(y+ry)*k],fill=a);m=Image.fromarray(np.maximum(np.array(m),np.array(t)))
    im.paste(Image.new('RGB',im.size,h(c)),(0,0),m.filter(ImageFilter.GaussianBlur(10)));d=ImageDraw.Draw(im)
el(127,9,3.4,3.6,'#33264a')
mist(((127,8,8,3,160),(121,13,6,2,170),(130,13,7,2,180),(126,17,6,1.5,120)),'#e6d9ee')
mist(((153,89.4,4,1.2,110),),'#dfeaf4')
d.rectangle([6.2*k,44*k,7.6*k,53*k],fill=h('#a5533f'),outline=h('#5f2144'),width=3)
for x,y,c in((152.6,90,C['b3']),(156.4,90,C['b3']),(153.4,88.8,C['bl']),(155.6,88.8,C['bl']),(154.5,88.4,C['b2'])):el(x,y+1,1.5,2.3,c)      # the lotus
el(154.5,91.4,1.1,1.3,'#dfeaf4')
im.save(HERE+'/base.png')
# can you walk to every place from the green?
t=~(solid.reshape(H,F,W,F).mean((1,3))>.5)
lab,_=nd.label(t);home=lab[58,83]
for n,(x,y) in places.items():
    x,y=round(x),round(y)
    near=(lab[max(0,y-9):y+10,max(0,x-9):x+10]==home).any();print(n,'on walkable' if lab[y,min(x,W-1)]==home else 'edge ok' if near else 'CUT OFF')
print('walkable share',round((lab==home).mean(),2))

def walk(*parts):
    L=0
    for n,a,b in parts:
        c=curve(paths[n]);i,j=[np.hypot(*(c-np.array(q)).T).argmin() for q in(a,b)];L+=np.hypot(*np.diff(c[min(i,j):max(i,j)+1],axis=0).T).sum()
    return L*32/D['walkingSpeed']
G=(83,58)
for n,parts in dict(misty=[('misty',G,(126,9))],hollow=[('hollow',G,(148,48))],gate=[('gate',G,(7,48.5))],tree=[('tree',G,(80,32))],meadow=[('gate',G,(31,54.9)),('meadow',(31,54.9),(23,75))],waterfall=[('tree',G,(79.6,39)),('waterfall',(79.6,39),(26.5,20))],lake=[('hollow',G,(97,58.6)),('lake',(97,58.6),(151.3,93))]).items():print(n,round(walk(*parts)),'seconds to walk')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:                 # adds the labels
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=W*S,height=H*S));g.goto('file://'+HERE+'/labels.html');g.wait_for_timeout(400);g.screenshot(path=REPO+'/map/valley-map.png');b.close()
os.remove(HERE+'/base.png')
