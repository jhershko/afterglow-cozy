"""Meadow flower patches, and pink blossom versions of the finished valley trees."""
import sys,os;sys.argv=['x'];from kit import *
GR=R('#2f5f4a #3f7f50 #5f9e50 #8cc062')
def patch(n,cols,line,seed,spots):
    A=Art(40,30,seed);r=np.random.default_rng(seed)
    for k in range(13):                                  # grass blades
        x=r.uniform(7,33);h=r.integers(5,11);l=r.uniform(-2.5,2.5);tip=.3
        for j in range(h):
            f=j/h;X=int(round(x+l*f*f));Y=25-j-int(abs(x-20)*.12);A.dot(X,Y,'#%02x%02x%02x'%tuple(GR[3 if f>.65 else 2 if f>.25 else 1]),False)
            for s in(-1,1):
                if A.d[Y,X+s,3]==0:A.dot(X+s,Y,'#%02x%02x%02x'%tuple(GR[0]),False)
    for x,y in spots:
        P={(0,-1):2,(-1,0):2,(1,0):1,(0,1):1,(0,0):3,(-1,-1):2,(1,-1):1,(-1,1):1,(1,1):0} if (x+y)%3 else {(0,-1):2,(-1,0):2,(1,0):1,(0,1):1,(0,0):3}
        for k in range(y+1,24):
            if A.d[k,x,3]==0:A.dot(x,k,'#3f7f50',False)
        for (a,b) in P:
            for i,j in((1,0),(-1,0),(0,1),(0,-1)):
                if (a+i,b+j) not in P:A.dot(x+a+i,y+b+j,line,False)
        for (a,b),c in P.items():A.dot(x+a,y+b,cols[c])
    al=A.d[...,3]>0;o=N.binary_dilation(al)&~al;A.d[o]=[*GR[0],255];A.save('meadow-'+n)
S=[(9,13),(15,8),(21,12),(27,7),(31,13),(14,17),(24,18),(20,5)]
patch('coral',['#c9415e','#f0607a','#ff8f93','#ffd25e'],'#70244a',1,S);patch('gold',['#c9822c','#f0b235','#ffd75a','#b5651f'],'#7a4532',2,[(x,y+(x%3)-1) for x,y in S]);patch('white',['#c9b3cf','#f0e2ea','#fffaf2','#ffc53d'],'#6b4a72',3,[(40-x,y) for x,y in S]);patch('pink',['#cc5c96','#f48cb8','#ffc0d8','#ffe07a'],'#7d2a5c',4,[(40-x,y+1-(x%2)) for x,y in S])
for src,dst in(('tree-mature-1','tree-blossom-1'),('tree-forked-1','tree-blossom-forked-1'),('tree-young-1','tree-blossom-young-1')):
    a=np.asarray(Image.open(f'/home/claude/afterglow-cozy/art/forest/{src}.png').convert('RGBA')).astype(int).copy();r,g,b=a[...,0],a[...,1],a[...,2];y=np.mgrid[:a.shape[0],:a.shape[1]][0]
    m=(a[...,3]>0)&((g>r+6)|(b>r+12))&(y<a.shape[0]*(.49 if 'forked' in src else .66));L=lum(a.astype(float));v=L[m];lo,hi=np.percentile(v,2),np.percentile(v,98);t=np.clip((L-lo)/(hi-lo),0,.999);P=np.r_[[PL],PINK[:6]];i=(t**.85*7).astype(int).clip(0,6);a[m,:3]=P[i][m]
    al=a[...,3]>0;e=al&~N.binary_erosion(al)&m;a[e&(lum(a)>100),:3]=PL;Image.fromarray(a.astype('uint8')).save(f'out/{dst}.png');print(dst,a.shape[1],a.shape[0])
o=Image.new('RGBA',(430,215),'#8fb56a');x=2
for n in('tree-blossom-1','tree-blossom-forked-1','tree-blossom-young-1'):i=Image.open(f'out/{n}.png');o.alpha_composite(i,(x,178-i.height));x+=i.width+4
for k,n in enumerate(('coral','gold','white','pink')):o.alpha_composite(Image.open(f'out/meadow-{n}.png'),(10+k*44,184))
o.resize((1720,860),0).convert('RGB').save('/tmp/c.png')
