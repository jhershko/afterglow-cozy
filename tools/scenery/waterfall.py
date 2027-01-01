"""The waterfall at the top of the river: a mossy cliff, with the water in 12 pictures that repeat."""
from kit import *
WA=R('#33708f #3b90ab #45adbf #5fc7cb #97ddd3 #dbf6e4 #fbfff6');T=12;P=48;W,H=256,232;cx=128
def cliff():
    A=Art(W,H,9);n=A.noise(4,3,1);m=(np.abs(A.x-cx)<112+n*2)&(A.y>34+((A.x-cx)/70)**2*4)&(A.y<206-((np.abs(A.x-cx)-60).clip(0)/50)**2*12);A.lay(m,R('#3a2740 #4f3850 #674d62'),.5+.2*A.noise(3,2,4),SL)
    r=np.random.default_rng(7)
    for y in range(56,212,17):
        for s in(-1,1):
            for j,x in enumerate(range(54,116,21)):
                X=cx+s*(x+r.uniform(-4,4)+(y//17%2)*7);rx,ry=r.uniform(12,16),r.uniform(9.5,12.5)
                if abs(X-cx)+rx<124 and y<204-max(0,abs(X-cx)-70)*.3:A.stone(X,y+r.uniform(-3,3),rx,ry,r.random()<.4)
    top=(np.abs(A.x-cx)<116+n*2)&(A.y>22+2*A.noise(4,2,6))&(A.y<44+5*A.noise(3,3,7)+4*np.sin(A.x/9))&(np.abs(A.x-cx)>40);A.leafy(top,R('#4c6b44 #6b9347 #7da64a #8fb851 #a9cc66 #cbe08a'),hx('#3c5f45'),lift=.06)
    for s in(-1,1):
        for x,y,rx,ry in((70,92,15,8),(98,128,14,8),(64,160,13,8),(92,186,14,7)):
            k=A.noise(3,2,int(x));A.leafy((A.d[...,3]>0)&(((A.x-cx-s*x-k*2)/rx)**2+((A.y-y-k*2)/ry)**2<1))
    return A
base=cliff();pn=N.gaussian_filter(np.random.default_rng(3).normal(size=(P,W)),(7,1.1),mode='wrap');pn/=pn.std();fine=N.gaussian_filter(np.random.default_rng(5).normal(size=(P,W)),(3.2,.7),mode='wrap');fine/=fine.std();r=np.random.default_rng(11);puffs=[(cx+r.uniform(-66,66),r.uniform(200,214),r.uniform(6,12),r.uniform(0,6.28)) for _ in range(30)];puffs.sort(key=lambda p:p[1]);edge=base.noise(1.5,9,12)
for f in range(T):
    A=Art(W,H,9);A.d=base.d.copy();t=f/T;half=45+7*np.clip((A.y-40)/160,0,1)+edge*1.3;m=(np.abs(A.x-cx)<half)&(A.y>26)&(A.y<208)
    yi=(A.y.astype(int)-int(round(t*P)))%P;xi=A.x.astype(int);a=pn[yi,xi];b=fine[yi,xi];d=np.abs(A.x-cx)/half
    lev=.50+.10*a+.07*b-.16*(d>.90)+.10*np.clip((A.y-150)/60,0,1);lip=A.y<38;lev=np.where(lip,.40+.03*a+.30*(np.abs(A.y-36-1.2*np.sin(A.x/6+t*6.283))<1.3),lev);A.lay(m,WA,lev,hx('#2c4f70'))
    for x,y,w in((-30,96,9),(24,132,10)):                # rocks that split the water
        A.stone(cx+x,y,w,6,True);k=(np.abs(A.x-cx-x)<w+2)&(np.abs(A.y-y+6-.05*(A.x-cx-x)**2)<1.3);A.d[k]=[*WA[6],255]
    for x,y,rr,ph in puffs:                              # foam
        q=rr+1.6*math.sin(6.283*t+ph);Y=y-1.4*math.cos(6.283*t+ph);k=(((A.x-x)/q)**2+((A.y-Y)/(q*.66))**2<1);A.lay(k,WA,.90-.16*(A.x-x)/q-.30*(A.y-Y)/q,WA[4])
    al=A.d[...,3]>0;ring=al&~N.binary_erosion(al);low=ring&(A.y>196)&(np.abs(A.x-cx)<80);bad=ring&(lum(A.d)>105);A.d[bad&~low,:3]=hx('#33566a');A.d[low,:3]=WA[1]
    x0,x1=6,W-6;im=Image.fromarray(A.d.clip(0,255).astype('uint8')).crop((x0,18,x1,H-6));im.save(f'out/waterfall-{f+1:02d}.png')
print(im.size,im.getbbox())
