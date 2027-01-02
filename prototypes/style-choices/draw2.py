import sys;sys.path.insert(0,'/tmp/style/opt')
from draw import *
def crown_masks(parts,w,h,bump,seed):
    g=np.random.default_rng(seed);yy,xx=grid(w,h);out=[]
    for X,Y,rx,ry in parts:
        a=np.arctan2((yy-Y)/ry,(xx-X)/rx);n=max(7,int(round(np.pi*(rx+ry)/bump)));r=np.hypot((xx-X)/rx,(yy-Y)/ry);out.append(r<(.9+.1*abs(np.sin(a*n/2+g.uniform(0,3)))**.6))
    return out
def leafy(parts,col,seed,w=150,h=116,tip=9,rows=3):
    """A: soft masses. Plain light tops; along the lower edge of each mass hang a few rows of round leaves, the way petals hang on the roof."""
    g=np.random.default_rng(seed);yy,xx=grid(w,h);M=crown_masks(parts,w,h,tip,seed);k=np.full((h,w),-1.);top=len(col)-1;al=np.zeros((h,w),bool)
    for (X,Y,rx,ry),m in zip(parts,M):
        und=al&~m&N.binary_dilation(m,iterations=3);k[und]=np.maximum(k[und]-1,1)
        glob=-(X-w/2)/(w/2)*.5-(Y-h*.45)/h*1.5;k[m]=min(top-1,top-2+glob*.9);hi=m&(((xx-X+rx*.24)/(rx*.62))**2+((yy-Y+ry*.34)/(ry*.5))**2+.16*np.sin(np.arctan2(yy-Y+ry*.34,xx-X+rx*.24)*9+X)<1);k[hi]+=1
        for r in range(rows):                                                                         # hanging leaf tips, lowest row last so the upper ones overlap it
            rr=rows-1-r;v=.62-.3*(rows-1-r)+.0;s=.98-.13*rr;n=max(3,int(round(rx*2*s/tip)))
            for i in range(n):
                a=np.pi*(.06+.88*(i+.5*(r%2)*.9+.3)/n);px=X+np.cos(a)*rx*s*.98;py=Y+np.sin(a)*ry*(s-.02)-rr*1.5+g.uniform(-1,1);d=((xx-px)/(tip*.56))**2+((yy-py+tip*.2)/(tip*.62))**2;leaf=(d<1)&m;low=leaf&(yy>py-tip*.1)
                base=top-2.2+glob*.9-(2-rr)*.55-np.clip((px-X)/rx,-.3,1)*.9;k[leaf]=np.clip(base,1.6,top);e=rim(leaf)&(yy>py-tip*.25);k[e]=np.maximum(base-1.7,1);l=leaf&~rim(leaf)&np.roll(e,-1,0)&(xx<px+1);k[l]=min(top,base+1)
        k[rim(m)]=1;al|=m
    k[rim(al)]=0;o=np.zeros((h,w,4));o[al,:3]=col[np.clip(np.round(k[al]),0,top).astype(int)];o[al,3]=255;return o
def roof(col,seed,w=150,h=116,rows=5,big=21,rx=66,y1=100):
    """B: the whole crown is one round dome of big hanging leaves, exactly like the Blossom cottage's roof."""
    g=np.random.default_rng(seed);S=Sheet(w,h);cx=w/2
    for r in range(rows-1,-1,-1):
        v=(r+1)/rows;y=12+(y1-14)*v**.86;half=rx*np.sin(min(1,v*.93+.07)*np.pi/2)**.8*(1 if v<.99 else .93);half=max(half-big*.36,0);n=max(1,int(round(half*2/(big*.78)))+1)
        for i in sorted(range(n),key=lambda i:-abs(i-(n-1)/2)):
            s=0 if n==1 else i/(n-1)*2-1;x=cx+s*half+g.uniform(-1,1);ang=90-s*(38-10*v);S.petal(g,x,y-4*abs(s)**2*(2-v)+g.uniform(-1,1),ang,big*1.5,big*g.uniform(.94,1.08),.5-.8*s-.25*v,lip=2.6,veins=3,line=1.,shadow=2,streaks=.55)
    k=S.k.copy();al=k>=0;k[rim(al)]=0;t=len(col)-1;q=np.where(k<=1.5,k,1+(k-1)*(t-1)/8);o=np.zeros((h,w,4));o[al,:3]=col[np.clip(np.round(q[al]),0,t).astype(int)];o[al,3]=255;return o
