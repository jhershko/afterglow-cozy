from acorn_options import *
wood=ramp('#4a2b30 #6a3f38 #8a5740 #a8734c #c4935f')
def clampm(m):return m
def A():                                            # mossy old acorn
    d,g=blank(),blank();s=base(ramp('#a97f63 #c49a74 #d9b489 #e8cb9f #f3deb4 #f9ebc8'),hx('#6b4048'));put(d,s,OX,OY)
    m=mound(3,h=12);blob(d,m,mossR,hx('#2f4c40'),seed=5,sc=1.6);foot(d,m)
    put(d,s,OX,OY,door)
    R=ramp('#54292f #713a36 #8d4c3b #a86243 #c27d50 #d99c68')
    hw=lambda t:70*math.sin(min(1,t/.86)*math.pi/2)**.62*(1 if t<.86 else 1-.1*((t-.86)/.14)**2)
    stroke(d,[(CX+40,62),(CX+41,46),(CX+44,34)],[6,5,5],wood,hx('#3f2530'));
    for a in range(-5,6):                           # open chimney top
        for b in range(-2,3):
            e=(a/5.4)**2+(b/2.4)**2
            if e<=1.1:d[31+b,CX+44+a]=[*(wood[3] if e>.5 else hx('#34202b')),255]
    roof(d,40,112,hw,0,8,lambda t,u,r:R,hx('#43222c'),per=13,seed=4)
    stroke(d,[(CX,46),(CX-2,34),(CX-7,25)],[6,4.2,3.6],wood,hx('#3f2530'))
    yy,xx=np.mgrid[:H,:W];n=N.gaussian_filter(rng(8).normal(size=(H,W)),(1.6,1.6));n/=n.std();al=d[...,3]>0
    drape=53+3.5*np.sin(xx*.19+.6)+2.5*np.sin(xx*.43+1)+((xx-CX)/12.)**2*1.0
    m=al&(yy>40)&(yy<drape+n*2.2)&(np.abs(xx-CX)<62)&(xx<CX+32);m|=al&(((xx-(CX-46))/15)**2+((yy-98-n*2)/7.5)**2<1)&(yy<112);m|=al&(((xx-(CX+50))/13)**2+((yy-90-n*2)/8)**2<1)
    m=N.binary_opening(m,iterations=1);blob(d,m,mossR,hx('#2f4c40'),sc=1.6);stroke(d,[(CX,44),(CX-2,34),(CX-7,25)],[5,4.2,3.6],wood,hx('#3f2530'))
    P=[hx('#d5dcff'),hx('#9aa9ee'),hx('#3e4f86'),hx('#ffd257')]
    for x,y,b in((-33,58,1),(-20,48,0),(-9,55,1),(12,50,1),(24,57,0),(-50,97,1),(-41,101,0),(49,89,1),(56,93,0)):flower(d,CX+x,y,g,P,b)
    eave(d,s);panes(g,d,s);return finish(d,g,lambda c,y:hx('#2f4c40') if c[1]>c[0] else hx('#43222c') if y<112 else hx('#6b4048'))
