"""Makes contact.png, transitions.png and walk-with-wings.gif."""
from seams import *
from PIL import ImageDraw
BG=(138,187,72,255)
def cell(who,d,step,flap,level,ground=True,cw=112,h=100,foot=92,dark=(93,130,50,255)):
    f=WHO[who][0];v=dict(down='front',up='back').get(d,'side');R=rig['faeries'][who];root=R['wingRootOffset'][v][step]
    b=Image.open(pic(f,'walk',v)).convert('RGBA').crop((step*64,0,step*64+64,80))
    w=load(pic(f,'wings' if level==0 else 'trail',v));y=max(level-1,0)*96;w=w[y:y+96,flap*108:flap*108+108].copy()
    for l,k,x,yy in R['seams'][v][step+1]:
        if (l,k)==(level,flap):w[yy,x]=[*wf.rgb(R['seamColor']).astype(int),255]
    o=Image.new('RGBA',(cw,h));L=[(Image.fromarray(w),(cw//2-54+root[0],foot-84+root[1])),(b,(cw//2-32,foot-76))]
    for im,(x,y) in (L if v!='back' else L[::-1]):
        t=Image.new('RGBA',(cw,h));t.paste(im,(x,y));o=Image.alpha_composite(o,t)
    if d=='left':o=o.transpose(Image.FLIP_LEFT_RIGHT)
    g=Image.new('RGBA',(cw,h),BG);ground and ImageDraw.Draw(g).line([(0,foot),(cw,foot)],fill=dark);return Image.alpha_composite(g,o)
lock=lambda loops:int(((loops/2+rig['flap']['stepsAlign'])%1)*32)
if __name__=='__main__':
    rows=[(w,d) for w in WHO for d in('down','right','up','left')]
    S=Image.new('RGBA',(112*8,100*8))
    for r,(w,d) in enumerate(rows):
        for c in range(8):S.paste(cell(w,d,c,lock(c/8),3),(c*112,r*100))
    S.resize((S.width*4,S.height*4),0).convert('RGB').save(f'{OUT}/contact.png')
    fr=[]
    for k in range(32):
        g=Image.new('RGBA',(112*4,200))
        for r,(w,d) in enumerate(rows):loops=(k+.5)/16;g.paste(cell(w,d,int(loops*8)%8,lock(loops),3,False),(r%4*112,r//4*100))
        fr.append(g.resize((g.width*4,g.height*4),0).convert('RGB'))
    strip=Image.new('RGB',(fr[0].width,fr[0].height*2));strip.paste(fr[0],(0,0));strip.paste(fr[9],(0,fr[0].height));pal=strip.quantize(255,dither=0)
    fr=[f.quantize(palette=pal,dither=0) for f in fr];fr[0].save(f'{OUT}/walk-with-wings.gif',save_all=True,append_images=fr[1:],duration=[30,40]*16,loop=0)
    # transitions: every second drawn frame through a start, a turn and a stop
    Z=np.load('/tmp/rig-frames-90-60.npz');T=Image.new('RGBA',(112*16,100*6),BG)
    for a,who in enumerate(WHO):
        I=Z[who];P=json.loads(str(Z[who+'P']));st=[q['state'] for q in P]
        start=next(i for i in range(1,len(P)) if st[i]=='land')-4;turn=next(i for i in range(len(P)) if P[i]['facing']=='right')-12;stop=max(i for i in range(len(P)) if st[i]=='walk')-7
        for r,s in enumerate((start,turn,stop)):
            for c in range(16):
                i=min(s+c*2,len(P)-1);o=Image.new('RGBA',(112,100),BG);ImageDraw.Draw(o).line([(0,92),(112,92)],fill=(93,130,50,255));o.alpha_composite(Image.fromarray(I[i][6:106,4:116]));T.paste(o,(c*112,(a*3+r)*100))
    T.resize((T.width*2,T.height*2),0).convert('RGB').save(f'{OUT}/transitions.png')
