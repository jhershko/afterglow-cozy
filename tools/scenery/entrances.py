"""The ways in to the three separate areas: misty forest, firefly hollow, royal lake. Only the entrances."""
from kit import *
COLD=R('#281f38 #40304c #5c485e #7a626e #9a8280 #bfa695');CL=hx('#1f1830');MINT=R('#2f8a78 #55c0a0 #8ff0c8 #d2ffe8');GOLD=R('#b5651f #e59a2e #ffcb4a #ffe98c #fffbd8')
COM=Image.open('/home/claude/afterglow-cozy/art/forest/flower-common-1.png').convert('RGBA');CG=Image.open('/home/claude/afterglow-cozy/art/forest/flower-common-1-glow.png').convert('RGBA')
def paste(A,im,gl,x,y):
    a=np.asarray(im).astype(int);h,w=a.shape[:2];x-=w//2;y-=h;m=a[...,3]>0;A.d[y:y+h,x:x+w][m]=a[m];A.g[y:y+h,x:x+w][m]=0
    if gl is not None:g=np.asarray(gl).astype(int);k=g[...,3]>0;A.g[y:y+h,x:x+w][k]=g[k]
def shroom(A,x,y,r,rp,line):
    for k in range(int(r*1.5)):
        for a in(-1,0,1):A.dot(x+a,y-k,['#e9dcc4','#d8c4ae','#a88d86'][a+1],False)
        for a in(-2,2):A.dot(x+a,y-k,'#5c4058',False)
    A.dot(x-1,y+1,'#5c4058',False);A.dot(x,y+1,'#5c4058',False);A.dot(x+1,y+1,'#5c4058',False)
    cy=y-r*1.5;m=(((A.x-x)/r)**2+((A.y-cy)/(r*.85))**2<=1)&(A.y<=cy+r*.18);A.lay(m,rp,.55-.32*(A.x-x)/r-.32*(A.y-cy)/r,line,True)
def firefly(A,x,y,big=True):
    for a in range(-2,3):
        for b in range(-2,3):
            k=abs(a)+abs(b)
            if k<=(2 if big else 1):A.dot(x+a,y+b,'#fffde0' if k==0 else '#ffec66' if k==1 else '#b9b350')
