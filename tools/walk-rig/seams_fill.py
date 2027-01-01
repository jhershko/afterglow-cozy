"""Finds pinholes (3 pixels or fewer of ground showing between a wing and the body) in every walking picture and lists them in
rig.json as [trail level, flap frame, x, y] in wing-frame pixels. rig.js colors them with the wing outline. Run after build.py."""
from seams import *
LIMIT=3
if __name__=='__main__':
  for who,(f,design) in WHO.items():
    R=rig['faeries'][who];R['seamColor']=wf.DESIGNS[design]['line'];R['seams']={}
    for v in VIEWS:
      s=standing(f,v);w8=load(pic(f,'walk',v));g=np.vstack([load(pic(f,n,v)) for n in('wings','trail')]);R['seams'][v]=[]
      for c in range(9):
        b,dx,dy=(s,0,0) if c==0 else (w8[:,c*64-64:c*64],*R['wingRootOffset'][v][c-1]);out=[]
        for L in range(4):
          if c==0 and L==0:continue                                            # the approved standing picture stays untouched
          for k in range(32):
            o,m=compose(b,g[L*96:L*96+96,k*108:k*108+108],dx,dy,v);l,n=nd.label(m==0,four)
            for i in range(1,n+1):
              h=l==i
              if h.sum()>LIMIT:continue
              near=nd.binary_dilation(h,four)&~h
              if (m[near]==1).any() and (m[near]==2).any():out+=[[L,k,int(x)-2-dx,int(y)-4-dy] for y,x in zip(*np.where(h))]
        R['seams'][v].append(out)
      print(who,v,'pinhole pixels per pose',[len(a) for a in R['seams'][v]])
  save(rig)
