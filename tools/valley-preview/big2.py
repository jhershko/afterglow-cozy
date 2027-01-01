import numpy as np,os,random
from PIL import Image,ImageDraw,ImageFilter,ImageChops
W,H=1560,1070;import sys;LAMP='lamp-01' if sys.argv[1]=='day' else 'lamp-12';A='/home/claude/afterglow-cozy/art/';g=Image.frombytes('RGBA',(W,H),open('big2.raw','rb').read());glow=Image.new('RGBA',(W,H),(0,0,0,0))
def f(n):
    if 'angled' in n:return '/home/claude/scenery/out/'+n+'.png'
    for d in('valley/','flowers/','village/','village/lamp/','forest/','pond/','faerie-1/','faerie-2/','../../bridges/'):
        if os.path.exists(A+d+n+'.png'):return A+d+n+'.png'
    b='/home/claude/bridges/'+n+'.png';return b if os.path.exists(b) else None
T=[('waterfall-01',250,272),('blossom-tree-great',780,505),('entrance-misty-forest',1190,352),('entrance-firefly-hollow-angled',1356,686),('entrance-royal-lake-angled',1176,1050),('valley-gate-angled',112,634),('cottage-blossom',560,560,),('cottage-acorn',1060,560)]
r=random.Random(5);tr=['tree-blossom-1','tree-mature-1','tree-blossom-1','tree-blossom-forked-1','tree-mature-1']
for x,y in((20,190),(90,150),(30,330),(400,150),(480,190),(390,250),(960,190),(1010,160),(1060,200),(1370,190),(1450,160),(1530,220),(1540,380),(1480,350),(40,800),(30,930),(130,960),(1546,800),(1420,1050),(1530,1010),(560,958)):T.append((r.choice(tr),x,y))
for x,y in((470,470),(930,420),(200,480),(1270,470)):T.append((r.choice(['tree-blossom-young-1','tree-young-1']),x,y))
fl=['tulip-pink','tulip-yellow','tulip-white','daisy-pink','daisy-white','spire-gold','spire-pink','spire-mint','peony-coral','peony-blush','bell-butter','bell-pink','meadow-coral','meadow-gold','meadow-white','meadow-pink']
px=np.asarray(g).astype(int)
def grass(x,y):
    s=px[max(0,y-10):y+6,max(0,x-16):x+16,:3];return ((s[...,1]>s[...,0]+8)&(s[...,1]>s[...,2]+30)).mean()>.97
def scatter(n,x0,y0,x1,y1):
    k=0
    while k<n:
        x,y=r.randint(x0,x1),r.randint(y0,y1)
        if grass(x,y) and not any(abs(x-t[1])<(70 if 'cottage' in t[0] or 'entrance' in t[0] or 'great' in t[0] else 12) and -6<y-t[2]<14 for t in T):T.append((r.choice(fl),x,y))
        k+=1
scatter(150,60,690,330,930);scatter(70,420,600,800,740);scatter(50,950,650,1500,760);scatter(50,420,300,1100,460);scatter(40,900,870,1500,950)
T+=[(LAMP,640,622),(LAMP,940,640),('front',740,606),('her2',800,600),('front',1228,652),('her2',218,606),('front',1138,972)]
T.sort(key=lambda t:t[2]);T+=[('bridge-across-front',322,655),('bridge-updown-front',842,900)];T.sort(key=lambda t:t[2]);d=ImageDraw.Draw(g,'RGBA')
for n,x,y,a in((('bridge-across',322,0,1)),('bridge-updown',842,0,1)):
    p=f(n)
    if p:im=Image.open(p).convert('RGBA');yy={'bridge-across':655,'bridge-updown':900}[n];g.alpha_composite(im,(x-im.width//2,yy-im.height))
for n,x,y in T:
    p=f('front') if n=='front' else A+'faerie-2/front.png' if n=='her2' else f(n)
    if not p:continue
    im=Image.open(p).convert('RGBA');w=min(im.width*.5,150 if 'great' in n else 32 if n.startswith('tree') else 999)
    if 'water' not in n and 'bridge' not in n and 'angled' not in n:
        s=Image.new('RGBA',(W,H));ImageDraw.Draw(s).ellipse((x-w,y-3-w*.24,x+w,y-3+w*.24),fill=(60,30,70,88));g.alpha_composite(s.crop((max(0,int(x-w-2)),max(0,int(y-w)),min(W,int(x+w+2)),min(H,int(y+w)))),(max(0,int(x-w-2)),max(0,int(y-w))))
    def put(dst,i):
        L,Tp=x-i.width//2,y-i.height;c=i.crop((max(0,-L),max(0,-Tp),min(i.width,W-L),min(i.height,H-Tp)));dst.alpha_composite(c,(max(0,L),max(0,Tp)));return c,(max(0,L),max(0,Tp))
    c,at=put(g,im);hole=Image.new('RGBA',c.size,(0,0,0,0));glow.paste(hole,at,c.split()[3]);q=p[:-4]+'-glow.png'
    if os.path.exists(q):put(glow,Image.open(q).convert('RGBA'))
day=np.asarray(g.convert('RGB')).astype(float)
if sys.argv[1]=='day':Image.fromarray((day*np.array([.97,.93,.90])+np.array([6,3,2])).clip(0,255).astype('uint8')).save('big2-day.png')
G=np.asarray(glow).astype(float);gl=G[...,:3]*(G[...,3:]/255);def_b=lambda k:np.asarray(Image.fromarray(gl.astype('uint8')).filter(ImageFilter.GaussianBlur(k))).astype(float)
L=np.array([.43,.28,.52])+def_b(34)/255*3.2+def_b(12)/255*1.2;n=day*np.minimum(L,1.15)+gl*.55+def_b(5)*.55
if sys.argv[1]=='night':Image.fromarray(n.clip(0,255).astype('uint8')).save('big2-night.png')
