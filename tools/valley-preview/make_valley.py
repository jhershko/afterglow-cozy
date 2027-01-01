"""Builds the valley preview page from finished art only. Things and their places are in scene.json.
usage: make_valley.py [shot.png]  (with a name, also takes day and night pictures)"""
import json,base64,re,sys,os
A='/home/claude/afterglow-cozy/art/';ALT=['/home/claude/ground/out/','/home/claude/flowers/','/home/claude/lamps/']
def find(n):
    for p in [A+'flowers/',A+'village/',A+'village/lamp-options/',A+'pond/',A+'valley/',A+'forest/',A+'ground/']+ALT:
        if os.path.exists(p+n+'.png'):return p+n+'.png'
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
S=json.load(open('scene.json'));art={}
for n in {i[0] for i in S['things']}|{'lamp-bellflower','lamp-firefly-jar','lamp-blossom-bud'}:
    f=find(n)
    if not f:print('missing',n);continue
    art[n]=[b64(f),b64(find(n+'-glow')) if find(n+'-glow') else None]
s=open('/home/claude/art/test.html').read()
def cut(a,b,new):
    global s
    assert s.count(a)==1 and s.count(b)>=1,(a,s.count(a));i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
cut(" // grass tufts and path stones"," const[ba,be]=back.canvases()",""" for(let i=0;i<16;i++){const x=i*50+rnd()*20,y=6+Math.abs(x-350)/350*-6+rnd()*14;T.foliage(front,x,y,38,20+rnd()*12,L.leaf,rnd,{clusters:7,second:L.leaf2,mixin:.2,lift:-.2})}
 for(const l of SCENE.lights)lights.push(l);
""")
s=s.replace("const[ba,be]=back.canvases(),[fa,fe]=front.canvases();","""const[ba,be]=back.canvases(),[fa,fe]=front.canvases();
 // the real ground, over the distant trees
 const GP=AfterglowGround.painter(GROUND),top=x=>108+noise(x/14,3)*9,path=(x,y)=>Math.min(segD(x,y,SCENE.path1)-17,segD(x,y,SCENE.path2)-13),P=SCENE.pond,pond=(x,y)=>(Math.hypot((x-P[0])/P[2],(y-P[1])/P[3])-1)*P[3]+(noise(x/34,y/24)-.5)*16;
 const gr=GP.paint(0,100,W,H-100,{path,water:pond}),gi=new ImageData(gr.data,W,H-100);for(let y=0;y<24;y++)for(let x=0;x<W;x++)if(y+100<top(x))gi.data[(y*W+x)*4+3]=0;
 const gc=canvas(W,H);gc.getContext('2d').putImageData(gi,0,100);const bx=ba.getContext('2d');bx.drawImage(gc,0,0);be.getContext('2d').clearRect(0,0,W,H);
 const PX=P[0]-P[2]-26,PY=P[1]-P[3]-20,PW=P[2]*2+52,PH=P[3]*2+40,wet=new Uint8Array(PW*PH);for(let y=0;y<PH;y++)for(let x=0;x<PW;x++)wet[y*PW+x]=gr.wet[(y+PY-100)*W+x+PX]||0;
 const waves=Array.from({length:24},(_,k)=>{const c=canvas(PW,PH),d=new Uint8ClampedArray(PW*PH*4);GP.ripple(PX,PY,PW,PH,wet,pond,k/24,d);c.getContext('2d').putImageData(new ImageData(d,PW,PH),0,0);return c});waves.at=[PX,PY];""")
s=s.replace("return built[key]={L,T,","return built[key]={waves,L,T,")
cut("const w=B.T.ramp(L.water),wc=","B.people.forEach((p,i)=>{const ph=","a.drawImage(B.waves[((t/3.6%1)*24)|0],B.waves.at[0]+X,B.waves.at[1]);\n THINGS(0,300);\n ")
# things: shadow, picture, glow
i=s.index("B.people.forEach((p,i)=>{const ph=");h=s.index("function frame(out,B,n,t){")
k=s.index("for(const c of[a,e,m]){reset(c);c.clearRect(0,0,VW,H)}",h)
s=s[:k]+"""const THINGS=(lo,hi)=>{for(const[nm,x,y,o]of SCENE.things)if(y>=lo&&y<hi&&PICS[nm]){const[im,gl]=PICS[nm],px=Math.round(x+X-im.width/2),py=y-im.height;
  if(!o){if(im.width>im.height*1.5){const Q=im.shade||=(()=>{const c=canvas(im.width,im.height),q=c.getContext('2d');q.drawImage(im,0,0);q.globalCompositeOperation='source-in';q.fillStyle=css(B.T.sh,.42);q.fillRect(0,0,c.width,c.height);return c})();a.drawImage(Q,px+2,py+4)}else{const r=Math.min(im.width*.5,nm.startsWith('tree')?30:nm.startsWith('lamp')?9:99);a.fillStyle=css(B.T.sh,.4);a.beginPath();a.ellipse(x+X+1,y-2,r,Math.max(2,r*.27),0,0,7);a.fill()}}
  a.drawImage(im,px,py);e.globalCompositeOperation='destination-out';e.drawImage(im,px,py);e.globalCompositeOperation='source-over';if(gl)e.drawImage(gl,px,py)}};
 """+s[k:]
