"""Walks the valley the way a player would and reports problems. Run from anywhere: python3 tools/valley-test/check.py"""
import subprocess,time,os,json
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv=subprocess.Popen(['python3','-m','http.server','8124','--directory',R],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.6)
SETUP='''()=>{const A=afterglow,w=A.world,C=8,gw=A.land.width/C,gh=A.land.height/C,V=A.valley;
 const free=(i,j)=>!w.blocked((i+.5)*C,(j+.5)*C),roomy=(i,j)=>free(i,j)&&free(i-1,j)&&free(i+1,j)&&free(i,j-1)&&free(i,j+1);
 const from=new Int32Array(gw*gh).fill(-1),s=[Math.floor(V.start[0]*32/C),Math.floor(V.start[1]*32/C)],q=[s[1]*gw+s[0]];from[q[0]]=q[0];
 for(let h=0;h<q.length;h++){const k=q[h],i=k%gw,j=k/gw|0;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const I=i+a,J=j+b,K=J*gw+I;if(I<0||J<0||I>=gw||J>=gh||from[K]>=0||!free(I,J))continue;from[K]=k;q.push(K)}}
 window.T={from,q,gw,gh,C,free};
 let open=0;for(let j=0;j<gh;j++)for(let i=0;i<gw;i++)if(free(i,j))open++;
 // a second search that keeps a little away from walls, for the walking test
 const near=new Int32Array(gw*gh).fill(-1),q2=[q[0]];near[q[0]]=q[0];for(let h=0;h<q2.length;h++){const k=q2[h],i=k%gw,j=k/gw|0;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const I=i+a,J=j+b,K=J*gw+I;if(near[K]>=0||!roomy(I,J))continue;near[K]=k;q2.push(K)}}
 Object.assign(window.T,{near,q2});
 return{reached:q.length,open,share:+(q.length/gw/gh).toFixed(3)}}'''
# follow the shortest way to a place by holding the same keys a person would
GO='''async([x,y,px,py])=>{const A=afterglow,{near:from,gw,C}=T;let best=-1,bd=1e9;for(const k of T.q2){const d=Math.hypot((k%gw+.5)*C-x,((k/gw|0)+.5)*C-y);if(d<bd){bd=d;best=k}}
 const way=[];for(let k=best;from[k]!==k;k=from[k])way.push(k);way.reverse();A.me.x=A.valley.start[0]*32;A.me.y=A.valley.start[1]*32;let n=0,stuck=0,seconds=0;
 const key=(c,on)=>dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code:c,bubbles:true})),all=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'];
 while(n<way.length&&stuck<240&&!A.trip){const X=(way[n]%gw+.5)*C-A.me.x,Y=((way[n]/gw|0)+.5)*C-A.me.y;if(Math.hypot(X,Y)<7){n++;stuck=0;continue}
  for(const c of all)key(c,false);if(X<-3)key(all[0],true);if(X>3)key(all[1],true);if(Y<-3)key(all[2],true);if(Y>3)key(all[3],true);A.step(1/60);seconds+=1/60;stuck++}
 for(const c of all)key(c,false);const at=n>=way.length;if(px||py){key(px>.3?all[1]:px<-.3?all[0]:'',true);key(py>.3?all[3]:py<-.3?all[2]:'',true);for(let i=0;i<60&&!A.trip;i++){A.step(1/60);seconds+=1/60}for(const c of all)key(c,false)}
 return{closest:Math.round(bd),arrived:at,through:A.trip?A.trip.door.name:null,seconds:Math.round(seconds),tile:[+(A.me.x/32).toFixed(1),+(A.me.y/32).toFixed(1)]}}'''
