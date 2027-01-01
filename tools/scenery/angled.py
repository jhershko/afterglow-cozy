"""Rough angled versions of three entrances, turned to match the direction each path arrives from.
Each one starts as a front view, gets squeezed narrower, slanted one column at a time (so the pixels stay crisp), and given thickness."""
from entrances import *
V='/home/claude/afterglow-cozy/art/valley/'
def load(n):
    a=np.asarray(Image.open(n+'.png').convert('RGBA')).astype(int);import os;g=np.asarray(Image.open(n+'-glow.png').convert('RGBA')).astype(int) if os.path.exists(n+'-glow.png') else np.zeros_like(a);return a,g
def squeeze(a,g,c):                                     # narrower, but dark lines win so outlines survive
    h,w=a.shape[:2];W=int(round(w*c));o=np.zeros((h,W,4),int);q=np.zeros((h,W,4),int);L=lum(a.astype(float));L[a[...,3]==0]=999
    for x in range(W):
        lo,hi=x/c,min(w,(x+1)/c);ks=[(k,min(hi,k+1)-max(lo,k)) for k in range(int(lo),min(w,int(np.ceil(hi)))) if min(hi,k+1)-max(lo,k)>.01];best=max(ks,key=lambda k:k[1])[0];pick=np.full(h,best)
        for k,f in ks:
            m=(L[:,k]<72)&(f>.36)&(L[np.arange(h),pick]>=72);pick[m]=k
        o[:,x]=a[np.arange(h),pick];q[:,x]=g[np.arange(h),pick]
    return o,q