def Bb():                                           # autumn leaves
    d,g=blank(),blank();s=base(ramp('#9c6a5c #b98470 #d3a486 #e6c19f #f3d9b8 #fae9cd'),hx('#6a3a48'));put(d,s,OX,OY)
    gold=ramp('#a8552e #cb7a30 #e59c3a #f5bd4e #fcd977');org=ramp('#8f3a2e #b64f30 #d96b36 #ee8a45 #f9ae66');red=ramp('#6a2338 #8c2f3e #ad3f43 #c9574c #e07a5e');plum=ramp('#4b2142 #67304f #83405a #9f5566 #bb7278')
    K=[gold,gold,org,org,red,red,plum]
    def rm(t,u,r):return K[int(np.clip(t*6.2+r.uniform(-1.1,1.1),0,6))]
    hw=lambda t:3+67*(1-(1-min(1,t))**1.75)*(1 if t<.9 else 1-.05*((t-.9)/.1)**2)
    roof(d,30,112,hw,0,9,rm,hx('#4a1f35'),per=10,shape='leaf',dip=8,seed=11,hmul=2.1)
    stroke(d,[(CX,37),(CX,30),(CX+3,23)]+spiral(CX+9,23,6,5.2,math.pi,1),[4,3.2,2.6]+[2.2-k*.05 for k in range(24)],wood,hx('#3f2530'))
    # leaves piled at the foot
    r=rng(5)
    m=mound(4,h=8,rag=1.5);d[m]=[*red[1],255];foot(d,m);ys,xs=np.where(m);o=np.argsort(ys+r.uniform(-3,3,len(ys)))
    for k in o[::max(1,len(o)//46)]:
        y,x=ys[k],xs[k];c=K[r.integers(0,7)];w=r.uniform(3.4,4.6);q=r.uniform(-.5,.5)
        for a in range(-5,6):
            for b in range(-4,5):
                e=abs(a)/w+abs(b-a*q)/2.6
                if e<=1.35 and y+b<=188 and 0<=x+a<W and abs(x+a-CX)>20:d[y+b,x+a]=[*(hx('#4a1f35') if e>1 else c[1] if abs(b-a*q)<.5 else c[3] if b<a*q else c[2]),255]
    put(d,s,OX,OY,door)
    eave(d,s);panes(g,d,s)
    y,x=np.mgrid[:H,:W];v=d[...,:3];edge=(y<108)&(v[...,0]>235)&(v[...,1]>165)&(v[...,2]<130);g[edge]=d[edge]
    return finish(d,g,lambda c,y:hx('#4a1f35') if y<114 else hx('#6a3a48'))
def C():                                            # twilight, tall bent tip
    d,g=blank(),blank();s=base(ramp('#7f7a8c #a19bab #bfb9c2 #d6d2d3 #e8e6e1 #f5f3ea'),hx('#4b4560'),frame=ramp('#2b3350 #3d4a6c #546687 #7187a4'),doorR=ramp('#232c48 #31405f #42577a #587296 #7690b0'));put(d,s,OX,OY)
    st=crop('blossom.png',lambda a,y,x:(y>136)&(abs(a[...,0]-a[...,2])<34)&((x<52)|(x>96)));st[...,:3]=np.where(st[...,3:]>0,(st[...,:3]*np.array([.80,.88,1.08])).clip(0,255),0).astype(int);l,q=st.copy(),st.copy();l[:,75:]=0;q[:,:75]=0;t=blank();put(t,l,CX-74+9,188-170);put(t,q,CX-74-9,188-170);m=t[...,3]>0;put(d,t,0,0);foot(d,m);put(d,s,OX,OY,door)
    K=[ramp('#15294a #1c3a5e #265073 #356a8a #4d88a0'),ramp('#1c3157 #27476f #356189 #4a7ea2 #6a9db8'),ramp('#33406e #495a8b #6679a6 #889abd #acb9d0'),ramp('#6a5377 #8d6c8a #b0889a #cfa6a7 #e8c5b6'),ramp('#a8655f #c98370 #e3a284 #f3bf9c #fcdab9')]
    def rm(t,u,r):return K[int(np.clip(t*4.7+r.uniform(-.35,.35),0,4))]
    hw=lambda t:2.5+30*t+39*t**3.2
    gold=[hx('#ffe08a'),hx('#f2c25e'),hx('#d09a48')]
    roof(d,17,112,hw,24,10,rm,hx('#1d2244'),per=10,shape='round',dip=8,seed=2,rim=gold,glow=g,hmul=1.8)
    stroke(d,[(CX+16,27),(CX+23,19),(CX+29,17),(CX+33,20)],[3.4,2.4,1.7,1.1],K[0][1:],hx('#1d2244'))
    for y,x in zip(*np.where((np.mgrid[:H,:W][0]<30)&(g[...,3]>0))):g[y,x]=0
    sx,sy=CX+33,31
    for y in range(22,25):d[y,sx]=[*hx('#8a6b3e'),255]
    star=["...#...","...#...","#######",".#####.","..###..",".##.##.",".#...#."]
    for j,l in enumerate(star):
        for i,c in enumerate(l):
            if c=='#':
                for ax,ay in((1,0),(-1,0),(0,1),(0,-1)):
                    Y,X=sy-6+j+ay,sx-3+i+ax
                    if not(0<=j+ay<7 and 0<=i+ax<7 and star[j+ay][i+ax]=='#'):d[Y,X]=[*hx('#7a5230'),255];g[Y,X]=0
    for j,l in enumerate(star):
        for i,c in enumerate(l):
            if c=='#':p=hx('#fff0b0') if i+j<7 else hx('#f7cf68');d[sy-6+j,sx-3+i]=[*p,255];g[sy-6+j,sx-3+i]=[*p,255]
    eave(d,s);panes(g,d,s);return finish(d,g,lambda c,y:hx('#1d2244') if y<114 else hx('#4b4560'))
def D():                                            # young green spring acorn
    d,g=blank(),blank();s=base(ramp('#9a8a58 #b7a66c #d0c185 #e2d69f #eee6b9 #f7f2d2'),hx('#55502f'));put(d,s,OX,OY)
    K=ramp('#1f4f50 #2b6a60 #3c866c #58a279 #7fbd88 #aed69d')
    hw=lambda t:69*math.sin(min(1,t/.9)*math.pi/2)**.8*(1 if t<.9 else 1-.08*((t-.9)/.1)**2)
    roof(d,32,112,hw,0,7,lambda t,u,r:K,hx('#173f45'),per=10,shape='round',dip=8,seed=6,hmul=1.8)
    gr=ramp('#2f6a4c #43874f #66a457 #8fc166')
    stroke(d,[(CX,40),(CX-1,28),(CX+4,18)],[4,3,2.6],gr,hx('#173f45'))
    for sgn in(-1,1):                               # two young leaves at the crown
        for k in range(0,23):
            t=k/22;w=5.2*math.sin(math.pi*min(1,t*.93+.05))**.8;x=CX+(0 if sgn<0 else 2)+sgn*(2+k);y=27-10*math.sin(t*2.3)+ (0 if sgn<0 else 2)
            for b in range(int(-w),int(w)+1):
                Y=int(round(y+b));e=abs(b)>=int(w) or k in(0,22);d[Y,int(x)]=[*(hx('#173f45') if e else gr[1] if abs(b)<.5 else gr[3] if b<0 else gr[2]),255]
    # garland of white blossoms along the brim, leaves between
    P=[hx('#fffdf2'),hx('#ffdfe6'),hx('#6d7a55'),hx('#ffc94a')]
    xs=list(range(-60,61,10))
    for i,x in enumerate(xs):
        y=int(111+6*(1-(x/66)**2)-2);
        for lx in range(-5,6):
            for ly in range(-2,3):
                if abs(lx)/5.5+abs(ly)/2.6<=1:
                    Y,X=y+ly+(1 if i%2 else -1),CX+x+5+lx
                    if X<CX+62:d[Y,X]=[*(hx('#173f45') if abs(lx)/5.5+abs(ly)/2.6>.7 else gr[2] if ly<1 else gr[1]),255]
    for i,x in enumerate(xs):
        y=int(111+6*(1-(x/66)**2)-2)+(1 if i%2 else -1);flower(d,CX+x,y,g,P,1)
    m=mound(9,h=11,rag=3.2);blob(d,m,gr,hx('#1f4a44'),seed=2,sc=1.2);foot(d,m)
    for x,y,b in((-46,178,1),(-34,183,0),(-28,179,1),(31,181,1),(41,179,0),(49,177,1)):flower(d,CX+x,y,g,P,b)
    put(d,s,OX,OY,door);eave(d,s);panes(g,d,s);return finish(d,g,lambda c,y:hx('#173f45') if y<116 or c[1]>c[0]+14 else hx('#55502f'))
if __name__=='__main__':
    o=Image.new('RGB',(W*5*2,H*5*2))
    for n,(k,f) in enumerate((('a',A),('b',Bb),('c',C),('d',D))):
        d,g=f();im=Image.fromarray(d.clip(0,255).astype('uint8'),'RGBA');gl=Image.fromarray(g.clip(0,255).astype('uint8'),'RGBA');bx=im.getbbox();m=max(CX-bx[0],bx[2]-CX);bx=(CX-m,bx[1],CX+m,bx[3]);im.crop(bx).save(f'acorn-{k}.png');gl.crop(bx).save(f'acorn-{k}-glow.png');print(k,bx[2]-bx[0],bx[3]-bx[1])
        q=Image.new('RGBA',im.size,'#8fb56a');q.alpha_composite(im);o.paste(q.resize((W*5,H*5),0).convert('RGB'),(n%2*W*5,n//2*H*5))
    o.save('c.png')
