/* Afterglow ground painter. Draws grass, dirt paths and water for any piece of the map, one game pixel at a time.
   You give it two "how far am I from the edge" functions in game pixels (below zero means inside):
     path(x,y) and water(x,y).  tiles() makes them from a tile map, so paths and rivers get soft, natural curves.
   The same spot always comes out the same, so the map can be drawn in pieces that line up.
   Colors and amounts live in ground.json. */
(function(root){
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const hash=(x,y,s=0)=>{let n=Math.imul(x|0,374761393)+Math.imul(y|0,668265263)+Math.imul(s,974634721)|0;n=Math.imul(n^n>>>13,1274126177);n=Math.imul(n^n>>>15,2246822519);return((n^n>>>16)>>>0)/4294967296};
const sm=t=>t*t*(3-2*t);
const noise=(x,y,s=0)=>{const a=Math.floor(x),b=Math.floor(y),u=sm(x-a),v=sm(y-b);return(hash(a,b,s)*(1-u)+hash(a+1,b,s)*u)*(1-v)+(hash(a,b+1,s)*(1-u)+hash(a+1,b+1,s)*u)*v};
const cl=(v,a,b)=>v<a?a:v>b?b:v;
const TUFTS=[["l.l","lml",".m."],["l...l","l.l.m","mllmm",".mmd."],["..l..","l.l.l","mlmlm",".mmd."],["l","m","d"],[".l","lm","md"],["l..l","mllm",".md."]];
function painter(C){
 const G=C.grass.map(hex),P=C.path.map(hex),S=C.stone.map(hex),W=C.water.map(hex),B=C.bank.map(hex),none=()=>1e3;
 const tone=(x,y)=>{const n=noise(x/74,y/48,1)*.62+noise(x/23,y/15,2)*.28+noise(x/7,y/5,3)*.10;return n>.57?3:n<.40?1:2};
 const rough=(D,a,s)=>(x,y)=>{const d=D(x,y);return d>40||d<-60?d:d+(noise(x/9,y/7,s)-.5)*a+(noise(x/3.1,y/2.6,s+1)-.5)*a*.42};
 return{
 /* still ground. returns {data: RGBA bytes, wet: 1 where water shows} */
 paint(x0,y0,w,h,o={}){
  const L=C.looks&&C.looks[C.look];
  const pd=rough(o.path||none,5.5,11),wd=rough(o.water||none,5,21),M=26,q=new Uint8ClampedArray(w*h*4),wet=new Uint8Array(w*h);
  const put=(x,y,c)=>{x-=x0;y-=y0;if(x<0||y<0||x>=w||y>=h)return;const i=(y*w+x)*4;q[i]=c[0];q[i+1]=c[1];q[i+2]=c[2];q[i+3]=255};
  const each=(cw,ch,s,f)=>{for(let j=Math.floor((y0-M)/ch);j<=(y0+h+M)/ch;j++)for(let i=Math.floor((x0-M)/cw);i<=(x0+w+M)/cw;i++)f(Math.floor((i+hash(i,j,s))*cw),Math.floor((j+hash(i,j,s+1))*ch),k=>hash(i,j,s+2+k))};
  const tuft=(x,y,t,k)=>{const m=TUFTS[Math.floor(k*TUFTS.length)];for(let j=0;j<m.length;j++)for(let i=0;i<m[j].length;i++){const c=m[j][i];if(c!=='.')put(x+i,y-m.length+1+j,G[cl(t+(c==='l'?1:c==='m'?0:-1),0,5)])}};
  /* ---------- Looks ---------- */
  const pick=(a,k)=>a[Math.min(a.length-1,Math.floor(k*a.length))],cols=a=>a.map(hex);
  /* a little fan of grass blades: dark at the root, light at the tips */
  const fan=(x,y,k,t,T,big)=>{const n=3+Math.floor(k(5)*3)+(big?2:0);for(let b=0;b<n;b++){const s=n>1?(b/(n-1)-.5)*2:0,H=(big?6:3.2)+k(6+b)*(big?5:3),lean=s*(big?3.4:2);for(let j=0;j<H;j++){const f=j/H;put(Math.round(x+s*(big?2.4:1.5)+lean*f*f),y-j,T[cl(t+(f>.72?1:f>.3?0:-1),0,T.length-1)])}}};
  const sunny=(x,y)=>noise(x/120,y/80,1)*.55+noise(x/38,y/25,2)*.32+noise(x/12,y/8,3)*.13;
  const bloom=(x,y,c,m)=>{put(x,y-1,c);put(x-1,y,c);put(x+1,y,c);put(x,y+1,c);put(x,y,m)};
  const clover=(x,y,T,t)=>{for(const[a,b]of[[0,-2],[-2,0],[2,0]]){put(x+a,y+b,T[t+1]);put(x+a+1,y+b,T[t]);put(x+a,y+b+1,T[t]);put(x+a+1,y+b+1,T[t-1])}put(x,y+2,T[t-1])};
  function lush(L){
   const T=cols(L.grass),top=T.length-2,val=(x,y)=>2+cl((sunny(x,y)-.30)/.42,0,1)*(top-2),off=(x,y,m)=>pd(x,y)>m&&wd(x,y)>m;
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++)put(x,y,T[Math.round(val(x,y))]);
   each(7,5,131,(x,y,k)=>{if(k(0)>L.short||!off(x,y,3))return;fan(x,y,k,Math.round(val(x,y)+(k(1)-.5)*1.5),T,false)});
   each(26,17,141,(x,y,k)=>{if(k(0)>L.long*(.3+noise(x/60,y/40,6)*1.4)||!off(x,y,6)||!off(x,y-8,3))return;const t=Math.round(val(x,y));for(let i=-4;i<=4;i++)put(x+i,y+1,T[cl(t-1,0,top)]);fan(x,y,k,t+1,T,true)});
   each(9,7,151,(x,y,k)=>{if(noise(x/46,y/32,8)<1-L.clover||k(0)>.75||!off(x,y,5))return;clover(x,y,T,cl(Math.round(val(x,y)),1,top))});
   const F=cols(L.blooms);each(15,11,161,(x,y,k)=>{if(noise(x/58,y/40,9)<.58||k(0)>L.bloomAmount||!off(x,y,7))return;put(x,y+2,T[1]);put(x+1,y+2,T[1]);bloom(x,y,pick(F,noise(x/90,y/70,10)*.7+k(1)*.3),hex('#ffd76a'))});
  }
  /* grass leaning over the edge of the road */
  const fringe=(T,amount)=>{each(4,4,171,(x,y,k)=>{const d=pd(x,y);if(d<-3.5||d>3||k(0)>amount)return;fan(x,y,k,Math.round(2+cl((sunny(x,y)-.30)/.42,0,1)*(T.length-4)+(k(1)-.35)*1.4),T,k(2)<.14)})};
  /* an uneven rock with light from the upper left */
  const rock=(x,y,rx,ry,K,moss,T,k)=>{for(let j=-Math.ceil(ry)-1;j<=ry+2;j++)for(let i=-Math.ceil(rx)-1;i<=rx+1;i++){const a=Math.atan2(j/ry,i/rx),u=1+.16*Math.sin(a*2+k(40)*6)+.1*Math.sin(a*3+k(41)*6),e=Math.hypot(i/rx,j/ry)/u,E=Math.hypot(i/(rx+1),j/(ry+1))/u;if(E>1)continue;
    if(e>.98){put(x+i,y+j,K[0]);continue}const l=-i/rx*.5-j/ry*.8+(noise((x+i)/3,(y+j)/2.4,5)-.5)*.35;let c=K[l>.6?5:l>.2?4:l>-.2?3:l>-.55?2:1];if(moss&&j/ry+(noise((x+i)/3,y/3,6)-.5)*.7<-.12)c=T[l>.55?5:l>.2?4:3];put(x+i,y+j,c)}};
  function road(L){
   const T=cols(L.grass),E=cols(L.earth),K=cols(L.stone),dirt=(x,y,d)=>{const n=noise(x/34,y/23,7)*.55+noise(x/11,y/8,8)*.45,v=cl(1.1+cl(-d/26,0,1)*1.5+(n-.5)*3.2,1,E.length-1);return Math.floor(v+.5)};
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=pd(x,y);if(d>1)continue;let t=dirt(x,y,d);if(pd(x,y-1)>0)t=0;else if(pd(x,y-3)>0)t=Math.min(t,1);else if(d>-1.6)t=1;put(x,y,E[t])}
   if(L.kind==='flagstone'){
    const cw=L.size,ch=L.size*.66,m=3,W2=w+m*2,near=new Int32Array(W2*(h+m*2)),gap=new Uint8Array(W2*(h+m*2)),seen=new Map();
    const cell=(i,j)=>{const q=i+','+j;if(!seen.has(q)){const X=(i+.5+(j&1?.25:-.25)+(hash(i,j,201)-.5)*.62)*cw,Y=(j+.5+(hash(i,j,202)-.5)*.62)*ch,d=pd(X,Y);seen.set(q,{X,Y,here:d<-L.size*.42||(d<-3&&hash(i,j,203)<.35),n:hash(i,j,204),id:seen.size+1})}return seen.get(q)},all=[null];
    for(let y=0;y<h+m*2;y++)for(let x=0;x<W2;x++){const X=x0+x-m,Y=y0+y-m;if(pd(X,Y)>2){gap[y*W2+x]=1;continue}const ci=Math.floor(X/cw),cj=Math.floor(Y/ch);let a=1e9,b=1e9,A=null,Bn=null;const wx=X+(noise(X/7,Y/6,211)-.5)*4,wy=Y+(noise(X/7,Y/6,212)-.5)*3;
      for(let j=cj-2;j<=cj+2;j++)for(let i=ci-2;i<=ci+2;i++){const c=cell(i,j),D=Math.hypot(wx-c.X,(wy-c.Y)*1.45);if(D<a){b=a;Bn=A;a=D;A=c}else if(D<b){b=D;Bn=c}}
      const between=(b*b-a*a)/(2*Math.hypot(A.X-Bn.X,(A.Y-Bn.Y)*1.45));const off=!A.here||between<1.9||a>cw*.72||pd(X,Y)>-1.5;gap[y*W2+x]=off?1:0;near[y*W2+x]=A.id;all[A.id]=A}
    for(let y=m;y<h+m;y++)for(let x=m;x<w+m;x++){const i=y*W2+x,X=x0+x-m,Y=y0+y-m,d=pd(X,Y);if(d>0)continue;
      if(gap[i]){const g=noise(X/17,Y/12,213)*.7+noise(X/4,Y/3,214)*.3,stoneAbove=!gap[i-W2]||!gap[i-W2*2];if(g>1-L.moss)put(X,Y,T[stoneAbove?1:g>1.14-L.moss?4:3]);else if(stoneAbove)put(X,Y,E[0]);continue}
      const c=all[near[i]],fam=K.slice(Math.floor(c.n*3)*5,Math.floor(c.n*3)*5+5);let t=2+(noise(X/8+c.n*50,Y/5,215)>.66?1:0)-(noise(X/6+c.n*90,Y/4,216)>.74?1:0);
      if(gap[i+W2])t=0;else if(gap[i+W2*2]||gap[i+1])t=1;else if(gap[i-W2]||gap[i-1])t=4;else if(gap[i-W2*2]&&c.n*7%1>.3)t=3;
      put(X,Y,fam[t]);if(c.n*13%1<L.mossy&&noise(X/6,Y/5,217)+(c.Y-Y)/ch*.5>.72)put(X,Y,T[gap[i+W2]?2:noise(X/3,Y/3,218)>.5?4:3])}
    const F=cols(L.blooms);each(13,10,221,(x,y,k)=>{const X=x-x0+m,Y=y-y0+m;if(k(0)>.5||pd(x,y)>-2||X<m||Y<m||X>=w+m||Y>=h+m||!gap[Y*W2+X])return;if(noise(x/17,y/12,213)>.52){fan(x,y,k,4,T,false);if(k(1)<.3)bloom(x,y-3,pick(F,k(2)),hex('#ffd76a'))}});
   }
   if(L.kind==='petals'){
    for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=pd(x,y);if(d>-1.6||pd(x,y-3)>0)continue;const n=noise(x/60,y/36,7)*.7+noise(x/19,y/12,8)*.3,v=1.3+cl(-d/20,0,1)*1.3+(n-.5)*2.2,f=v-Math.floor(v),b=[[0,2],[3,1]][y&1][x&1]/4+.12;put(x,y,E[cl(Math.floor(v)+(f>.38&&f<.62?(f-.38)/.24>b?1:0:f>=.62?1:0),1,E.length-1)])}      // neighboring tones are mixed like a checkerboard, so they melt together
    each(15,11,231,(x,y,k)=>{if(pd(x,y)>-5||noise(x/36,y/24,232)<.66||k(0)>.7)return;rock(x,y,1.8+k(1)*2.4,1.3+k(1)*1.4,K,false,T,k)});
    const isle=(x,y)=>noise(x/38,y/25,234)+cl(1+pd(x,y)/34,0,1)*.16;
    each(4,4,233,(x,y,k)=>{const g=isle(x,y);if(pd(x,y)>-2||g<.74||k(0)>(g-.70)*9)return;fan(x,y,k,Math.round(2.6+(g-.74)*9+k(1)*.9),T,g>.84&&k(2)<.2)});
    each(11,9,242,(x,y,k)=>{if(pd(x,y)>-2||isle(x,y)<.79||k(0)>.5)return;bloom(x,y-3,hex(k(1)<.6?'#fff6e6':'#ffc3dc'),hex('#ffd76a'))});
    fringe(T,.9);
    each(12,9,238,(x,y,k)=>{const d=pd(x,y);if(d<-5||d>3||k(0)>.55||noise(x/40,y/30,239)<.46)return;rock(x,y,4.5+k(1)*5,3.2+k(1)*3,K,k(3)<.75,T,k)});
    const R=cols(L.petals),SH=[[".bc","abb",".a."],["bcc.","abbb",".aa."],[".cb","bba","a.."],["cb.","bba",".ab"]],petal=(x,y,k)=>{const m=SH[Math.floor(k(2)*4)];for(let j=0;j<3;j++)for(let i=0;i<m[j].length;i++)if(m[j][i]!=='.'){put(x+i,y+j,R['abc'.indexOf(m[j][i])]);if(j===2||m[j+1][i]==='.'||m[j+1][i]===undefined)put(x+i,y+j+1,pd(x+i,y+j)<-2?E[0]:T[1])}};
    each(8,7,235,(x,y,k)=>{const n=noise(x/52,y/26,236)*.75+noise(x/15,y/10,237)*.25;if(pd(x,y)>16||wd(x,y)<4||k(0)>cl((n-.5)*3.4,.035,.8)*L.petalAmount)return;petal(x,y,k)});
   }
   if(L.kind==='wood'){
    const M=cols(L.mossy);for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=pd(x,y);if(d>0)continue;const n=noise(x/22,y/15,251)*.6+noise(x/6,y/4.5,252)*.4;put(x,y,M[pd(x,y-2)>0?0:cl(Math.floor(.6+n*3.9),0,4)])}
    each(4,3,253,(x,y,k)=>{if(pd(x,y)>-1||k(0)>.5)return;const t=cl(Math.floor(.6+(noise(x/22,y/15,251)*.6+noise(x/6,y/4.5,252)*.4)*3.9),0,4);put(x,y,M[Math.min(4,t+1)]);put(x+1,y+1,M[Math.max(0,t-1)])});
    const disc=(X,Y,r,k)=>{const rx=r,ry=r*.66,deep=2+(r>8?1:0);X=Math.round(X);Y=Math.round(Y);
      for(let j=-Math.ceil(ry)-1;j<=ry+deep+2;j++)for(let i=-Math.ceil(rx)-1;i<=rx+1;i++){const a=Math.atan2(j/ry,i/rx),u=1+.05*Math.sin(a*3+k(1)*6)+.03*Math.sin(a*5+k(2)*6),e=Math.hypot(i/rx,j/ry)/u,low=Math.hypot(i/rx,(j-deep)/ry)/u;
       if(e>1){if(low<=1)put(X+i,Y+j,j-deep>ry*.45&&low>.86?K[0]:K[1]);else if(Math.hypot(i/(rx+1),(j-deep-1)/(ry+.6))/u<=1)put(X+i,Y+j,M[0]);continue}
       if(e>.86){put(X+i,Y+j,K[i+j*1.4<-r*.3?3:2]);continue}
       const ring=Math.hypot(i/rx+.08*Math.sin(k(3)*6),j/ry+.08)*(r/2.3)+noise(a*2+9,k(4)*9,257)*.8,line=ring%1<.36&&ring>.5,l=-i/rx*.4-j/ry*.6;let t=line?5:l>.28?7:6;if(ring<.55)t=4;if(k(5)<.5&&Math.abs(a-(k(6)*5-2.5))<.07/Math.max(.2,e)&&e>.25)t=4;put(X+i,Y+j,K[t]);
       if(k(7)<.4&&noise((X+i)/5,(Y+j)/4,258)+(-j/ry)*.22-i/rx*.1>.74)put(X+i,Y+j,M[noise((X+i)/2,(Y+j)/2,259)>.5?4:3])}};
    const near=(p,q)=>Math.hypot(p.x-q.x,(p.y-q.y)/.72),tier=(s,r0,r1,seed,keep)=>{const memo=new Map(),at=(i,j)=>{const q=i+','+j;if(!memo.has(q)){const k=n=>hash(i,j,seed+n),p={x:(i+.1+k(11)*.8)*s,y:(j+.1+k(12)*.8)*s*.72,r:r0+(r1-r0)*k(13),rank:k(14),k};const d=pd(p.x,p.y);p.ok=d<-p.r*.62&&keep(p);memo.set(q,p)}return memo.get(q)};
      const stays=p=>{if(!p.ok)return false;const i=Math.floor(p.x/s),j=Math.floor(p.y/(s*.72));for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++){const q=at(i+a,j+b);if(q!==p&&q.ok&&q.rank>p.rank&&near(p,q)<p.r+q.r+1)return false}return true};
      return{at,stays,s,around:(x,y,R)=>{const o=[];for(let j=Math.floor((y-R)/(s*.72));j<=(y+R)/(s*.72);j++)for(let i=Math.floor((x-R)/s);i<=(x+R)/s;i++){const p=at(i,j);if(stays(p))o.push(p)}return o}}};
    const free=(t,g)=>p=>t.every(u=>u.around(p.x,p.y,34).every(q=>near(p,q)>p.r+q.r+g)),big=tier(21,11.5,17,300,()=>true),mid=tier(13,6.5,9.5,330,free([big],.6)),tiny=tier(7.5,3.4,5.2,360,free([big,mid],.4)),found=[];
    for(const t of[big,mid,tiny])for(let j=Math.floor((y0-24)/(t.s*.72));j<=(y0+h+24)/(t.s*.72);j++)for(let i=Math.floor((x0-24)/t.s);i<=(x0+w+24)/t.s;i++){const p=t.at(i,j);if(t.stays(p))found.push(p)}
    found.sort((a,b)=>a.y-b.y);for(const p of found)disc(p.x,p.y,p.r,p.k);
    each(12,9,281,(x,y,k)=>{const i=((y-y0)*w+x-x0)*4;if(pd(x,y)>-2||k(0)>.35||x<x0||y<y0||x>=x0+w||y>=y0+h)return;const g=q[i+1]>q[i]+12;if(!g)return;if(k(1)<.35){put(x,y-1,hex('#fff6e6'));put(x+1,y-1,hex('#f4d8c4'));put(x,y,hex('#c9a9a0'))}else fan(x,y,k,4,T,false)});
   }
   if(L.kind!=='petals')fringe(T,L.fringe);
  }
  const stone=(x,y,rx,ry,moss)=>{for(let j=-Math.ceil(ry)-1;j<=ry+1;j++)for(let i=-Math.ceil(rx)-1;i<=rx+1;i++){const e=(i/rx)**2+(j/ry)**2,E=(i/(rx+1))**2+(j/(ry+1))**2;if(E>1)continue;
     if(e>1){put(x+i,y+j,S[0]);continue}const l=-i/rx*.45-j/ry*.75;let c=l>.52?S[4]:l>.05?S[3]:l>-.45?S[2]:S[1];if(moss&&j<-ry*.1&&hash(x+i,y+j,5)<.75)c=l>.5?G[4]:G[2];put(x+i,y+j,c)}};
  if(L)lush(L);else{
  for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++)put(x,y,G[tone(x,y)]);
  each(6,5,31,(x,y,k)=>{const lush=noise(x/40,y/26,6);if(k(0)>C.tufts*(.35+lush*1.3))return;if(pd(x+1,y)<4||wd(x+1,y)<4)return;tuft(x,y,tone(x,y)+(k(1)<.16?1:0),k(2))});
  /* taller tufts, drawn blade by blade */
  const tall=(x,y,k,t)=>{const n=5+Math.floor(k(5)*4);for(let b=0;b<n;b++){const s=(b/(n-1)-.5)*2,o=b%2?b:n-1-b,H=(5+k(6+b)*5)*(1-Math.abs(s)*.35),lean=s*(2+k(20+b)*3);for(let j=0;j<H;j++){const f=j/H,X=Math.round(x+s*2.6+lean*f*f),c=f>.7?t+2:f>.35?t+1:f>.12?t:t-1;put(X,y-j,G[cl(c,0,5)]);if(f<.55)put(X+1,y-j,G[cl(c-1,0,5)])}}for(let i=-3;i<=4;i++)put(x+i,y+1,G[cl(t-1,0,5)])};
  each(30,21,111,(x,y,k)=>{const lush=noise(x/52,y/34,6);if(k(0)>C.tallTufts*(.2+lush*1.5)||pd(x,y)<7||wd(x,y)<9||pd(x,y-8)<4||wd(x,y-8)<4)return;tall(x,y,k,tone(x,y))});
  each(38,30,41,(x,y,k)=>{if(k(0)>C.specks||pd(x,y)<6||wd(x,y)<8)return;const c=hex(C.speck[Math.floor(k(1)*C.speck.length)]);put(x,y-1,c);put(x-1,y,c);put(x+1,y,c);put(x,y+1,c);put(x,y,hex('#ffd25e'));put(x+1,y+1,G[1]);put(x-1,y+1,G[1])});
  }
  /* paths */
  if(o.path&&L)road(L);else if(o.path){
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=pd(x,y);if(d>1.3)continue;if(d>0){put(x,y,G[0]);continue}
    const n=noise(x/15,y/6,7)*.6+noise(x/5,y/2.6,8)*.4;let t=n>.62?3:n<.30?1:2;if(d<-9&&n>.5)t=Math.min(4,t+(n>.70?1:0));
    if(pd(x,y-1)>0)t=0;else if(pd(x,y-3)>0)t=1;else if(d>-1.4)t=1;put(x,y,P[t])}
   each(19,13,51,(x,y,k)=>{if(k(0)>C.pathStones||pd(x,y)>-4)return;const rx=2.2+k(1)*3.6,ry=1.5+k(1)*1.7+k(2)*.5;if(pd(x-rx,y)>-1||pd(x+rx,y)>-1||pd(x,y-ry-1)>-1)return;for(let i=-rx;i<=rx;i++)put(Math.round(x+i),Math.round(y+ry+1),P[1]);stone(x,y,rx,ry)});
   each(9,7,61,(x,y,k)=>{if(k(0)>.16||pd(x,y)>-3)return;put(x,y,S[3]);put(x+1,y,S[2]);put(x,y+1,P[0]);put(x+1,y+1,P[0])});
   each(5,4,71,(x,y,k)=>{const d=pd(x+1,y);if(d<-2.2||d>3.5||k(0)>.62)return;tuft(x,y,tone(x,y)+(k(1)<.3?1:0),k(2)*.99)});
  }
  /* water: earth bank on the far side, then the water on top */
  if(o.water){
   const H=C.bankHeight;
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=wd(x,y);
    if(d<=0){wet[(y-y0)*w+x-x0]=1;put(x,y,this.waterColor(x,y,d,0,wd));continue}
    if(d>H+3)continue;let k=0;for(let j=1;j<=H;j++)if(wd(x,y+j)<=0){k=j;break}
    if(k){const r=noise(x/4,y/3,9);put(x,y,k===1?B[0]:k===H?G[0]:r>.6?B[3]:r<.32?B[1]:B[2])}
    else if(d<1.5)put(x,y,B[0]);else if(d<2.6)put(x,y,G[0])}
   each(21,15,81,(x,y,k)=>{const d=wd(x,y);if(Math.abs(d)>2.5||k(0)>C.shoreStones)return;const rx=3+k(1)*3.5,ry=2+k(1)*1.8;stone(x,y,rx,ry,k(2)<.5);for(let j=-ry-1;j<=ry+1;j++)for(let i=-rx-1;i<=rx+1;i++){const X=Math.round(x+i)-x0,Y=Math.round(y+j)-y0;if((i/(rx+1))**2+(j/(ry+1))**2<=1&&X>=0&&Y>=0&&X<w&&Y<h)wet[Y*w+X]=0}});
   each(5,4,91,(x,y,k)=>{const d=wd(x+1,y+1);if(d<.5||d>5||k(0)>.6||wd(x,y+H)<=0)return;const t=tone(x,y)+(k(1)<.3?1:0);tuft(x,y,t,k(2)*.99)});
   each(5,40,96,(x,y,k)=>{for(let Y=y-40;Y<y+40;Y++)if(wd(x,Y)>0&&wd(x,Y+H)<=0&&wd(x,Y+H-1)>0){if(k(0)<.75)tuft(x,Y+1+(k(3)<.4?1:0),tone(x,Y)+(k(1)<.3?1:0),k(2)*.99);break}});
   for(let i=0;i<w*h;i++)if(wet[i]){const x=x0+i%w,y=y0+(i/w|0);if(wd(x,y)>0)wet[i]=0}
  }
  return{data:q,wet}},
 /* color of one water pixel. t runs 0 to 1 and then repeats smoothly */
 waterColor(x,y,d,t,wd){
  const n=noise(x/19,y/8,12)*.65+noise(x/7,y/3,13)*.35,z=-d+(n-.5)*11;let c=z<3.5?3:z<15?2:z<34?1:(n<.42?0:1);
  const top=wd&&(wd(x,y-1)>0?1:wd(x,y-2)>0?2:wd(x,y-4)>0?3:0);if(top===1||top===2)return W[0];if(top===3)c=Math.max(0,c-2);
  else if(d>-1.25+.9*Math.sin(6.283*(t+noise(x/13,y/9,14)*2)))return W[noise(x/4,y/3,15)>.45?5:4];
  /* ripples: short curved lines that open, slide and close */
  const cw=27,ch=8,j=Math.floor(y/ch);for(const J of[j-1,j,j+1])for(let i=Math.floor(x/cw)-1;i<=Math.floor(x/cw)+1;i++){const a=hash(i,J,16);if(a>C.ripples)continue;
   const ph=(t+hash(i,J,17))%1,L=(4+hash(i,J,18)*8)*Math.sin(Math.PI*ph),cx=(i+hash(i,J,19))*cw+(ph-.5)*5,cy=Math.floor((J+hash(i,J,20)*.8)*ch),u=Math.abs(x+.5-cx);if(u>L||L<1.5)continue;
   const Y=cy+(u>L*.62?1:0);if(y===Y)return W[cl(c+(u<L*.35?2:1),0,5)];if(y===Y+1&&u<L*.7)return W[Math.max(0,c-1)]}
  return W[c]},
 /* repaints only the water, for the next moment. wet comes from paint() */
 ripple(x0,y0,w,h,wet,D,t,out){const wd=rough(D,5,21);for(let i=0;i<w*h;i++)if(wet[i]){const x=x0+i%w,y=y0+(i/w|0),c=this.waterColor(x,y,wd(x,y),t,wd);out[i*4]=c[0];out[i*4+1]=c[1];out[i*4+2]=c[2];out[i*4+3]=255}return out}
 }}
