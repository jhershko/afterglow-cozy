"""Shortens a sprite to match its front view by removing whole rows, only where neighboring rows are nearly the same.
Nothing is resized, so every pixel stays crisp. Each plan entry is (first row, last row, how many to remove)."""
import numpy as np
from PIL import Image
PLAN={
 'him-side':[(2,21,2),(30,38,4),(23,26,1),(42,51,4),(53,56,1),(57,60,1),(62,65,1)],
 'him-back':[(2,20,2),(31,38,4),(23,29,1),(42,50,4),(53,56,1),(58,65,2)],
 'her-side':[(2,21,1),(29,36,3),(43,53,6),(55,59,3)],
 'her-back':[(2,10,1),(16,34,5),(36,39,1),(43,52,2),(54,58,2)]}
def remove(a,lo,hi,k):
    """Finds the k rows between lo and hi whose removal leaves the least visible seams."""
    v=a.astype(float);v[...,:3]*=v[...,3:]/255;D=lambda i,j:np.abs(v[i]-v[j]).sum()
    best={(lo-1,0):(0,())}
    for i in range(lo,hi+2):
        for g in range(0,4):
            j=i-1-g
            for r in range(k+1):
                if (j,r) in best and r+g<=k and j>=lo-1:
                    c=best[(j,r)][0]+(D(j,i)-min(D(q,q+1) for q in range(j,i)) if g else 0)+g*g*30
                    if (i,r+g) not in best or c<best[(i,r+g)][0]:best[(i,r+g)]=(c,best[(j,r)][1]+tuple(range(j+1,i)))
    return best[(hi+1,k)][1]
h=lambda c:tuple(int(c[i:i+2],16) for i in (1,3,5))
for n,plan in PLAN.items():
    a=np.asarray(Image.open(n+'.png').convert('RGBA'));gone=[r for lo,hi,k in plan for r in remove(a,lo,hi,k)];b=np.delete(a,gone,0).copy()
    if n=='her-side':                                                   # the yellow underskirt becomes coral
        for y in range(34,b.shape[0]):
            for x in range(b.shape[1]):
                r,g,bl,al=map(int,b[y,x])
                if al and r>170 and g>100 and bl<90 and r-bl>110:b[y,x,:3]=h('#ff8a7d') if g>165 else h('#e55b66')
                elif al and 150<r<215 and 85<g<130 and bl<75:b[y,x,:3]=h('#b23a58')
    Image.fromarray(b,'RGBA').save(n+'-fit.png');print(n,a.shape[0],'to',b.shape[0],'rows; removed',sorted(gone))
