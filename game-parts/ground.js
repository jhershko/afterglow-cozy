/* Afterglow ground painter. Draws grass, petal paths, the stone square, stepping stones and water for any piece of the map, one game pixel at a time.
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
function painter(C){
 const cols=a=>a.map(hex),T=cols(C.grass),W=cols(C.water),B=cols(C.bank),E=cols(C.earth),K=cols(C.rock),R=cols(C.petals),F=cols(C.blooms),V=C.paving.map(cols),SL=cols(C.slab),TINY=cols(C.slabFlowers),GOLD=hex('#ffd76a'),none=()=>1e3;
 const pick=(a,k)=>a[Math.min(a.length-1,Math.floor(k*a.length))],top=T.length-2;
 /* turned noise: patches come out round instead of lined up with the screen */
 const patch=(x,y,size,s)=>noise((x+y*.6)/size,(y*1.5-x*.4)/size,s);
 const sunny=(x,y)=>patch(x,y,125,1)*.55+patch(x,y,40,2)*.32+patch(x,y,13,3)*.13;
 const shade=(x,y)=>2.3+cl((sunny(x,y)-.28)/.46,0,1)*(top-2.7);                       // which green the grass is here
 const rough=(D,a,s)=>(x,y)=>{const d=D(x,y);return d>40||d<-60?d:d+(noise(x/9,y/7,s)-.5)*a+(noise(x/3.1,y/2.6,s+1)-.5)*a*.42};
 /* slow patches in the water, drawn out along the way the river runs: the same noise, averaged along a short line that keeps its distance from the bank */
 let kept=null;
 const stream=(x,y,D)=>{const g=14;let a=D(x,y+g)-D(x,y-g),b=D(x-g,y)-D(x+g,y),l=Math.hypot(a,b);if(l<1.5){a=1;b=0;l=1}a/=l;b/=l;let s=0;for(let k=-3;k<=3;k++)s+=noise((x+a*k*9)/15,(y+b*k*9)/9,12)*(4-Math.abs(k));return cl((s/16-.5)*1.7+.5,0,1)};
 return{
 /* still ground. returns {data: RGBA bytes, wet: 1 where water shows}
    o can hold: path, water and square (edge functions), and steps (a list of stepping stones: x, y, half width rx, half depth ry, turn, and k from 0 to 1 for variety) */
 paint(x0,y0,w,h,o={}){
  const pd=rough(o.path||none,5.5,11),wd=rough(o.water||none,5,21),sq=rough(o.square||none,7,31),steps=(o.steps||[]).filter(p=>p.x>x0-40&&p.x<x0+w+40&&p.y>y0-24&&p.y<y0+h+24),M=26,q=new Uint8ClampedArray(w*h*4),wet=new Uint8Array(w*h);
  const put=(x,y,c)=>{x-=x0;y-=y0;if(x<0||y<0||x>=w||y>=h)return;const i=(y*w+x)*4;q[i]=c[0];q[i+1]=c[1];q[i+2]=c[2];q[i+3]=255};
  const each=(cw,ch,s,f)=>{for(let j=Math.floor((y0-M)/ch);j<=(y0+h+M)/ch;j++)for(let i=Math.floor((x0-M)/cw);i<=(x0+w+M)/cw;i++)f(Math.floor((i+hash(i,j,s))*cw),Math.floor((j+hash(i,j,s+1))*ch),k=>hash(i,j,s+2+k))};
  const grass=(x,y,m)=>pd(x,y)>m&&wd(x,y)>m,stepped=(x,y,m)=>steps.some(p=>Math.hypot((x-p.x)/(p.rx+m),(y-p.y)/(p.ry+m))<1);

  /* a little fan of grass blades: dark at the root, light at the tips */
  const fan=(x,y,k,t,big)=>{const n=3+Math.floor(k(5)*3)+(big?2:0);for(let b=0;b<n;b++){const s=n>1?(b/(n-1)-.5)*2:0,H=(big?6:3.2)+k(6+b)*(big?5:3),lean=s*(big?3.4:2);for(let j=0;j<H;j++){const f=j/H;put(Math.round(x+s*(big?2.4:1.5)+lean*f*f),y-j,T[cl(t+(f>.72?1:f>.3?0:-1),0,T.length-1)])}}};
  const bloom=(x,y,c)=>{put(x,y-1,c);put(x-1,y,c);put(x+1,y,c);put(x,y+1,c);put(x,y,GOLD)};
  const clover=(x,y,t)=>{for(const[a,b]of[[0,-2],[-2,0],[2,0]]){put(x+a,y+b,T[t+1]);put(x+a+1,y+b,T[t]);put(x+a,y+b+1,T[t]);put(x+a+1,y+b+1,T[t-1])}put(x,y+2,T[t-1])};
  /* an uneven rock with light from the upper left, sometimes with moss on top */
  const rock=(x,y,rx,ry,c6,moss,k)=>{for(let j=-Math.ceil(ry)-1;j<=ry+2;j++)for(let i=-Math.ceil(rx)-1;i<=rx+1;i++){const a=Math.atan2(j/ry,i/rx),u=1+.16*Math.sin(a*2+k(40)*6)+.1*Math.sin(a*3+k(41)*6),e=Math.hypot(i/rx,j/ry)/u;if(Math.hypot(i/(rx+1),j/(ry+1))/u>1)continue;
    if(e>.98){put(x+i,y+j,c6[0]);continue}const l=-i/rx*.5-j/ry*.8+(noise((x+i)/3,(y+j)/2.4,5)-.5)*.35;let c=c6[l>.6?5:l>.2?4:l>-.2?3:l>-.55?2:1];if(moss&&j/ry+(noise((x+i)/3,y/3,6)-.5)*.7<-.12)c=T[l>.55?5:l>.2?4:3];put(x+i,y+j,c)}};

  /* ---------- Grass ---------- */
  for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++)put(x,y,T[Math.round(shade(x,y))]);
  each(7,5,131,(x,y,k)=>{if(k(0)>C.short||!grass(x,y,3))return;fan(x,y,k,Math.round(shade(x,y)+(k(1)-.5)*1.5),false)});
  each(26,17,141,(x,y,k)=>{if(k(0)>C.long*(.3+patch(x,y,62,6)*1.4)||!grass(x,y,6)||!grass(x,y-8,3)||stepped(x,y,7))return;const t=Math.round(shade(x,y));for(let i=-4;i<=4;i++)put(x+i,y+1,T[cl(t-1,0,top)]);fan(x,y,k,t+1,true)});
  each(9,7,151,(x,y,k)=>{if(patch(x,y,48,8)<1-C.clover||k(0)>.75||!grass(x,y,5))return;clover(x,y,cl(Math.round(shade(x,y)),1,top))});
  each(15,11,161,(x,y,k)=>{if(patch(x,y,60,9)<.56||k(0)>C.bloomAmount||!grass(x,y,7)||stepped(x,y,4))return;put(x,y+2,T[1]);put(x+1,y+2,T[1]);bloom(x,y,pick(F,patch(x,y,95,10)*.7+k(1)*.3))});

  /* ---------- The petal path ---------- */
  if(o.path){
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=pd(x,y);if(d>1)continue;
    if(pd(x,y-1)>0){put(x,y,E[0]);continue}if(pd(x,y-3)>0||d>-1.6){put(x,y,E[1]);continue}
    /* paler where more feet have walked. Neighboring tones are mixed like a checkerboard, so they melt together */
    const n=patch(x,y,66,7)*.7+patch(x,y,21,8)*.3,v=1.35+cl(-d/20,0,1)*1.35+(n-.5)*2,f=v-Math.floor(v),b=[[0,2],[3,1]][y&1][x&1]/4+.12;put(x,y,E[cl(Math.floor(v)+(f>.3&&f<.7?((f-.3)/.4>b?1:0):f>=.7?1:0),1,E.length-1)])}
   if(o.square)square();
   const dirt=(x,y)=>pd(x,y)<-3&&sq(x,y)>80,isle=(x,y)=>patch(x,y,42,234)*.8+patch(x,y,15,235)*.2+cl(1+pd(x,y)/30,0,1)*.15;
   each(4,4,233,(x,y,k)=>{const g=isle(x,y);if(!dirt(x,y)||g<C.grassInPath||k(0)>(g-C.grassInPath+.03)*10)return;fan(x,y,k,Math.round(2.6+(g-C.grassInPath)*8+k(1)*.9),g>C.grassInPath+.09&&k(2)<.2)});
   each(11,9,242,(x,y,k)=>{if(!dirt(x,y)||isle(x,y)<C.grassInPath+.05||k(0)>.45)return;bloom(x,y-3,F[k(1)<.6?0:1])});
   /* grass leaning over the edge, and mossy rocks beside it, always on the grass */
   each(4,4,171,(x,y,k)=>{const d=pd(x,y);if(d<-3.5||d>3||k(0)>.9)return;fan(x,y,k,Math.round(shade(x,y)+(k(1)-.35)*1.4),k(2)<.14)});
   each(12,9,238,(x,y,k)=>{const d=pd(x,y);const rx=4+k(1)*4.5,ry=2.9+k(1)*2.7;if(d<3||d>14||k(0)>.55||patch(x,y,44,239)<.52||stepped(x,y,24)||pd(x-rx-1,y)<2||pd(x+rx+1,y)<2||pd(x,y-ry-1)<2||pd(x,y+ry+2)<2)return;rock(x,y,rx,ry,K,k(3)<.75,k)});
   /* petals, lying in drifts */
   const SH=[[".bc","abb",".a."],["bcc.","abbb",".aa."],[".cb","bba","a.."],["cb.","bba",".ab"]];
   each(7,6,235,(x,y,k)=>{const n=patch(x,y,58,236)*.72+patch(x,y,17,237)*.28,stone=sq(x,y)<0?.55:1;if(pd(x,y)>18||wd(x,y)<4||k(0)>cl((n-.54)*5,.018,.85)*C.petalAmount*stone)return;
    const m=SH[Math.floor(k(2)*4)],under=pd(x,y)<-2?E[sq(x,y)<0?1:0]:T[1];for(let j=0;j<3;j++)for(let i=0;i<m[j].length;i++)if(m[j][i]!=='.'){put(x+i,y+j,R['abc'.indexOf(m[j][i])]);if(j===2||!m[j+1][i]||m[j+1][i]==='.')put(x+i,y+j+1,under)}});
  }

  /* ---------- Stepping stones: flat slabs with uneven, broken edges ---------- */
  for(const p of steps){const k=n=>{const v=Math.sin((p.k+1)*(n+3)*127.1)*43758.5453;return v-Math.floor(v)},X=Math.round(p.x),Y=Math.round(p.y),cs=Math.cos(p.turn),sn=Math.sin(p.turn),N=8,
    P=Array.from({length:N},(_,n)=>{const a=(n+(k(n)-.5)*.55)/N*6.283+.35,c=Math.cos(a),e=Math.sin(a),m=(.9+k(n+20)*.2)/Math.max(Math.abs(c),Math.abs(e))**.72,u=c*p.rx*m,v=e*p.ry*m;return[u*cs-v*sn*1,u*sn*.6+v*cs]});
   const inside=(x,y)=>{let c=false;for(let i=0,j=N-1;i<N;j=i++){const[a,b]=P[i],[d,e]=P[j];if(b>y!==e>y&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c},R=Math.ceil(p.rx*1.5)+2,D=Math.ceil(p.ry*1.5)+4;
   for(let j=-D;j<=D;j++)for(let i=-R;i<=R;i++){const x=X+i,y=Y+j;
    if(!inside(i,j)){if(inside(i,j-1)||inside(i,j-2))put(x,y,SL[0]);else if(inside(i,j-3)||inside(i-1,j-2)||inside(i-1,j)||inside(i+1,j)||inside(i,j+1))put(x,y,pd(x,y)<0?E[1]:T[1]);continue}
    const n=noise(x/9+p.k*60,y/2.6,217),g=noise(x/3,y/2.2,220);let t=3+(n>.66?1:0)-(n<.3?1:0);if(g>.86)t--;if(!inside(i,j-1)||!inside(i-1,j))t=4;else if(!inside(i,j+1)||!inside(i+1,j))t=1;put(x,y,SL[t])}
   /* blades leaning over the front edge, and tiny purple flowers around the slab */
   for(let n=0;n<9;n++){const x=Math.round(p.x+(k(n+30)-.5)*2.5*p.rx),y=Math.round(p.y+p.ry*1.15+3+k(n+40)*2);if(pd(x,y)<2)continue;fan(x,y,m=>k(60+n*13+m),Math.round(shade(x,y)+(k(n+50)-.4)),false)}
   for(let n=0;n<16;n++){const a=k(n+200)*6.283,m=1.12+k(n+220)*.7,x=Math.round(p.x+Math.cos(a)*(p.rx*m+2)),y=Math.round(p.y+Math.sin(a)*(p.ry*m+4)+1);if(pd(x,y)<3||stepped(x,y,1))continue;const c=TINY[k(n+280)<.6?0:1];put(x,y+1,T[1]);put(x,y,c);if(k(n+240)<.6)put(x+1,y,TINY[1]);if(k(n+260)<.4)put(x,y-1,c)}
  }

  /* ---------- The town square: big round stones, drawn like the ones at the foot of the Blossom cottage ----------
     Each stone is one finished object: a pale crescent on its upper left, a plain middle, a darker crescent on its lower right, and a soft line around it.
     All shades are close together, so whoever stands on the square is easy to see. */
  function square(){
   const cw=C.pavingSize,squash=C.pavingTilt,round=C.pavingRound,[mx,my]=C.pavingMiddle,BIN=48;
   /* The stones lie in rings around the middle, like a real village square. Each stone gets its own width, so big and small ones mix. */
   const key=(x,y)=>Math.floor(x/BIN)*65536+Math.floor(y/BIN);
   if(!this.stones){const all=this.stones=new Map(),add=(X,Y,n,j,small)=>{const d=sq(X,Y),c={X,Y,small,here:small||d<-cw*.3||(d<cw*.12&&hash(n,j,203)<.8),n:hash(n,j,204),q:V[Math.floor(hash(n,j,205)*V.length)]},k=key(X,Y);if(d>cw*1.2)return;if(!all.has(k))all.set(k,[]);all.get(k).push(c)};
    add(mx,my,0,0);
    for(let ring=1;ring<60;ring++){const R=ring*cw*C.pavingRing,many=Math.max(5,Math.round(2*Math.PI*R/cw)),wide=Array.from({length:many},(_,j)=>.62+hash(ring,j,206)*.9+(hash(ring,j,207)<.14?.55:0)),sum=wide.reduce((a,b)=>a+b,0);let at=hash(ring,1,208)*6.28;
     wide.forEach((v,j)=>{const a=at+v/sum*Math.PI,r=R+(hash(ring,j,209)-.5)*cw*.3;at+=v/sum*2*Math.PI;add(mx+Math.cos(a)*r,my+Math.sin(a)*r/squash,ring,j)})}}
   const near=(X,Y)=>{const L=[],i=Math.floor(X/BIN),j=Math.floor(Y/BIN);for(let b=j-1;b<=j+1;b++)for(let a=i-1;a<=i+1;a++){const q=this.stones.get(a*65536+b);if(q)L.push(...q)}return L};
   /* how deep inside its stone a spot is, in pixels. Below zero is the gap between stones. Corners come out round because every neighbor pushes a little. */
   const look=(X,Y)=>{const wx=X+(noise(X/9,Y/8,211)-.5)*3,wy=(Y+(noise(X/9,Y/8,212)-.5)*2.4)*squash;let A=null,a=1e9;const L=[];
    for(const c of near(X,Y)){const D=(wx-c.X)**2+(wy-c.Y*squash)**2;L.push([c,D]);if(D<a){a=D;A=c}}
    if(!A)return[{here:false},-9,0,0];
    let s=1e-9;for(const[c,D]of L)if(c!==A)s+=Math.exp(-(D-a)/(2*Math.hypot(A.X-c.X,(A.Y-c.Y)*squash))/round);return[A,Math.min(-Math.log(s)*round-C.pavingGap,cw*(.5+A.n*.16)-Math.sqrt(a)),wx-A.X,wy-A.Y*squash]};
   for(let Y=y0;Y<y0+h;Y++)for(let X=x0;X<x0+w;X++){const edge=sq(X,Y);if(edge>cw||pd(X,Y)>-3)continue;const[A,e,u,v]=look(X,Y);
    if(!A.here)continue;const c=A.q,r=Math.hypot(u,v)||1,lit=(-u*.62-v*.78)/r;      // lit: 1 on the side that faces the upper left, -1 on the far side
    if(e<0){if(e<-3)continue;      // the gap: a soft line hugging the stone, a little darker on the shaded side, with moss or packed earth farther out
     if(e>-1.15)put(X,Y,c[lit<-.25?0:1]);else put(X,Y,patch(X,Y,34,213)*.75+noise(X/5,Y/4,214)*.25>1-C.pavingMoss?T[lit>0?2:1]:c[1]);continue}
    const wob=(noise(X/4,Y/4,215)-.5)*1.5,far=e+wob;let t=3;
    if(lit<-.1&&far<1.2+2.6*-lit)t=2;else if(lit>.15&&far>.9&&far<2+3.2*lit)t=4;
    if(lit>.55&&far>1.2&&far<2.9&&A.n>.35)t=5;
    if(t===3&&noise(X/4.2+A.n*50,Y/2.1,216)>.86)t=2;      // a worn mark or two
    put(X,Y,c[t])}
   /* little tufts of grass in a few of the gaps */
   each(13,11,243,(x,y,k)=>{if(sq(x,y)>2||k(0)>C.pavingTufts||patch(x,y,60,213)<.5)return;const[A,e]=look(x,y);if(e>-.4||!A.here)return;fan(x,y+1,k,2.4+k(1)|0,false)});
  }

  /* ---------- Water: earth bank on the far side, then the water on top ---------- */
  if(o.water){
   const H=C.bankHeight,dark=T[1];
   for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const d=wd(x,y);
    if(d<=0){wet[(y-y0)*w+x-x0]=1;put(x,y,this.waterColor(x,y,d,0,wd,stream(x,y,o.water)));continue}
    if(d>H+3)continue;let k=0;for(let j=1;j<=H;j++)if(wd(x,y+j)<=0){k=j;break}
    if(k){const r=noise(x/4,y/3,9);put(x,y,k===1?B[0]:k===H?dark:r>.6?B[3]:r<.32?B[1]:B[2])}
    else if(d<1.5)put(x,y,B[0]);else if(d<2.6)put(x,y,dark)}
   each(21,15,81,(x,y,k)=>{const d=wd(x,y);if(Math.abs(d)>2.5||k(0)>C.shoreStones)return;const rx=3.4+k(1)*4,ry=2.4+k(1)*2.2;rock(x,y,rx,ry,K,k(2)<.6,k);for(let j=-Math.ceil(ry)-2;j<=ry+2;j++)for(let i=-Math.ceil(rx)-2;i<=rx+2;i++){const X=Math.round(x+i)-x0,Y=Math.round(y+j)-y0,a=Math.atan2(j/ry,i/rx),u=1+.16*Math.sin(a*2+k(40)*6)+.1*Math.sin(a*3+k(41)*6);if(Math.hypot(i/(rx+1),j/(ry+1))/u<=1&&X>=0&&Y>=0&&X<w&&Y<h)wet[Y*w+X]=0}});
   each(5,4,91,(x,y,k)=>{const d=wd(x+1,y+1);if(d<.5||d>5||k(0)>.75||wd(x,y+H)<=0)return;fan(x,y,k,Math.round(shade(x,y)+(k(1)-.35)*1.4),k(2)<.12)});
   each(5,40,96,(x,y,k)=>{for(let Y=y-40;Y<y+40;Y++)if(wd(x,Y)>0&&wd(x,Y+H)<=0&&wd(x,Y+H-1)>0){if(k(0)<.8)fan(x,Y+1+(k(3)<.4?1:0),k,Math.round(shade(x,Y)+(k(1)-.35)*1.2),false);break}});
   for(let i=0;i<w*h;i++)if(wet[i]){const x=x0+i%w,y=y0+(i/w|0);if(wd(x,y)>0)wet[i]=0}
  }
  /* ---------- The misty forest's floor ----------
     The same ground, but its colors slide toward deep blue-green, a bit more with every step in, and toward the dark at the top edge of the map.
     Neighboring steps are mixed like a checkerboard, so there is no line where it starts. */
  if(o.mist){const Z=cols(C.mistyGround),near=cols(C.mistyPath);for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const a=o.mist(x,y);if(a<=0)continue;const i=((y-y0)*w+x-x0)*4,b=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]][y&3][x&3]/16,
    m=Math.min(6,Math.floor(a*6+b))/6*C.mistyStrength;if(!m)continue;const l=q[i]*.3+q[i+1]*.59+q[i+2]*.11,R_=pd(x,y)<0?near:Z,k=cl((l-60)/130,0,1)*(R_.length-1),f=Math.min(R_.length-2,Math.floor(k)),t=k-f,dark=1-C.mistyDark*cl(1-y/230,0,1)*a;
    for(let c=0;c<3;c++)q[i+c]=(q[i+c]*(1-m)+(R_[f][c]*(1-t)+R_[f+1][c]*t)*m)*dark}}
  return{data:q,wet}},
 /* color of one water pixel. t runs 0 to 1 and then repeats smoothly. n: the slow patches, from stream() */
 waterColor(x,y,d,t,wd,n){
  const z=-d+(n-.5)*16;let c=z<3.5?4:z<13?3:n<.36&&z>20?1:2;
  const top=wd&&(wd(x,y-1)>0?1:wd(x,y-2)>0?2:wd(x,y-4)>0?3:0);if(top===1||top===2)return W[0];if(top===3)c=Math.max(1,c-2);
  else if(d>-1.25+.9*Math.sin(6.283*(t+noise(x/13,y/9,14)*2)))return W[noise(x/4,y/3,15)>.45?6:5];
  /* ripples: short curved lines that open, slide and close */
  const cw=27,ch=8,j=Math.floor(y/ch);for(const J of[j-1,j,j+1])for(let i=Math.floor(x/cw)-1;i<=Math.floor(x/cw)+1;i++){const a=hash(i,J,16);if(a>C.ripples)continue;
   const ph=(t+hash(i,J,17))%1,L=(4+hash(i,J,18)*8)*Math.sin(Math.PI*ph),cx=(i+hash(i,J,19))*cw+(ph-.5)*5,cy=Math.floor((J+hash(i,J,20)*.8)*ch),u=Math.abs(x+.5-cx);if(u>L||L<1.5)continue;
   const Y=cy+(u>L*.62?1:0);if(y===Y)return W[cl(c+(u<L*.35?2:1),0,6)];if(y===Y+1&&u<L*.7)return W[Math.max(1,c-1)]}
  return W[c]},
 /* repaints only the water, for the next moment. wet comes from paint() */
 ripple(x0,y0,w,h,wet,D,t,out){const wd=rough(D,5,21),key=[x0,y0,w,h].join();if(!kept||kept.key!==key){kept={key,n:new Float32Array(w*h)};for(let i=0;i<w*h;i++)if(wet[i])kept.n[i]=stream(x0+i%w,y0+(i/w|0),D)}      // the patches stay put, so they are worked out once
  for(let i=0;i<w*h;i++)if(wet[i]){const x=x0+i%w,y=y0+(i/w|0),c=this.waterColor(x,y,wd(x,y),t,wd,kept.n[i]);out[i*4]=c[0];out[i*4+1]=c[1];out[i*4+2]=c[2];out[i*4+3]=255}return out}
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
