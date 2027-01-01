import os
from playwright.sync_api import sync_playwright as P
PAGE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/prototypes/walk-test.html'
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1366,height=850));L=[]
    g.on('pageerror',lambda e:L.append(str(e)))
    g.goto('file://'+PAGE);g.wait_for_function('window.walkTest',timeout=90000)
    g.evaluate('window.requestAnimationFrame=()=>0')          # stop the page's own clock, then drive it by hand
    g.wait_for_timeout(100)
    # every pose in a picture: her and him, four directions, day and night
    for night in(0,1):
        g.evaluate(f'walkTest.setNow({night})')
        for i,(k,n) in enumerate((('ArrowRight',26),('ArrowDown',40),('ArrowLeft',26),('ArrowUp',26))):
            g.keyboard.down(k);g.evaluate(f'for(let i=0;i<{n};i++)walkTest.step(1/60);walkTest.draw({i+night*5}.3)');g.keyboard.up(k)
            g.locator('#view').screenshot(path=f'/tmp/c{night}{i}.png')
        g.keyboard.press('Space')
    # a long random walk: never inside something solid, never stuck, no errors
    r=g.evaluate('''()=>{let bad=0,far=new Set,jump=0;const ks=['ArrowRight','ArrowDown','ArrowLeft','ArrowUp'],ev=(t,c)=>dispatchEvent(new KeyboardEvent(t,{code:c,key:c,bubbles:true}));let s=7;const R=()=>(s=s*16807%2147483647)/2147483647;const p=walkTest.PEOPLE[0];
      document.querySelector('#her').click();document.querySelector('#view').focus();
      for(let i=0;i<4000;i++){const a=ks[R()*4|0],b=ks[R()*4|0];for(const c of[a,b])document.querySelector('#view').dispatchEvent(new KeyboardEvent('keydown',{code:c,key:c,bubbles:true}));const n=5+R()*70|0;for(let j=0;j<n;j++){const x=p.x,y=p.y;walkTest.step(1/60);if(walkTest.blocked(p.x,p.y))bad++;jump=Math.max(jump,Math.hypot(p.x-x,p.y-y))}for(const c of[a,b])document.querySelector('#view').dispatchEvent(new KeyboardEvent('keyup',{code:c,key:c,bubbles:true}));far.add((p.x/100|0)+','+(p.y/100|0))}
      return{insideSomething:bad,areasVisited:far.size,biggestStep:jump}}''');print(r)
    print('ms to draw',g.evaluate('(()=>{const t=performance.now();for(let i=0;i<100;i++){walkTest.step(1/60);walkTest.draw(i/20);}document.querySelector("#view").getContext("2d").getImageData(0,0,1,1);return (performance.now()-t)/100})()'),'errors',L)
    # narrow window
    g.set_viewport_size(dict(width=720,height=700));g.screenshot(path='/tmp/narrow.png');b.close()