q="const lamp=rgb(L.fly),fl=[]";assert s.count(q)==1
s=s.replace(q,"for(const[nm,x,y]of SCENE.things)if(PICS[nm]&&PICS[nm][1]){const gl=PICS[nm][1],K=gl.mean||=(()=>{const c=canvas(gl.width,gl.height),q=c.getContext('2d');q.drawImage(gl,0,0);const d=q.getImageData(0,0,c.width,c.height).data;let r=0,g=0,b=0,n=0,sx=0,sy=0;for(let i=0;i<d.length;i+=4)if(d[i+3]){r+=d[i];g+=d[i+1];b+=d[i+2];n++;sx+=i/4%c.width;sy+=(i/4/c.width)|0}return{c:[r/n,g/n,b/n].map(Math.round).join(),x:sx/n,y:sy/n}})(),big=nm.startsWith('cottage')||nm.startsWith('lamp'),R=big?64:nm.startsWith('water')?30:34,u=x+X-gl.width/2+K.x,v=y-gl.height+K.y,G=m.createRadialGradient(u,v,0,u,v,R),f=big?1:.62;G.addColorStop(0,'rgba('+K.c+','+.8*f+')');G.addColorStop(.45,'rgba('+K.c+','+.34*f+')');G.addColorStop(1,'rgba('+K.c+',0)');m.globalAlpha=n*(.92+.08*Math.sin(t*1.2+x));m.fillStyle=G;m.fillRect(u-R,v-R,R*2,R*2)};"+q)
# draw nearer things after the people
j=s.index("B.people.forEach((p,i)=>{const ph=");d=0;p=s.index("{",j);d=1;p+=1
while d:
    d+={'{':1,'}':-1}.get(s[p],0);p+=1
p=s.index(")",p)+1;s=s[:p]+";THINGS(300,999);"+s[p:].lstrip(';')
s=s.replace("<script>\n{","<script>"+open('/home/claude/ground/ground.js').read().replace("</","<\\/")+"</script>\n<script>const GROUND="+json.dumps(json.load(open('/home/claude/ground/ground.json')))+";const SCENE="+json.dumps(S)+";const PICS="+json.dumps(art)+";</script>\n<script>\n(async()=>{for(const k in PICS)PICS[k]=await Promise.all(PICS[k].map(async u=>{if(!u)return null;const i=new Image();i.src=u;await i.decode();return i}));\n{",1)
e=s.rindex("</script>");s=s[:e]+"})();\n"+s[e:]

s=s.replace('<title>Afterglow faerie test</title>','<title>Afterglow valley</title>').replace('A test of the two hand drawn player faeries in the Afterglow valley, a cozy pixel art game. They flutter and blink in a flowering scene, turn to face any of four directions with the arrow keys, and can be seen by day or night, with large close ups.','The Afterglow valley made only from finished art: cottage, trees, flowers, grass, paths and a pond with moving water. Shows day and night, and three lamp post designs to choose from.')
a=s.index('  <h2>Her shoes</h2>');b=s.index('</main>',a);s=s[:a]+s[s.index('  <section id="shoes">',a):b].replace('<section id="shoes">','<section id="shoes" hidden>').replace('<section id="close">','<section id="close" hidden>')+s[b:]
s=s.replace('<p id="hint">Arrow keys turn them. N switches day and night.</p>','<div id="lamps" role="group" aria-label="Lamp post"><span>Lamp post</span><button data-l="lamp-bellflower">A Bellflower</button><button data-l="lamp-firefly-jar">B Firefly jar</button><button data-l="lamp-blossom-bud">C Blossom bud</button></div>\n  <p id="hint">Arrow keys turn the faeries. N switches day and night.</p>')
s=s.replace('</style>','[hidden]{display:none!important}#lamps{display:flex;flex-wrap:wrap;gap:4px 22px;align-items:center;padding-top:10px}#lamps span{font:400 26px/1.2 var(--title)}#lamps button{min-height:44px;border-bottom:3px solid transparent}#lamps button[aria-pressed=true]{border-color:var(--key)}</style>',1)
k="addEventListener('resize',fit);fit();";assert s.count(k)==1
s=s.replace(k,k+"\nconst lampTo=n=>{for(const q of SCENE.things)if(q[0].startsWith('lamp'))q[0]=n;document.querySelectorAll('#lamps button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===n));if(still)frame(view,build(look),now,3)};document.querySelectorAll('#lamps button').forEach(b=>b.onclick=()=>lampTo(b.dataset.l));lampTo('lamp-firefly-jar');")
open('valley.html','w').write(s);print('page',len(s)//1024,'KB')
if len(sys.argv)>1:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    with sync_playwright() as pw:
        b=pw.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':820});pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' else None);pg.route('https://fonts.g**/**',lambda r:r.abort())
        pg.goto('file:///home/claude/valley/valley.html');pg.wait_for_timeout(5000);o=None
        for r in(0,1):
            if r:pg.keyboard.press('n');pg.wait_for_timeout(4000)
            im=Image.open(io.BytesIO(base64.b64decode(pg.evaluate("document.querySelector('#view').toDataURL()").split(',')[1]))).convert('RGB');o=o or Image.new('RGB',(im.width,im.height*2+6));o.paste(im,(0,(im.height+6)*r))
        o.save(sys.argv[1]);print(o.size);b.close()