/* turns a tile map (list of strings) into an edge function. kind: which letters count as inside */
function tiles(rows,kind,size=32){
 const H=rows.length,Wd=rows[0].length,is=(i,j)=>kind.includes((rows[cl(j,0,H-1)]||'')[cl(i,0,Wd-1)])?1:0,far=new Float32Array(Wd*H);
 for(let j=0;j<H;j++)for(let i=0;i<Wd;i++){const me=is(i,j);let m=3;for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++)if(is(i+a,j+b)!==me)m=Math.min(m,Math.hypot(Math.max(0,Math.abs(a)-.5),Math.max(0,Math.abs(b)-.5)));far[j*Wd+i]=me?-m:m}
 const at=(i,j)=>far[cl(j,0,H-1)*Wd+cl(i,0,Wd-1)];
 const wt=u=>[.5*(.5-u)**2,.75-u*u,.5*(.5+u)**2];     // soft weights, so corners come out round
 return(x,y)=>{const X=x/size-.5+(noise(x/46,y/40,71)-.5)*.34,Y=y/size-.5+(noise(x/44,y/42,72)-.5)*.34,a=Math.round(X),b=Math.round(Y),p=wt(X-a),q=wt(Y-b);let s=0;for(let j=0;j<3;j++)for(let i=0;i<3;i++)s+=at(a+i-1,b+j-1)*p[i]*q[j];return s*size}}
root.AfterglowGround={painter,tiles,noise,hash};
})(typeof module!=='undefined'?module.exports:self);