subprocess.run(['python3',R+'/tools/stamp.py','--check'])
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=960,height=540));errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    g.goto('http://localhost:8124/');g.wait_for_selector('#loading',state='detached',timeout=90000)
    g.evaluate("window.requestAnimationFrame=()=>0");g.wait_for_timeout(200)          # the test moves time itself
    print('open ground',g.evaluate(SETUP))
    V=json.load(open(R+'/map/valley.json'))
    for n,(x,y) in V['places'].items():print(n,g.evaluate(GO,[x*32,y*32]))
    for n in('entrance-misty-forest','entrance-firefly-hollow-angled','entrance-royal-lake-angled'):
        r=g.evaluate('''async n=>{const t=afterglow.world.named[n],[[a,b],[c,d]]=t.line,w=t.info.enter.walkIn;return[(a+c)/2-w[0]*24,(b+d)/2-w[1]*24,...w]}''',n)
        print(n,g.evaluate(GO,r))
        print('   came back',g.evaluate('''()=>{const A=afterglow;let low=1,n=0;while(A.trip&&n<900){A.step(1/60);low=Math.min(low,A.me.alpha);n++}return{done:!A.trip,seconds:+(n/60).toFixed(1),faded:low===0,free:!A.world.blocked(A.me.x,A.me.y),tile:[+(A.me.x/32).toFixed(1),+(A.me.y/32).toFixed(1)],again:!!A.world.doorway(A.me.x,A.me.y,1,1)}}'''))
    print('gate shut',g.evaluate('''()=>{const A=afterglow,t=A.world.named['valley-gate-angled'];let n=0;for(const k of T.q){const x=(k%T.gw+.5)*8,y=((k/T.gw|0)+.5)*8;if(x>t.left&&x<t.left+t.w&&y>t.top&&y<t.y){const[[a,b],[c,d]]=t.line,l=b+(d-b)*Math.max(0,Math.min(1,(x-a)/(c-a)));if(y<l-14)n++}}return n+' reachable spots behind it'}'''))
    # wander with random keys at a high speed: never inside something, never stuck for good
    print('wander',g.evaluate('''()=>{const A=afterglow;let s=3;const r=()=>(s=(s*16807)%2147483647)/2147483647;const all=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'],key=(c,on)=>dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code:c}));A.settings.walkingSpeed=300;let inside=0,trips=0,was=null,trapped=0;
      for(let n=0;n<1500;n++){const k=T.q[Math.floor(r()*T.q.length)];if(n%5===0&&!A.trip){A.me.x=(k%T.gw+.5)*8;A.me.y=((k/T.gw|0)+.5)*8}for(const c of all)key(c,r()<.4);for(let i=0;i<90;i++){A.step(1/40);if(A.trip&&!was)trips++;was=A.trip;if(!A.trip&&A.world.blocked(A.me.x,A.me.y))inside++}
       if(!A.trip){const{x,y}=A.me;let ok=0;for(const[a,b]of[[3,0],[-3,0],[0,3],[0,-3]])if(!A.world.blocked(x+a,y+b))ok++;if(!ok)trapped++}}
      for(const c of all)key(c,false);A.settings.walkingSpeed=110;return{inside,trips,trapped}}'''))
    # where would a faerie be completely hidden? (not counting the great tree, which fades)
    print('hidden',g.evaluate('''()=>{const A=afterglow,w=A.world,al=new Map(),alpha=t=>{const n=t.name;if(!al.has(n)){const c=document.createElement('canvas');c.width=t.w;c.height=t.h;const g=c.getContext('2d');g.drawImage(t.pic,0,0);al.set(n,g.getImageData(0,0,t.w,t.h).data)}return al.get(n)};const bad={};let count=0,worst=[];
      for(let q=0;q<T.q.length;q+=5){const k=T.q[q],x=(k%T.gw+.5)*8,y=((k/T.gw|0)+.5)*8,L=w.onScreen(x-60,y-70,120,90),at=w.place(L,x,y);let hit=0,n=0;const by={};for(let b=-50;b<=-4;b+=6)for(let a=-9;a<=9;a+=6){n++;for(let i=at;i<L.length;i++){const t=L[i];if(t.fadePen)continue;const px=Math.round(x+a-t.left),py=Math.round(y+b-t.top);if(px>=0&&py>=0&&px<t.w&&py<t.h&&alpha(t)[(py*t.w+px)*4+3]>128){hit++;by[t.name]=1;break}}}
       if(hit/n>.9){count++;for(const m in by)bad[m]=(bad[m]||0)+1;if(worst.length<400)worst.push([x/32|0,y/32|0])}}
      return{share:+(count/(T.q.length/5)).toFixed(4),bad,some:worst.filter((_,i)=>i%25===0)}}'''))
    for z in(960,1600):
        print('zoom',z,'ms to work out one picture',g.evaluate('''async z=>{const A=afterglow;A.settings.zoom=z;const out={};for(const[n,x,y]of[['green',83,58],['meadow',24,74],['lake',140,94]]){A.me.x=x*32;A.me.y=y*32;A.step(.02);A.step(.02);const t=performance.now();for(let i=0;i<30;i++){A.step(1/60);A.draw()}out[n]=+((performance.now()-t)/30).toFixed(1)}return out}''',z))
    print('day and night',g.evaluate('''()=>{const A=afterglow,D=A.day,T=D.T;D.paused=false;D.fast=false;let jump=0,was=null;for(let s=0;s<=D.length*60;s++){D.set(s/60);const c=A.light.color(D.night,D.deep);if(was)jump=Math.max(jump,...c.map((v,i)=>Math.abs(v-was[i])/255));was=c}
      const at=m=>{D.set(m);return D.part+' '+D.night.toFixed(2)+' '+D.deep.toFixed(2)},r={start:at(T.startAtMinute),noon:at(T.dayMinutes/2),dusk:at(T.dayMinutes-T.duskMinutes/2),midnight:at(T.dayMinutes+2),deepNight:at(D.length-T.deepNightMinutesBeforeEnd/2),dawn:at(D.length-T.dawnMinutes/2),biggestLightJumpInASecond:+jump.toFixed(3)};
      D.set(1);for(let i=0;i<600;i++)A.step(1/60);r.tenSecondsMoved=+((D.minute-1)*60).toFixed(1);D.paused=true;for(let i=0;i<60;i++)A.step(1/60);r.pausedMoved=+((D.minute-1)*60-r.tenSecondsMoved).toFixed(1);D.paused=false;return r}'''))
    # Glow: the kept pieces must match drawing everything fresh, and the glow on the ground must not change as the camera moves
    print('glow',g.evaluate('''()=>{const A=afterglow,G=A.glow,W=A.world,w=980,h=552,page=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true})};A.day.set(18);G.openLamps(A.day);let wrong=0;
      for(const[x,y]of[[300,2100],[2200,1400],[3700,200],[2000,700],[4300,1200],[4100,2800]]){const g=page(),o=page(),list=W.onScreen(x,y,w,h);for(const t of list)G.stamp(g,t,x,y,0);G.draw(o,x,y,w,h,1,0,list,[]);const a=g.getImageData(0,0,w,h).data,b=G.pen.getImageData(0,0,w,h).data;for(let i=3;i<a.length;i+=4)if(Math.abs(a[i]-b[i])>24)wrong++}
      const c=page(),moon=A.light.L.moonlightStrength;A.light.L.moonlightStrength=0;let strobe=0,base=null,low=255,high=0;
      for(let k=0;k<24;k++){const x=300+k,y=2100+(k>>1);c.fillStyle='#8abb48';c.fillRect(0,0,w,h);const list=W.onScreen(x,y,w,h);A.light.draw(c,x,y,w,h,1,1,(g,a,b,p,q)=>G.light(g,a,b,p,q,1,0,[]));G.draw(c,x,y,w,h,1,0,list,[]);const d=c.getImageData(500-k,250-(k>>1),300,200).data;if(!base){base=d;for(let i=0;i<d.length;i+=4){low=Math.min(low,d[i]);high=Math.max(high,d[i])}}else for(let i=0;i<d.length;i++)strobe=Math.max(strobe,Math.abs(d[i]-base[i]))}
      A.light.L.moonlightStrength=moon;const lamps=m=>{A.day.set(m);G.openLamps(A.day);return W.lamps.map(t=>t.open).reduce((a,b)=>a+b)/W.lamps.length};
      return{wrongPixels:wrong,strobe,groundFrom:low,groundTo:high,lampsOpenNoon:lamps(5),atDusk:+lamps(14.78).toFixed(2),atNight:lamps(18),atDawn:+lamps(21.78).toFixed(2),atEnd:lamps(21.99)}}'''))
    # Tree dots: a full turn takes 4 seconds, half getting brighter; only mature trees have them; every dot sits on a leaf
    print('tree dots',g.evaluate('''()=>{const A=afterglow,G=A.glow,W=A.world,w=300,h=300,c=document.createElement('canvas');c.width=w;c.height=h;const p=c.getContext('2d',{willReadFrequently:true}),t=W.onScreen(0,0,5120,3392).find(t=>G.S.treeLights.leavesDownTo[t.name]&&G.dotsOn(t).length>5),x=t.left-60,y=t.top-60,sum=s=>{p.clearRect(0,0,w,h);p.fillStyle='#000';p.fillRect(0,0,w,h);G.drawDots(p,x,y,w,h,1,s,[t]);return p.getImageData(0,0,w,h).data.reduce((a,b)=>a+b)-w*h*255};
      const v=[];for(let s=0;s<8;s+=.05)v.push(sum(s));let up=0,down=0;for(let i=1;i<=80;i++)v[i]>v[i-1]?up++:down++;let repeat=0;for(let i=0;i<80;i++)repeat=Math.max(repeat,Math.abs(v[i]-v[i+80]));
      const young=W.onScreen(0,0,5120,3392).filter(t=>t.dots&&/young/.test(t.name)).length;
      const trees=W.onScreen(0,0,5120,3392).filter(t=>G.S.treeLights.leavesDownTo[t.name]);return{secondsBrighter:+(up*.05).toFixed(1),secondsDimmer:+(down*.05).toFixed(1),repeatError:repeat,dimmest:Math.min(...v),brightest:Math.max(...v),youngTreesWithDots:young,trees:trees.length,mostDots:Math.max(...trees.map(t=>G.dotsOn(t).length))}}'''))
    print('page errors',errs);b.close()
srv.kill()
