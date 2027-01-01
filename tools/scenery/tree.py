from kit import *
A=Art(520,450,5);cx=258
# roots, trunk and limbs
for P,Q in [([(cx-20,372),(cx-62,404),(cx-112,419)],[17,9,2.5]),([(cx+22,374),(cx+66,404),(cx+118,417)],[17,9,2.5]),([(cx-10,380),(cx-36,418),(cx-66,432)],[16,8,2.5]),([(cx+12,382),(cx+38,418),(cx+72,431)],[16,8,2.5]),([(cx,385),(cx+2,420),(cx-4,437)],[15,9,3])]:A.trunk(P,Q,k=P[0][0]%7)
for P,Q in [([(cx-6,290),(cx-60,232),(cx-132,190),(cx-178,160)],[24,15,10,6]),([(cx+8,286),(cx+66,232),(cx+138,196),(cx+186,164)],[24,15,10,6]),([(cx-2,270),(cx-26,200),(cx-50,120)],[20,13,7]),([(cx+6,266),(cx+40,196),(cx+58,120)],[18,12,7])]:A.trunk(P,Q,k=P[1][0]%5)
A.trunk([(cx+1,398),(cx-3,356),(cx+4,310),(cx,262)],[36,32,28,30],k=2)
for P,Q in [([(cx-20,366),(cx-34,404),(cx-78,430)],[17,11,3]),([(cx+24,368),(cx+40,404),(cx+90,428)],[17,11,3]),([(cx+2,372),(cx-4,410),(cx-16,436)],[19,13,4]),([(cx+12,380),(cx+22,414),(cx+38,437)],[13,9,3.5])]:A.trunk(P,Q,k=4,open_top=True)
# a heart shaped hollow
hy,hxx=330,cx+1;u=(A.x-hxx)/13;v=(hy-A.y)/13;m=(u*u+v*v-1)**3-u*u*v**3<=0;A.lay(N.binary_dilation(m,iterations=3),BARK,.72-.02*(A.x-hxx)-.016*(A.y-hy),BL);A.lay(m,R('#2b1430 #3d1c3c #55284a'),.9-.03*(hy+14-A.y),BL)
# moss on the roots
n=A.noise(3,2,2);al=A.d[...,3]>0
for x,y,rx,ry in((cx-58,397,26,7),(cx+70,401,24,7),(cx-22,402,18,8),(cx+30,407,15,7)):A.leafy(al&(((A.x-x-n*2)/rx)**2+((A.y-y-n)/ry)**2<1))
# crown, back to front
C=[(cx-60,92,74,54),(cx+66,90,76,54),(cx,62,84,50),(cx-176,176,66,50),(cx+182,178,66,50),(cx-128,120,76,56),(cx+134,122,76,56),(cx-196,208,48,34),(cx+202,210,46,34),(cx-96,186,64,46),(cx+100,188,64,46),(cx-2,128,92,60),(cx-150,222,46,30),(cx+154,224,46,30),(cx-52,214,52,36),(cx+54,216,52,36),(cx,190,62,42),(cx-4,234,34,22)]
A.crown(C,glow=.05)
# hanging strands of blossom
r=np.random.default_rng(3)
for x,y,L in((-214,234,44),(-186,244,62),(-160,248,40),(-128,246,58),(-96,236,36),(-70,246,46),(72,248,44),(100,236,34),(130,248,60),(160,250,42),(188,246,64),(216,234,42)):
    L=int(L*.8);n=L//4
    for k in range(n):                               # small round blossoms, fewer and smaller toward the tip
        f=k/n;Y=y-6+k*4;wd=5.2*(1-f)**.7
        for X in ([x-wd*.55,x+wd*.55] if wd>2.6 else [x]):
            X+=cx+r.uniform(-.7,.7);rr=2.5 if f<.55 else 1.9 if f<.85 else 1.3;q=np.hypot(A.x-X,A.y-Y);m=q<=rr
            if A.d[int(Y),int(X),3]==0 or f>.1:A.lay(m,PINK,.66-.16*(A.x-X)/rr-.16*(A.y-Y)/rr,PINK[0],True)
al=A.d[...,3]>0;o=N.binary_dilation(al)&~al;A.d[o]=[*PL,255]
# white star blossoms that glow most
for _ in range(40):
    c=C[r.integers(5,18)];a,q=r.uniform(0,6.28),r.uniform(0,.8);x,y=c[0]+c[2]*q*math.cos(a),c[1]+c[3]*q*math.sin(a)
    if A.d[int(y),int(x),3]:A.flower(x,y)
b=A.save('blossom-tree-great');im=Image.open('out/blossom-tree-great.png');q=Image.new('RGBA',(im.width+70,im.height+10),'#8fb56a');q.alpha_composite(im,(5,5));f=Image.open('/home/claude/afterglow-cozy/art/faerie-1/front.png').convert('RGBA');q.alpha_composite(f,(im.width+10,im.height-60));q.resize((q.width*3,q.height*3),0).convert('RGB').save('/tmp/c.png')