def slant(a,g,down,deep,side,rise=.5):
    """down: 1 if the right side is nearer (lower), -1 if the left side is. deep: thickness in pixels. side: colors of the thick edge, dark to light."""
    h,w=a.shape[:2];off=[int(math.floor((x if down>0 else w-1-x)*rise)) for x in range(w)];H=h+max(off)+deep;Wd=w+deep;o=np.zeros((H,Wd,4),int);q=np.zeros((H,Wd,4),int);ox=0 if down>0 else deep;oy=deep//2+2
    f=np.zeros((H,Wd,4),int);fg=np.zeros((H,Wd,4),int)
    for x in range(w):f[oy+off[x]:oy+off[x]+h,ox+x]=a[:,x];fg[oy+off[x]:oy+off[x]+h,ox+x]=g[:,x]
    m=f[...,3]>0;sx=1 if down>0 else -1
    for k in range(deep,0,-1):                           # the thickness, from the back to the front
        s=N.shift(m,(-(k//2),sx*k),order=0);e=N.binary_dilation(s)&~s;t=np.clip(len(side)-1-int(k/deep*len(side)),0,len(side)-1)
        if k==deep:o[e]=[*hx('#2b1a2e'),255]
        y,x=np.where(s);o[y,x]=np.c_[side[np.clip(t-((y//5+x//9)%4==0),0,len(side)-1)],np.full(len(y),255)]
    o[m]=f[m];q[m]=fg[m];return o,q
def put(A,o,g,x,y):
    h,w=o.shape[:2];x0,y0=max(0,-x),max(0,-y);h,w=min(h,A.h-y),min(w,A.w-x);s=(slice(y+y0,y+h),slice(x+x0,x+w));m=o[y0:h,x0:w,3]>0;A.d[s][m]=o[y0:h,x0:w][m];A.g[s][m]=g[y0:h,x0:w][m]
def gate():
    a,g=load(V+'valley-gate');o,q=slant(*squeeze(a,g,.74),-1,16,R('#3a2230 #543238 #6f4440 #865547'));A=Art(o.shape[1]+40,o.shape[0]+20,3);put(A,o,q,20,6)
    A.save('valley-gate-angled')
def lake():
    a,g=load(V+'entrance-royal-lake');a,g=a[:197].copy(),g[:197].copy();y,x=np.mgrid[:a.shape[0],:a.shape[1]]
    hole=(np.abs(x-94)<54)&(y>50)&((g[...,3]>0)|((a[...,2]>a[...,0]+18)&(a[...,1]>a[...,0]+18)&(a[...,2]>a[...,1]-12)));a[hole]=0;g[hole]=0      # the opening is see-through
    rim=(a[...,3]==0)&N.binary_dilation(a[...,3]>0)&(np.abs(x-94)<56)&(y>50);a[rim]=[*hx('#4f3d62'),255];a[190:,42:147]=0
    o,q=slant(*squeeze(a,g,.74),-1,14,R('#5d4b6c #7f6c8a #a292a6 #c3b2be'));A=Art(o.shape[1]+110,o.shape[0]+70,3)
    put(A,o,q,24,6);X=A.x-38;base=6+9+197+(139-X)*.5                                   # where the arch meets the ground
    # two broad steps down, on the near side
    PE=R('#7f6c8a #a292a6 #c9bac4 #e6dadb #f6efe8')
    for i,(u0,u1) in enumerate(((20,122),(24,126))):
        dx=12+i*17;b=base+dx*.5;m=(X-dx>u0)&(X-dx<u1)&(A.y>b-8+i*7)&(A.y<b+9+i*7);A.lay(m,PE,np.where(A.y<b+3+i*7,.84,.24)-.05*(((X-dx)%26)<1)+.05*A.noise(5,2,i),hx('#4f3d62'))
    # mist gathers on the last step: this is where you fade away
    M=R('#7fcfd0 #a9e3da #cdf3e7 #eefdf6')
    for px,py,rx,ry in((66,282,34,6),(92,266,38,7),(122,252,34,6),(146,238,24,5),(84,290,26,5),(112,274,34,6),(140,258,26,5),(108,290,22,4)):
        n=A.noise(7,2,px);e=1-((A.x-px-10)/rx)**2-((A.y-py-4)/ry)**2+.34*n;A.lay(e>.3,M,.30+.55*np.clip(e,0,1));k=e>.3;A.g[k]=np.c_[(A.d[k][:,:3]*.24).astype(int),np.full(k.sum(),255)]
    for x0,y0 in((30,276),(44,284),(158,206),(174,198)):
        k=A.noise(2.4,2,x0);A.leafy(((A.x-x0-k*2)/11)**2+((A.y-y0-k)/6)**2<1);A.flower(x0-3,y0-1,('#fffaf2','#e8d5e6','#ffd25e','#6b4a78'));A.flower(x0+5,y0+1,('#fffaf2','#e8d5e6','#ffd25e','#6b4a78'))
    A.save('entrance-royal-lake-angled')
def hollow():
    # the opening on its own, as a front view
    F=Art(170,150,6);cx=85;q=np.hypot((F.x-cx)/48,(F.y-82)/54);h=(q<1)&(F.y<128);F.lay(h,R('#07081c #0d1030 #151a45 #222a5c #37406f'),np.clip(.05+.9*(q-.45)*(F.y-22)/90,0,.99)+.05*F.noise(6,3,4),CL);F.lay(h&(F.y>116+1.5*np.sin(F.x/9)),R('#1c2040 #2c3050 #434462'),.9-np.abs(F.x-cx)/52)
    vines(F,[(56,34,28),(70,28,18),(100,28,30),(116,36,20)],R('#2a4a4c #35605a #437a66 #5c9a74 #86bb86'),TL)
    for s in(-1,1):
        f=lambda x:cx+s*x
        F.trunk([(f(0),24),(f(36),32),(f(58),70),(f(63),130)],[15,14,13,16],COLD,CL,k=4+s);F.trunk([(f(60),104),(f(50),126),(f(38),136)],[11,7,3],COLD,CL,k=2,open_top=True)
    F.trunk([(cx-26,22),(cx,14),(cx+26,22)],[12,15,12],COLD,CL,k=6,open_top=True);al=F.d[...,3]>0;n=F.noise(3,2,2)
    for x,y,rx,ry in((38,46,14,9),(132,48,14,9),(84,12,18,7),(20,104,11,10)):F.leafy(al&(((F.x-x-n*2)/rx)**2+((F.y-y-n*2)/ry)**2<1),lift=-.04)
    for x,y in((62,62),(78,46),(98,70),(112,54),(72,92),(92,100),(106,88),(58,106),(86,76),(118,106)):firefly(F,x,y)
    o,g=slant(*squeeze(F.d,F.g,.72),1,10,R('#281f38 #40304c #5c485e'))
    A=Art(330,290,6);cx=190
    A.trunk([(cx,160),(cx-4,104),(cx+2,64)],[40,28,25],COLD,CL,k=2)
    for P,Q in(([(cx-14,90),(cx-52,68),(cx-82,60)],[14,9,5]),([(cx+16,88),(cx+54,66),(cx+84,58)],[14,9,5])):A.trunk(P,Q,COLD,CL,k=P[1][0]%4)
    n=A.noise(5,3,3);M=(((A.x-cx-4)/(112+n*2))**2+((A.y-250)/(118+n*2))**2<1)&(A.y<262-((A.x-cx)/60)**2*3);A.lay(M,R('#2e2138 #453149 #5f4657 #7c6068 #9a7d7a'),.60-.0026*(A.x-cx)-.0024*(A.y-180)+.06*A.noise(2.4,1.6,6),CL)
    A.leafy(M&(A.y<186+5*A.noise(3,2,8)+((A.x-cx)/16)**2*.55-26),lift=-.06)
    for P,Q in(([(cx+10,142),(cx+62,158),(cx+92,204),(cx+108,254)],[15,13,11,6]),([(cx+20,150),(cx+40,196),(cx+46,262)],[14,12,9])):A.trunk(P,Q,COLD,CL,k=3)
    al=A.d[...,3]>0;n=A.noise(3,2,4)
    for x,y,rx,ry in((cx+64,166,15,9),(cx+36,206,10,11),(cx+92,218,12,8)):A.leafy(al&(((A.x-x-n*2)/rx)**2+((A.y-y-n*2)/ry)**2<1),lift=-.04)
    put(A,o,g,62,88)
    A.crown([(103,58,42,28),(277,56,42,28),(145,38,48,26),(237,38,48,26),(190,30,50,20),(85,76,26,16),(295,74,26,16),(157,60,34,15),(225,60,34,15)],R('#1a3348 #234a58 #2f6464 #438070 #66a07e #94c092'),hx('#142638'),lift=-.05)
    for x,y in((115,46),(173,36),(221,50),(267,44),(149,62)):firefly(A,x,y)
    for x,y,r in((66,246,5),(56,241,3.4),(196,272,5.6),(208,274,3.6),(184,276,3.2)):shroom(A,x,y,r,GOLD,hx('#7a3a2c'))
    A.stone(228,272,11,5,True);A.stone(284,262,10,5,True);A.save('entrance-firefly-hollow-angled')
if __name__=='__main__':
    gate();lake();hollow();o=Image.new('RGBA',(3*330,2*300),'#8fb56a');o.paste('#2a1236',(0,300,990,600));fa=Image.open('/home/claude/afterglow-cozy/art/faerie-1/front.png').convert('RGBA')
    for i,n in enumerate(('valley-gate-angled','entrance-firefly-hollow-angled','entrance-royal-lake-angled')):
        im=Image.open(f'out/{n}.png');o.alpha_composite(im,(i*330+165-im.width//2,294-im.height));g=Image.open(f'out/{n}-glow.png');o.alpha_composite(g,(i*330+165-im.width//2,594-im.height));o.alpha_composite(fa,(i*330+4,236))
    o.resize((1980,1200),0).convert('RGB').save('/tmp/c.png')
