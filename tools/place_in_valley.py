# Puts new item pictures into the valley, lit like the game, for a day and night look. usage: place.py out.png file:x:y ...
import sys,base64,io
from PIL import Image
from playwright.sync_api import sync_playwright
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
items=[a.split(':') for a in sys.argv[2:]]
s=open('test.html').read();k=" B.people.forEach((p,i)=>{const ph=";assert s.count(k)==1
s=s.replace(k," for(const[im,x,y]of window.ITEMS||[]){a.fillStyle=css(B.T.sh,.4);a.beginPath();a.ellipse(x+X,y-2,im.width*.5,im.width*.13,0,0,7);a.fill();a.drawImage(im,Math.round(x+X-im.width/2),y-im.height);e.globalCompositeOperation='destination-out';e.drawImage(im,Math.round(x+X-im.width/2),y-im.height);e.globalCompositeOperation='source-over'}\n"+k)
open('t6.html','w').write(s)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':820});pg.on('pageerror',lambda e:print('ERR',e));pg.route('https://fonts.g**/**',lambda r:r.abort())
    pg.goto('file:///home/claude/art/t6.html');pg.evaluate("async l=>{window.ITEMS=await Promise.all(l.map(async([u,x,y])=>{const i=new Image();i.src=u;await i.decode();return[i,+x,+y]}))}",[[b64(f),x,y] for f,x,y in items]);pg.wait_for_timeout(2500);o=Image.new('RGB',(1560,1060))
    for r in (0,1):
        if r:pg.keyboard.press('n');pg.wait_for_timeout(4000)
        im=Image.open(io.BytesIO(base64.b64decode(pg.evaluate("document.querySelector('#view').toDataURL()").split(',')[1]))).convert('RGB');z=im.width//640;o.paste(im.crop((130*z,185*z,520*z,317*z)).resize((1560,528),0),(0,532*r))
    o.save(sys.argv[1]);b.close()
