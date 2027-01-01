"""Builds the walk test page from the old test page's drawing code, the finished art and the wing rig."""
import re,base64,json,os,sys
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/';S=open(R+'prototypes/faerie-test.html').read()
RIG=R+'game/faerie-rig'
uri=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
s=S[S.index('/* ---------- 2. Small helpers'):S.index('/* ---------- 7. The page around')]
petal=re.search(r"petal:(\{name:'Petalstorm'.*?\n? ?\})\n\};",S[S.index('const LOOKS={'):],re.S).group(1)
def sub(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# the old drawn-by-code cottage and faeries are not needed any more
s=s[:s.index('function cottage(L,T)')]+s[s.index('function lamp(L,T)'):]
s=s[:s.index('function faerie(L,T,who')]+s[s.index('const PATH='):]
s=re.sub(r"const PATH=.*?\n","const PATH=[[420,760],[400,640],[352,540],[330,440],[322,320],[282,262],[240,232],[236,205]],PATH2=[[322,300],[390,278],[460,290],[540,350],[640,410],[780,440],[960,430]];\n",s,1)
s=re.sub(r"const PEOPLE=.*?\n","",s,1)
sub("||PEOPLE.some(p=>Math.abs(x-p[1])<52&&y>p[2]-52&&y<p[2]+34)","")
sub("built[key]={L,T","built[key]={stand,L,T")
sub("i<5200","i<18000")
sub("for(let i=0;i<120;i++){const P=i%3","for(let i=0;i<300;i++){const P=i%3")
sub("i<26;i++){const x=i*30","i<36;i++){const x=i*30");sub("i<20;i++)T.foliage(back,i*40","i<27;i++)T.foliage(back,i*40")
sub("[690,176,40,120,2]]","[690,176,40,120,2],[812,158,32,112,7],[930,170,36,116,4]]")
sub("add(cottage(L,T),236,214)","add(fromImages(IM.cottage,IM.cottageGlow),236,214)")
sub("add(lamp(L,T),500,262,14);","add(lamp(L,T),500,262,14);add(lamp(L,T),372,470,14);lights.push([389,420,74,L.lamp,.95]);")
sub("i<40;i++)clump(rnd()*W,128+rnd()*220","i<95;i++)clump(rnd()*W,128+rnd()*(H-140)")
sub("[340,186]]","[340,186],[250,420],[470,470],[700,520],[860,350],[600,600],[170,600],[900,620],[820,250]]")
a=s.index("stand.sort((a,b)=>a[0]-b[0])");b=s.index(" const[ba,be]=back.canvases()")
s=s[:a]+"""stand.sort((a,b)=>a[0]-b[0]);
 // Keep every standing thing as its own picture too, so a faerie can walk behind it or in front of it.
 const cover=new Uint8Array(W*H);
 for(const q of stand){const[y,o,x,top]=q;back.stamp(o,x,top);q.pic=o.canvases();q.w=o.w;q.h=o.h;for(let j=0;j<o.h;j++)for(let i=0;i<o.w;i++)if(o.a[(j*o.w+i)*4+3]){const X=Math.round(x)+i,Y=Math.round(top)+j;if(X>=0&&Y>=0&&X<W&&Y<H)cover[Y*W+X]=1}}
 for(let i=water.length-2;i>=0;i-=2)if(cover[water[i+1]*W+water[i]])water.splice(i,2);
"""+s[b:]
sub(",[fa,fe]=front.canvases()","");sub(",front=new Sprite(W,H)","")
s=re.sub(r",people:PEOPLE\.map\(.*?\)\)\};","};",s,1);sub("ba,be,fa,fe,pool","ba,be,pool")
sub("length:key==='petal'?70:34","length:150");sub("length:30},()=>[60+fl()*(W-100),110+fl()*220","length:80},()=>[40+fl()*(W-80),120+fl()*(H-150)")
# drawing: a camera that follows, and faeries from the rig
s=s.replace("small=canvas(80,45)","small=canvas(80,45)")
sub("canvas(VW,H),E=canvas(VW,H),M=canvas(VW,H)","canvas(VW,VH),E=canvas(VW,VH),M=canvas(VW,VH)")
i=s.index("function frame(out,B,n,t){");head,f=s[:i],s[i:]
f=f.replace("X=-L.cam,","X=-Math.round(cam.x),YY=-Math.round(cam.y),")
f=f.replace("clearRect(0,0,VW,H)","clearRect(0,0,VW,VH)").replace("fillRect(0,0,VW,H)","fillRect(0,0,VW,VH)").replace("drawImage(small,0,0,VW,H)","drawImage(small,0,0,VW,VH)").replace("drawImage(A,0,0,VW,H,","drawImage(A,0,0,VW,VH,")
for k in('B.ba','B.be','B.dap','B.pool'):f=f.replace(f"drawImage({k},X,0)",f"drawImage({k},X,YY)")
f=f.replace("a.fillRect(x+X,y,1,1)","a.fillRect(x+X,y+YY,1,1)").replace("const x=B.water[i],y=B.water[i+1],v","const x=B.water[i],y=B.water[i+1];if(x+X<0||y+YY<0||x+X>=VW||y+YY>=VH)continue;const v")
a=f.index(" B.people.forEach((p,i)=>{const ph");b=f.index(" // the light map")
f=f[:a]+""" // faeries, farthest first. After each one, redraw whatever stands nearer than it, only inside the faerie's own area.
 for(const p of[...PEOPLE].sort((q,r)=>q.y-r.y)){const x=p.x+X,y=p.y+YY,lift=p.actor.lift||0;
  a.fillStyle=css(B.T.sh,.42);a.beginPath();a.ellipse(Math.round(x),Math.round(y),13-lift*.5,4.2,0,0,7);a.fill();
  p.actor.draw(a,e,x,y);
  const bx=Math.round(x)-58,by=Math.round(y)-92;
  for(const c of[a,e]){c.save();c.beginPath();c.rect(bx,by,116,100);c.clip()}
  for(const q of B.stand){if(q[0]<=p.y)continue;const sx=Math.round(q[2])+X,sy=Math.round(q[3])+YY;if(sx>bx+116||sx+q.w<bx||sy>by+100||sy+q.h<by)continue;
   a.drawImage(q.pic[0],sx,sy);e.globalCompositeOperation='destination-out';e.drawImage(q.pic[0],sx,sy);e.globalCompositeOperation='source-over';e.drawImage(q.pic[1],sx,sy)}
  for(const c of[a,e])c.restore()}
"""+f[b:]
f=f.replace("B.people.forEach((p,i)=>{const x=p.x+X,y=p.y-34","PEOPLE.forEach((p,i)=>{const x=p.x+X,y=p.y-34+YY")
f=f.replace("y=fy+Math.cos","y=fy+YY+Math.cos").replace("+H*50)%H)","+H*50)%H+YY)")
f=f.replace("if(n>.05)for(const[fx","if(n>.05)for(const[fx")
f=re.sub(r"\n if\(L\.mist\).*?\n","\n",f,1)
# Bloom: the blurred copy of the glowing parts is made on a grid fixed to the ground, and shrunk by halves so no bright pixel is skipped.
# The old way sampled a few pixels from a grid fixed to the screen, so glows blinked and lagged as the camera moved.
a=f.index(" reset(sm);sm.clearRect");b=f.index("a.imageSmoothingEnabled=false;",a)+len("a.imageSmoothingEnabled=false;")
f=f[:a]+""" const gx=((X%8)+8)%8-8,gy=((YY%8)+8)%8-8;
 HALF.forEach(([c,x],i)=>{x.clearRect(0,0,c.width,c.height);if(i)x.drawImage(HALF[i-1][0],0,0,c.width,c.height);else x.drawImage(E,-gx/2,-gy/2,VW/2,VH/2)});
 a.imageSmoothingEnabled=true;a.globalAlpha=n*.7;a.drawImage(HALF[2][0],gx,gy,VW+16,VH+16);a.imageSmoothingEnabled=false;"""+f[b:]
head=head.rstrip()+"\nconst HALF=[2,4,8].map(k=>{const c=canvas((VW+16)/k,(VH+16)/k),x=c.getContext('2d');x.imageSmoothingEnabled=true;return[c,x]});   // three smaller copies used for the soft glow\n"
# Sunrays: stay over the same patch of ground instead of sliding along with the camera.
o="const x=-150+i*104+((i*53)%37),"
assert o in f
f=f.replace(o,"const x=(((-150+i*104+((i*53)%37)+X-L.slant*YY)%1040)+1040+300)%1040-300,")
assert 'B.people' not in f and 'B.fa' not in f
s=head+f
data=json.load(open(RIG+'.json'))
art={}
V=('front','side','back')
for who,n in(('her',1),('him',2)):
    for v in V:
        C=v.capitalize();art[f'{who}.{v}']=uri(f'{R}art/faerie-{n}/{v}.png');art[f'{who}.walk{C}']=uri(f'{R}art/faerie-{n}/walk/{v}.png');art[f'{who}.wings{C}']=uri(f'{R}art/faerie-{n}/wings/{v}.png');art[f'{who}.trail{C}']=uri(f'{R}art/faerie-{n}/wings/trail-{v}.png')
art['cottage']=uri(R+'art/village/cottage-blossom.png');art['cottageGlow']=uri(R+'art/village/cottage-blossom-glow.png')
T=open(os.path.dirname(os.path.abspath(__file__))+'/page.html').read()
for k,v in(('/*SCENE*/',s),('/*LOOK*/',petal),('/*RIGJS*/',open(RIG+'.js').read()),('/*RIGDATA*/',json.dumps(data)),('/*ART*/',json.dumps(art,indent=0))):T=T.replace(k,v)
open(R+'prototypes/walk-test.html','w').write(T);print('built',len(T))
