# Puts new item pictures into the valley, lit like the game, for a day and night look. set VIEW=x,y,wide,tall to change the part shown. usage: place.py out.png file:x:y[:glowfile] ...
import sys,base64,io
from PIL import Image
from playwright.sync_api import sync_playwright
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
items=[a.split(':') for a in sys.argv[2:]]
s=open('test.html').read();k=" B.people.forEach((p,i)=>{const ph=";assert s.count(k)==1
s=s.replace(k," for(const[im,x,y,gl]of window.ITEMS||[]){if(im.width>im.height*1.5){const S=im.shade||=(()=>{const c=canvas(im.width,im.height),q=c.getContext('2d');q.drawImage(im,0,0);q.globalCompositeOperation='source-in';q.fillStyle=css(B.T.sh,.42);q.fillRect(0,0,c.width,c.height);return c})();a.drawImage(S,Math.round(x+X-im.width/2)+2,y-im.height+4)}else{a.fillStyle=css(B.T.sh,.4);a.beginPath();a.ellipse(x+X,y-2,im.width*.5,im.width*.13,0,0,7);a.fill()}a.drawImage(im,Math.round(x+X-im.width/2),y-im.height);e.globalCompositeOperation='destination-out';e.drawImage(im,Math.round(x+X-im.width/2),y-im.height);e.globalCompositeOperation='source-over';if(gl)e.drawImage(gl,Math.round(x+X-gl.width/2),y-gl.height)}\n"+k);q="const lamp=rgb(L.fly),fl=[]";assert s.count(q)==1
s=s.replace(q,"for(const[im,x,y,gl]of window.ITEMS||[])if(gl){const K=gl.mean||=(()=>{const c=canvas(gl.width,gl.height),q=c.getContext('2d');q.drawImage(gl,0,0);const d=q.getImageData(0,0,c.width,c.height).data;let r=0,g=0,b=0,n=0,sx=0,sy=0;for(let i=0;i<d.length;i+=4)if(d[i+3]){r+=d[i];g+=d[i+1];b+=d[i+2];n++;sx+=i/4%c.width;sy+=(i/4/c.width)|0}return{c:[r/n,g/n,b/n].map(Math.round).join(),x:sx/n,y:sy/n}})(),u=x+X-gl.width/2+K.x,v=y-gl.height+K.y,G=m.createRadialGradient(u,v,0,u,v,52);G.addColorStop(0,'rgba('+K.c+',.85)');G.addColorStop(.45,'rgba('+K.c+',.38)');G.addColorStop(1,'rgba('+K.c+',0)');m.globalAlpha=n*(.9+.1*Math.sin(t*1.2+x));m.fillStyle=G;m.fillRect(u-52,v-52,104,104)};"+q)
import os as _o
if _o.environ.get('NOHOUSE'):h='add(cottage(L,T),236,214);';assert s.count(h)==1;s=s.replace(h,'')   # take out the stand-in cottage
open('t6.html','w').write(s)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':820});pg.on('pageerror',lambda e:print('ERR',e));pg.route('https://fonts.g**/**',lambda r:r.abort())
    pg.goto('file:///home/claude/art/t6.html');pg.evaluate("async l=>{window.ITEMS=await Promise.all(l.map(async([u,x,y,g])=>{const L=async q=>{const i=new Image();i.src=q;await i.decode();return i};return[await L(u),+x,+y,g?await L(g):null]}))}",[[b64(f[0]),f[1],f[2],b64(f[3]) if len(f)>3 else None] for f in items]);pg.wait_for_timeout(2500);import os;cx,cy,cw,ch=map(int,os.environ.get('VIEW','130,185,390,132').split(','));H=round(1560*ch/cw);o=Image.new('RGB',(1560,H*2+4))
    for r in (0,1):
        if r:pg.keyboard.press('n');pg.wait_for_timeout(4000)
        im=Image.open(io.BytesIO(base64.b64decode(pg.evaluate("document.querySelector('#view').toDataURL()").split(',')[1]))).convert('RGB');z=im.width//640;o.paste(im.crop((cx*z,cy*z,(cx+cw)*z,(cy+ch)*z)).resize((1560,H),0),(0,(H+4)*r))
    o.save(sys.argv[1]);b.close()