def vines(A,L,rp=MOSS,line=ML):
    for x,y,n in L:
        for k in range(n):
            X=int(round(x+1.3*math.sin(k/5+x)));Y=y+k
            if 0<=Y<A.h:
                for a in(-1,1):
                    A.dot(X+a,Y,'#%02x%02x%02x'%tuple(line),False)
                A.dot(X,Y,'#%02x%02x%02x'%tuple(rp[2]),False)
        for k in range(3,n,4):
            X=int(round(x+1.3*math.sin(k/5+x)));s=1 if (k//4)%2 else -1;m=((A.x-X-s*2.6)/2.7)**2+((A.y-y-k)/1.7)**2<=1;A.lay(m,rp,.62-.1*(A.x-X-s*2.6)-.12*(A.y-y-k),line)
def misty():
    A=Art(290,250,4);cx=145
    w=lambda y:np.interp(y,[58,84,120,215],[20,46,57,60]);m=(A.y>58)&(A.y<222)&(np.abs(A.x-cx)<w(A.y))
    D=R('#1a1d3a #232c52 #30416c #456089 #6b8ca6 #a3c0c6 #d5e6e0');n=A.noise(9,3,5);v=(A.y-60)/160;A.lay(m,D,.05+.62*np.clip(v,0,1)**1.7+.05*n-.10*np.abs(A.x-cx)/60)
    for x,wd,c in((108,5,1),(128,4,2),(147,6,1),(168,4,2),(184,5,1)):   # far trunks in the mist
        k=m&(np.abs(A.x-x-3*np.sin(A.y/31+x))<wd*(1+.5*np.clip((A.y-165)/40,0,1)))&(A.y<204-c*9);A.d[k,:3]=D[c-1]
    for y,r,x0 in((196,7,-18),(178,4,14),(209,7,16),(160,3,-22)):        # bands of mist
        k=m&(np.abs(A.y-y-1.6*np.sin(A.x/11+y))<r*np.clip(1-((A.x-cx-x0)/52)**2,0,1)**.5);A.d[k,:3]=D[6 if r>6 else 5];A.g[k]=[*hx('#5f7fa6' if r>6 else '#4a6298'),255]
    vines(A,[(112,72,38),(126,60,22),(160,60,28),(176,70,46)])
    for s in(-1,1):
        f=lambda x:cx+s*x
        for P,Q in(([(f(74),186),(f(104),216),(f(132),229)],[17,9,3]),([(f(64),190),(f(50),219),(f(38),229)],[14,8,3])):A.trunk(P,Q,COLD,CL,k=s)
        A.trunk([(f(74),222),(f(78),160),(f(70),104),(f(38),62),(f(-8),50)],[24,19,16,13,8],COLD,CL,k=3+s);A.trunk([(f(73),112),(f(100),82),(f(112),60)],[10,7,4],COLD,CL,k=1)
        A.trunk([(f(78),196),(f(84),220),(f(96),235)],[15,10,3.5],COLD,CL,k=5,open_top=True)
    n=A.noise(3,2,2);al=A.d[...,3]>0
    for x,y,rx,ry in((62,150,13,17),(226,136,12,20),(84,92,16,9),(206,94,16,9),(54,208,20,9),(232,212,22,9)):A.leafy(al&(((A.x-x-n*2)/rx)**2+((A.y-y-n*2)/ry)**2<1))
    C=[(52,66,40,30),(238,66,40,30),(96,42,48,30),(194,42,48,30),(145,30,56,24),(34,94,28,22),(256,94,28,22),(74,72,30,17),(216,72,30,17),(122,52,32,15),(170,53,32,15)]
    A.crown(C,TEAL,TL,lift=-.06)
    for x,y,r in((47,232,5),(36,234,3.4),(246,233,5.4),(257,235,3.4),(96,236,3.6)):shroom(A,x,y,r,MINT,hx('#1f4f58'))
    A.stone(70,238,11,6,True);A.stone(222,239,12,6,True);A.stone(206,241,7,4)
    for x,y in((28,241),(56,245),(238,246),(266,240)):paste(A,COM,CG,x,y)
    A.save('entrance-misty-forest')
    # a wisp of mist on its own, for the game to drift slowly across the opening
    B=Art(170,40,2);n=B.noise(14,3,9);e=1-((B.x-85)/80)**2-((B.y-21)/13)**2+.28*n;B.lay(e>.25,R('#a3c0c6 #c2d8d8 #dcebe6 #eef7f2'),.25+.5*np.clip(e,0,1.2)-.02*(B.y-20));im=Image.fromarray(B.d.astype('uint8'));im.crop(im.getbbox()).save('out/mist-wisp.png')
def hollow():
    A=Art(290,260,6);cx=145
    A.trunk([(cx,150),(cx-4,96),(cx+2,60)],[38,27,24],COLD,CL,k=2)
    for P,Q in(([(cx-14,84),(cx-52,62),(cx-82,56)],[14,9,5]),([(cx+16,82),(cx+54,60),(cx+84,54)],[14,9,5])):A.trunk(P,Q,COLD,CL,k=P[1][0]%4)
    # the mound
    n=A.noise(5,3,3);M=(((A.x-cx)/(122+n*2))**2+((A.y-236)/(112+n*2))**2<1)&(A.y<238);A.lay(M,R('#2e2138 #453149 #5f4657 #7c6068 #9a7d7a'),.60-.0026*(A.x-cx)-.0024*(A.y-170)+.06*A.noise(2.4,1.6,6),CL)
    g=M&(A.y<172+5*A.noise(3,2,8)+((A.x-cx)/16)**2*.55-26);A.leafy(g,lift=-.06)
    q=np.hypot((A.x-cx)/50,(A.y-190)/54);h=(q<1)&(A.y<234)
    A.lay(h,R('#07081c #0d1030 #151a45 #222a5c #37406f'),np.clip(.05+.9*(q-.45)*(A.y-130)/90,0,.99)+.05*A.noise(6,3,4),CL)
    f=h&(A.y>224+1.5*np.sin(A.x/9));A.lay(f,R('#1c2040 #2c3050 #434462'),.9-np.abs(A.x-cx)/52)
    vines(A,[(112,142,30),(128,134,20),(160,134,34),(178,142,24)],R('#2a4a4c #35605a #437a66 #5c9a74 #86bb86'),TL)
    for s in(-1,1):                                      # roots that hold the opening
        F=lambda x:cx+s*x
        A.trunk([(F(6),132),(F(38),142),(F(60),178),(F(66),236)],[15,14,13,17],COLD,CL,k=4+s);A.trunk([(F(26),138),(F(74),156),(F(96),196),(F(112),238)],[13,11,9,5],COLD,CL,k=s);A.trunk([(F(64),212),(F(54),232),(F(40),242)],[11,7,3],COLD,CL,k=2,open_top=True)
    A.trunk([(cx-26,128),(cx,120),(cx+26,128)],[13,17,13],COLD,CL,k=6,open_top=True)
    al=A.d[...,3]>0;n=A.noise(3,2,2)
    for x,y,rx,ry in((96,158,15,9),(196,160,14,9),(146,116,20,8),(62,196,15,8),(232,200,15,8)):A.leafy(al&(((A.x-x-n*2)/rx)**2+((A.y-y-n*2)/ry)**2<1),lift=-.04)
    A.crown([(58,52,42,28),(232,50,42,28),(100,32,48,26),(192,32,48,26),(145,24,50,20),(40,70,26,16),(250,68,26,16),(112,54,34,15),(180,54,34,15)],R('#1a3348 #234a58 #2f6464 #438070 #66a07e #94c092'),hx('#142638'),lift=-.05)
    for x,y,r in((84,243,5.4),(72,246,3.6),(206,244,5.8),(219,247,3.8),(100,247,3.2)):shroom(A,x,y,r,GOLD,hx('#7a3a2c'))
    A.stone(56,247,10,5,True);A.stone(236,248,11,5,True)
    r=np.random.default_rng(12)
    for x,y in((120,168),(138,152),(158,176),(172,160),(132,198),(152,206),(166,196),(116,212),(146,182),(178,214),(128,222)):firefly(A,x,y,True)
    for x,y in((70,40),(128,30),(176,44),(222,38),(104,56)):firefly(A,x,y,False if r.random()<.4 else True)
    A.save('entrance-firefly-hollow')
def lake():
    A=Art(260,236,8);cx=130;PE=R('#6d5a7c #938199 #b9a9b6 #dacdd0 #f0e7df #fffaf0');PLN=hx('#4f3d62');GEM=R('#1f6f86 #35a3b4 #6fdcd6 #cffcec')
    o=(np.abs(A.x-cx)<56)&(A.y>56)&(A.y<207)&((A.y>108)|(np.hypot((A.x-cx)/56,(A.y-108)/52)<1))
    n=A.noise(13,4,3);A.lay(o,R('#2f7f9c #43a0b2 #66bfc4 #93d9d2 #c2efe2 #e9fdf3'),.08+.84*np.clip((A.y-62)/140,0,1)**.85+.075*n-.16*(np.abs(A.x-cx)/56)**2)
    r=np.random.default_rng(4)
    for _ in range(9):                                  # glints of light on water beyond
        x,y,L=cx+r.uniform(-44,40),r.uniform(182,202),r.integers(4,10)
        for k in range(L):
            if o[int(y),min(A.w-1,int(x+k))]:A.dot(x+k,y,'#ffffff' if r.random()<.5 else '#e6fff4')
    A.g[o]=A.d[o]
    vines(A,[(92,90,30),(106,76,18),(156,76,22),(168,88,34)])
    # steps
    for y,wd,hh in((206,58,9),(215,68,9),(224,78,9)):
        m=(np.abs(A.x-cx)<wd)&(A.y>=y)&(A.y<y+hh-1);A.lay(m,PE,np.where(A.y<y+4,.86,.42)-.0022*(A.x-cx)+.05*A.noise(5,1,y),PLN)
        for x in range(-wd+18+(y%2)*8,wd-6,27):
            for k in range(hh-1):A.dot(cx+x,y+k,'#a292a6' if k<4 else '#7f6c8a',False)
    # pillars
    for s in(-1,1):
        X=cx+s*68
        m=(np.abs(A.x-X)<15-.8*np.sin(np.clip((A.y-100)/100,0,1)*3.1)*2)&(A.y>104)&(A.y<212);A.lay(m,PE,.66-.030*(A.x-X)-.14*(np.abs(((A.x-X)%8)-4)<1)+.04*A.noise(3,6,s+5),PLN)
        for y,wd,hh in((208,22,10),(217,26,11),(98,21,8),(91,17,7)):A.lay((np.abs(A.x-X)<wd)&(A.y>=y)&(A.y<y+hh),PE,.80-.018*(A.x-X)-.05*(A.y-y),PLN)
        q=(np.abs(A.x-X)/6+np.abs(A.y-150)/10)<1;A.lay(N.binary_dilation(q,iterations=2),PE,.35,PLN);A.lay(q,GEM,.62-.06*(A.x-X)-.04*(A.y-150),hx('#174a62'),True)
    # arch
    q1,q2=np.hypot((A.x-cx)/84,(A.y-104)/76),np.hypot((A.x-cx)/51,(A.y-106)/46);a=(q1<1)&(q2>=1)&(A.y<92);th=np.degrees(np.arctan2(104-A.y,A.x-cx))
    A.lay(a,PE,.70-.0035*(A.x-cx)-.16*((th%20)<2.2)-.20*(q2<1.13)+.12*(q1>.93)+.04*A.noise(4,3,1),PLN)
    # crown of petals with a pearl
    for ang,L,wd in((-150,24,6),(-30,24,6),(-125,31,7),(-55,31,7),(-90,37,8)):
        t=math.radians(ang);dx,dy=A.x-cx,A.y-43;u=(dx*math.cos(t)+dy*math.sin(t))/L;v=-dx*math.sin(t)+dy*math.cos(t);k=(u>=0)&(u<=1)&(np.abs(v)<=wd*np.sin(np.pi*np.clip(u*.86+.12,0,1))**.8);A.lay(k,R('#a8588a #d685ad #f3b0c9 #ffd6df #fff1ee'),.38+.5*u-.014*dx,hx('#6b2f5f'),True)
    k=np.hypot(A.x-cx,A.y-41)<8;A.lay(k,GEM,.72-.055*(A.x-cx)-.06*(A.y-41),hx('#174a62'),True)
    al=A.d[...,3]>0;n=A.noise(2.6,2,2)
    for x,y,rx,ry in((62,92,16,7),(74,66,15,8),(196,88,15,7),(60,214,17,8),(202,216,18,8),(182,62,12,7)):A.leafy(al&(((A.x-x-n*2)/rx)**2+((A.y-y-n*2)/ry)**2<1))
    for x,y in((58,90),(70,68),(80,60),(200,86),(190,66),(54,212),(68,216),(206,214),(194,218)):A.flower(x,y,('#fffaf2','#e8d5e6','#ffd25e','#6b4a78'))
    k=o&(A.g[...,3]>0);A.g[k,:3]=(A.g[k,:3]*np.array([.30,.46,.50])).astype(int)   # a soft glow, not a floodlight
    A.save('entrance-royal-lake')
if __name__=='__main__':
    misty();hollow();lake()
    L=['entrance-misty-forest','entrance-firefly-hollow','entrance-royal-lake'];o=Image.new('RGB',(3*300*2,2*262*2),'#8fb56a')
    for i,n in enumerate(L):
        im=Image.open(f'out/{n}.png');q=Image.new('RGBA',(300,262),'#8fb56a');q.alpha_composite(im,(150-im.width//2,258-im.height));o.paste(q.resize((600,524),0).convert('RGB'),(i*600,0))
        g=Image.new('RGBA',(300,262),'#2a1236');g.alpha_composite(Image.open(f'out/{n}-glow.png'),(150-im.width//2,258-im.height));o.paste(g.resize((600,524),0).convert('RGB'),(i*600,524))
    o.save('/tmp/c.png')
