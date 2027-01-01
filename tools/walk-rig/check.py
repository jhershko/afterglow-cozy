"""Plays the scripted path in a real browser, keeps every drawn frame, and checks each one against the approved art.
Usage: check.py [speed] [frames per second]. Saves frames to /tmp/rig-frames.npz for the preview pictures."""
import io,base64,functools,http.server,threading
from seams import *
from playwright.sync_api import sync_playwright
SPEED=float(sys.argv[1]) if len(sys.argv)>1 else 90;FPS=int(sys.argv[2]) if len(sys.argv)>2 else 60
BOX=(120,110);GX,GY=60,98
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=HERE));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async([speed,fps,w,h,gx,gy])=>{const rig=await ready,out={};
 for(const n of['her','him']){const a=rig.actor(n),mk=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true})},c=mk(),e=mk(),P=[],I=[],G=[];let x=0,y=0,ms=0;
  for(const[t,dx,dy]of PATH)for(let i=0;i<Math.round(t*fps);i++){x+=dx*speed/fps;y+=dy*speed/fps;a.update(1/fps,dx*speed,dy*speed);c.clearRect(0,0,w,h);e.clearRect(0,0,w,h);
   const fx=x-Math.round(x),fy=y-Math.round(y),t0=performance.now();a.draw(c,e,gx+fx*.99,gy+fy*.99);ms+=performance.now()-t0;   // fractions stay in, so rounding is tested too
   P.push({...a.pose(),facing:a.facing,lift:a.lift,step:a.step,phase:a.flap,rate:a.flapRate,trail:a.trail,vx:dx,vy:dy});I.push(c.canvas.toDataURL('image/png').slice(22));G.push(e.canvas.toDataURL('image/png').slice(22))}
  out[n]={P,I,G,ms:ms/P.length}}return out}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{srv.server_port}/prototypes/walk-rig-test.html#check');data=pg.evaluate(JS,[SPEED,FPS,*BOX,GX,GY])
    pg.goto('about:blank');pg.goto(f'http://127.0.0.1:{srv.server_port}/prototypes/walk-rig-test.html');pg.evaluate('ready');pg.keyboard.down('ArrowRight');pg.wait_for_timeout(700);pg.screenshot(path='/tmp/page.png');b.close()
print('page errors',errs);save_=dict();bad=collections.Counter();first={}
def fail(k,info):bad[k]+=1;first.setdefault(k,info)
for who,(f,_) in WHO.items():
    D=data[who];P=D['P'];dec=lambda L:np.stack([np.array(Image.open(io.BytesIO(base64.b64decode(q))).convert('RGBA')) for q in L]);I,G=dec(D['I']),dec(D['G']);R=rig['faeries'][who];E=R['eyes'];prev=None
    src={v:(standing(f,v),load(pic(f,'walk',v)),np.vstack([load(pic(f,n,v)) for n in('wings','trail')]),load(f'{A}{f}/wings/{v}.png')) for v in VIEWS};collar={}
    for v in VIEWS:assert (src[v][2][:96]==src[v][3]).all()
    for i,q in enumerate(P):
        v=q['view'];S,W8,WG,_=src[v];c=q['col'];body=(S if c==0 else W8[:,c*64-64:c*64]).copy();info=(who,i,q)
        # where the upper back really is in this picture, measured again from the approved pixels
        ref=S[43:49,20:44];best=max((((ref==body[43+dy:49+dy,20+dx:44+dx]).all(-1)&(ref[...,3]>0)).sum(),-abs(dx)-abs(dy),dx,dy) for dx in(-2,-1,0,1,2) for dy in(-2,-1,0,1,2));root=[best[2],best[3]]
        if root!=q['root']:fail('wing root does not follow upper back',info)
        plain=body.copy();art=load(f'{A}{f}/{v}.png')
        if q['shut']:
            for x,y,w in E[v]:
                X=32-art.shape[1]//2+x+root[0];Y=76-art.shape[0]+y+root[1];body[Y:Y+4,X:X+w]=[*wf.rgb(E['skin']).astype(int),255];body[Y+2,X:X+w]=[*wf.rgb(E['lash']).astype(int),255]
        wing=WG[q['level']*96:q['level']*96+96,q['flap']*108:q['flap']*108+108].copy()
        for l,k,x,y in R['seams'][v][c]:
            if (l,k)==(q['level'],q['flap']):
                if wing[y,x,3]:fail('seam covers a wing pixel',info)
                wing[y,x]=[*wf.rgb(R['seamColor']).astype(int),255]
        want=np.zeros_like(I[0]);own=np.zeros(want.shape[:2],int)            # build the picture right-facing, then mirror it for left
        def put(a,x,y,n):
            m=a[...,3]>0;want[y:y+a.shape[0],x:x+a.shape[1]][m[:want.shape[0]-y]]=a[:want.shape[0]-y][m[:want.shape[0]-y]];own[y:y+a.shape[0],x:x+a.shape[1]][m[:want.shape[0]-y]]=n
        ground=GY-q['lift'];lay=[(wing,GX-54+root[0],ground-84+root[1],2),(body,GX-32,ground-76,1)]
        for z in (lay if v!='back' else lay[::-1]):put(*z)
        if q['left']:
            t=np.zeros_like(want);t[:,0:120]=np.roll(want[:,::-1],0,1);want=t;own=own[:,::-1]   # mirror around x-0.5, which is this box's own middle
        if (I[i]!=want).any():fail('picture is not exactly approved body + generated wings',info)
        seen=own==2
        if ((G[i][...,3]>0)!=seen).any():fail('glow does not match visible wings',info)
        bot=np.where((own==1).any(1))[0].max();wb=np.where((own==2).any(1))[0].max()
        if q['state'] in('walk','stop') and bot!=GY-1:fail('feet off the ground line while walking',info)
        if wb>=GY-1:fail('wing tip touches the ground',info)
        h=q['lift']-root[1]
        if prev:
            d=wrapd=(q['phase']-prev['phase'])%1*32
            if d>2 or d<=0:fail('flap jumped',info)
            if abs(h-(prev['lift']-prev['root'][1]))>1:fail('height popped',info)
            if abs(q['level']-prev['level'])>1:fail('trail level jumped',info)
            if c and prev['col'] and (c-prev['col'])%8>1:fail('walk picture skipped',info)
        m=np.pad(own,1);l,n=nd.label(m==0,four)
        for z in np.where(nd.sum(m==0,l,range(1,n+1))<=3)[0]+1:
            r=nd.binary_dilation(l==z,four)&(l!=z)
            if (m[r]==1).any() and (m[r]==2).any() and not(c==0 and q['level']==0):fail('pinhole',info)
        if v=='back' and small(own==1,4,eight):fail('speck of body between back wings',info)
        prev=q
    t=[q['facing'] for q in P];dur=len(P)/FPS
    print(who,'frames',len(P),'| draw ms',round(D['ms'],3),'| flap rate %.2f to %.2f'%(min(q['rate'] for q in P),max(q['rate'] for q in P)),'| facing changes',[(round(i/FPS,2),t[i]) for i in range(1,len(t)) if t[i]!=t[i-1]]);save_[who]=I;save_[who+'P']=np.array(json.dumps(P))
print('FAILURES',dict(bad));[print(k,x) for k,x in first.items()]
np.savez_compressed(f'/tmp/rig-frames-{int(SPEED)}-{FPS}.npz',**save_)
