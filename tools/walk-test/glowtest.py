# Slide the camera one pixel at a time over still flowers at night. Each flower's brightness should stay put.
import os
from playwright.sync_api import sync_playwright as P
import sys
JS='''()=>{requestAnimationFrame=()=>0;const T=walkTest,c=document.querySelector('#view'),g=c.getContext('2d',{willReadFrequently:true});T.setNow(1);
 T.PEOPLE.forEach(p=>{p.x=40;p.y=740});const out=[];
 for(const[dx,dy]of[[1,0],[0,1],[1,1]]){const S=[];
  for(let k=0;k<32;k++){T.cam.x=200+k*dx;T.cam.y=250+k*dy;T.draw(5);const X=320-k*dx,Y=180-k*dy;S.push(Array.from(g.getImageData(X-260,Y-120,520,240).data))}
  let worst=0,sum=0,n=0,blink=0;for(let i=0;i<S[0].length;i+=4*37){let lo=1e9,hi=0,step=0,prev=null;for(const f of S){const v=(f[i]+f[i+1]+f[i+2])/3;lo=Math.min(lo,v);hi=Math.max(hi,v);if(prev!==null)step=Math.max(step,Math.abs(v-prev));prev=v}worst=Math.max(worst,hi-lo);sum+=hi-lo;n++;if(step>12)blink++}
  out.push({move:[dx,dy],averageFlicker:+(sum/n).toFixed(2),worst:+worst.toFixed(0),shareJumping:+(blink/n*100).toFixed(1)+'%'})}
 return out}'''
PAGE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/prototypes/walk-test.html'
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1366,height=850));g.goto('file://'+PAGE);g.wait_for_function('window.walkTest',timeout=90000)
    for r in g.evaluate(JS):print(r)
    b.close()
