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
  const pd=rough(o.path||none,5.5,11),wd=rough(o.water||none,5,21),M=26,q=new Uint8ClampedArray(w*h*4),wet=new Uint8Array(w*h);
  const put=(x,y,c)=>{x-=x0;y-=y0;if(x<0||y<0||x>=w||y>=h)return;const i=(y*w+x)*4;q[i]=c[0];q[i+1]=c[1];q[i+2]=c[2];q[i+3]=255};
  const each=(cw,ch,s,f)=>{for(let j=Math.floor((y0-M)/ch);j<=(y0+h+M)/ch;j++)for(let i=Math.floor((x0-M)/cw);i<=(x0+w+M)/cw;i++)f(Math.floor((i+hash(i,j,s))*cw),Math.floor((j+hash(i,j,s+1))*ch),k=>hash(i,j,s+2+k))};
  const tuft=(x,y,t,k)=>{const m=TUFTS[Math.floor(k*TUFTS.length)];for(let j=0;j<m.length;j++)for(let i=0;i<m[j].length;i++){const c=m[j][i];if(c!=='.')put(x+i,y-m.length+1+j,G[cl(t+(c==='l'?1:c==='m'?0:-1),0,5)])}};
  const stone=(x,y,rx,ry,moss)=>{for(let j=-Math.ceil(ry)-1;j<=ry+1;j++)for(let i=-Math.ceil(rx)-1;i<=rx+1;i++){const e=(i/rx)**2+(j/ry)**2,E=(i/(rx+1))**2+(j/(ry+1))**2;if(E>1)continue;
     if(e>1){put(x+i,y+j,S[0]);continue}const l=-i/rx*.45-j/ry*.75;let c=l>.52?S[4]:l>.05?S[3]:l>-.45?S[2]:S[1];if(moss&&j<-ry*.1&&hash(x+i,y+j,5)<.75)c=l>.5?G[4]:G[2];put(x+i,y+j,c)}};
  for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++)put(x,y,G[tone(x,y)]);
  each(6,5,31,(x,y,k)=>{const lush=noise(x/40,y/26,6);if(k(0)>C.tufts*(.35+lush*1.3))return;if(pd(x+1,y)<4||wd(x+1,y)<4)return;tuft(x,y,tone(x,y)+(k(1)<.16?1:0),k(2))});
  /* taller tufts, drawn blade by blade */
  const tall=(x,y,k,t)=>{const n=5+Math.floor(k(5)*4);for(let b=0;b<n;b++){const s=(b/(n-1)-.5)*2,o=b%2?b:n-1-b,H=(5+k(6+b)*5)*(1-Math.abs(s)*.35),lean=s*(2+k(20+b)*3);for(let j=0;j<H;j++){const f=j/H,X=Math.round(x+s*2.6+lean*f*f),c=f>.7?t+2:f>.35?t+1:f>.12?t:t-1;put(X,y-j,G[cl(c,0,5)]);if(f<.55)put(X+1,y-j,G[cl(c-1,0,5)])}}for(let i=-3;i<=4;i++)put(x+i,y+1,G[cl(t-1,0,5)])};
  each(30,21,111,(x,y,k)=>{const lush=noise(x/52,y/34,6);if(k(0)>C.tallTufts*(.2+lush*1.5)||pd(x,y)<7||wd(x,y)<9||pd(x,y-8)<4||wd(x,y-8)<4)return;tall(x,y,k,tone(x,y))});
  each(38,30,41,(x,y,k)=>{if(k(0)>C.specks||pd(x,y)<6||wd(x,y)<8)return;const c=hex(C.speck[Math.floor(k(1)*C.speck.length)]);put(x,y-1,c);put(x-1,y,c);put(x+1,y,c);put(x,y+1,c);put(x,y,hex('#ffd25e'));put(x+1,y+1,G[1]);put(x-1,y+1,G[1])});
  /* paths */
  if(o.path){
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
})(typeof module!=='undefined'?module.exports:window);