def dome(col,seed,w=150,h=116,spots=True):
    """C: a smooth dome like the Toadstool's cap: rounded light, a few big blossoms or leaf sprigs, and a scalloped edge."""
    g=np.random.default_rng(seed);yy,xx=grid(w,h);cx,cy=w/2,70.;rx=67.;top=len(col)-1
    up=((xx-cx)/rx)**2+((yy-cy)/60)**2<1;edge=cy+17*np.sqrt(np.clip(1-((xx-cx)/rx)**2,0,1))+3.6*abs(np.sin((xx-cx)*np.pi/15+np.pi/2))**.7+2;m=(up&(yy<=cy))|((yy>cy)&(yy<edge)&(abs(xx-cx)<rx-.5))
    nx=(xx-cx)/rx;ny=(yy-cy-14)/78;s=nx*.5+ny*.75+.5+N.gaussian_filter(g.normal(size=(h,w)),(2.4,6))*.35;f=np.select([s<-.03,s<.2,s<.5,s<.78],[top-1,top-2,top-3,top-4],top-4.6);k=np.where(m,np.maximum(f,1.6),-1)
    hi=m&(((xx-cx+20)/17)**2+((yy-32)/8)**2<1);k[hi]=top;P=[]
    for X,Y,R in((75,30,7),(45,42,6),(101,45,7),(70,58,8),(30,64,6),(119,68,5.5),(94,74,6.5),(52,78,6),(122,48,0)):
        if not R:continue
        for j in range(5):
            a=-np.pi/2+j*2*np.pi/5+.15;d=((xx-X-np.cos(a)*R*.56)/(R*.5))**2+((yy-Y-np.sin(a)*R*.5)/(R*.44))**2<1;b=min(top,k[int(Y),int(X)]+1.3);k[d&m]=b;e=rim(d)&(yy>Y-R*.2)&m;k[e]=max(1.5,b-2.3)
        c_=((xx-X)**2+(yy-Y)**2)<(R*.27)**2;k[c_]=max(1.5,k[int(Y),int(X)]-1.5)
    k[rim(m)]=0;o=np.zeros((h,w,4));o[m,:3]=col[np.clip(np.round(k[m]),0,top).astype(int)];o[m,3]=255;return o
def trunk2(seed=1,w=104,h=92):return trunk(w,h,13,12.5,22,seed,limbs=(((46,44),(20,2),6.5,4.5),((60,44),(86,2),6.5,4.5)))
def tree2(kind,col,seed=1):
    c=np.zeros((184,150,4));put(c,trunk2(seed),23,92)
    if kind=='A':o=leafy([(75,34,35,27),(37,56,30,24),(113,58,30,24),(75,60,36,27),(48,82,27,18),(103,84,28,18)],col,seed)
    if kind=='B':o=roof(col,seed)
    if kind=='C':o=dome(col,seed)
    put(c,o,0,4 if kind!='C' else 12);return c
def scene(rows,f,w=660,h=392,z=3):
    G=Image.open('/tmp/style/after/d.png').convert('RGB').resize((980,551),0).crop((600,370,900,540));W=Image.new('RGB',(w,h))
    for X in range(0,w,300):
        for Y in range(0,h,170):W.paste(G if (X//300+Y//170)%2 else G.transpose(0),(X,Y))
    c=np.dstack([np.asarray(W).astype(float),np.full((h,w),255.)])
    for o,x,y in rows:put(c,o,x,y)
    Image.fromarray(c[...,:3].clip(0,255).astype('uint8')).resize((w*z,h*z),0).save(f)
art=lambda n:np.asarray(Image.open('/tmp/style/branch/art/'+n+'.png').convert('RGBA')).astype(float)
if __name__=='__main__':
    R=[(art('village/cottage-blossom'),8,14),(art('village/cottage-toadstool'),4,222)]
    for i,k in enumerate('ABC'):R+=[(tree2(k,GREEN,1+i),172+i*160,2),(tree2(k,PINK,4+i),172+i*160,200)]
    scene(R,'/tmp/style/opt/trees.png')
