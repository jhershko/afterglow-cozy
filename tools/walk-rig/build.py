"""Builds everything measured or generated: makes the trailing wing strips, measures how far the
upper back moves in each walk frame, and writes those offsets into game/faerie-rig.json (hand-tuned numbers in it are kept)."""
import json,os,sys
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image
import wing_flap_walking as wf
HERE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));A=HERE+'/art/';RIG=HERE+'/game/faerie-rig.json'   # HERE is the repo
OUT='/tmp/walk-rig';os.makedirs(OUT,exist_ok=True)                          # preview pictures go here
def pic(f,kind,v):return f'{A}{f}/'+{'walk':f'walk/{v}.png','wings':f'wings/{v}.png','trail':f'wings/trail-{v}.png'}[kind]
WHO=dict(her=('faerie-1','blossomtails'),him=('faerie-2','dusk'));VIEWS=('front','side','back');LEVELS=3
load=lambda p:np.array(Image.open(p).convert('RGBA'))
def standing(f,v):
    b=load(f'{A}{f}/{v}.png');o=np.zeros((80,64,4),'uint8');x=32-b.shape[1]//2;y=76-b.shape[0];o[y:y+b.shape[0],x:x+b.shape[1]]=b;return o
SPINE=dict(her=(39,69),him=(42,66))                                        # columns the approved back view was sealed in
def seal(strip,line,who):
    """The same fix the approved back view has: along the spine, a see-through gap with wing above and below it becomes outline."""
    s=strip.copy();x0,x1=SPINE[who]
    for i in range(32):
        on=strip[50:62,i*108+x0:i*108+x1,3]>0
        for r in (4,5,6):
            gap=~on[r]&on[:r].any(0)&on[r+1:].any(0);s[50+r,i*108+x0:i*108+x1][gap]=line
    return s
def save(rig):
    """Writes rig.json so people can read it: one short line per group of numbers."""
    def out(v,pad=''):
        flat=json.dumps(v,separators=(', ',': '))
        if not isinstance(v,dict) or len(flat)<110 or not any(isinstance(x,(dict,list)) for x in v.values()) and len(flat)<330:return flat.replace(', ',',') if isinstance(v,list) and len(flat)>200 else flat
        return '{\n'+',\n'.join(f'{pad} {json.dumps(k)}: {out(x,pad+" ")}' for k,x in v.items())+f'\n{pad}}}'
    txt=out(rig);assert json.loads(txt)==rig;open(RIG,'w').write(txt+'\n')
if __name__=='__main__':
    rig=json.load(open(RIG))
    for who,(f,design) in WHO.items():
        line=[int(x) for x in wf.rgb(wf.DESIGNS[design]['line'])]+[255]
        sets=[]
        for k in range(LEVELS+1):
            wf.trail(k/LEVELS);v=wf.views(design,32);v['back']=seal(v['back'],line,who);sets.append(v)
        for v in VIEWS:
            org=load(f'{A}{f}/wings/{v}.png');diff=int((org!=sets[0][v]).any(-1).sum());print(who,v,'regenerated wings differ from approved by',diff,'pixels')
            Image.fromarray(np.vstack([s[v] for s in sets[1:]])).save(pic(f,'trail',v))
            s=standing(f,v).astype(int);w8=load(pic(f,'walk',v)).astype(int);off=[]
            a=s[43:49,20:44];m=a[...,3]>0                                       # collar and upper back, where the wings attach
            for i in range(8):
                w=w8[:,i*64:i*64+64];best=max((((a==w[43+dy:49+dy,20+dx:44+dx]).all(-1)&m).sum()/m.sum(),-abs(dx)-abs(dy),dx,dy) for dx in range(-4,5) for dy in range(-3,4));off.append([best[2],best[3]])
                assert best[0]>.9,(who,v,i,best)
            rig['faeries'][who]['wingRootOffset'][v]=off;print('  offsets',off)
    save(rig)
