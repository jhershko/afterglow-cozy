"""Looks at every possible body + wings picture (all poses, all flap frames, all trail levels) for tiny holes and stray specks."""
import sys,os,collections;sys.dont_write_bytecode=True
import json,numpy as np;from scipy import ndimage as nd
from build import *
rig=json.load(open(RIG))
four=nd.generate_binary_structure(2,1);eight=np.ones((3,3))
def compose(b,w,dx,dy,view):
    o=np.zeros((110,112,4),'uint8');who=np.zeros((110,112),int)           # ground line at row 88, x center 56
    def put(p,x,y,n):
        h,k=p.shape[:2];m=p[...,3]>0;o[y:y+h,x:x+k][m]=p[m];who[y:y+h,x:x+k][m]=n
    A=[(w,2+dx,4+dy,2),(b,24,12,1)]
    for q in (A if view!='back' else A[::-1]):put(*q)
    return o,who
def small(mask,limit,st):
    l,n=nd.label(mask,st);s=nd.sum(mask,l,range(1,n+1)) if n else [];return [(int(z),*[int(c) for c in nd.center_of_mass(l==i+1)]) for i,z in enumerate(s) if z<=limit]
if __name__=='__main__':
  for who,(f,_) in WHO.items():
    for v in VIEWS:
      s=standing(f,v);w8=load(pic(f,'walk',v));g=np.vstack([load(pic(f,n,v)) for n in('wings','trail')])
      bodies=[(s,0,0)]+[(w8[:,i*64:i*64+64],*rig['faeries'][who]['wingRootOffset'][v][i]) for i in range(8)]
      H=np.zeros((9,4),int);S=H.copy();low=0;eh=collections.Counter();es=collections.Counter()
      for c,(b,dx,dy) in enumerate(bodies):
        for L in range(4):
          for k in range(32):
            o,m=compose(b,g[L*96:L*96+96,k*108:k*108+108],dx,dy,v)
            h=small(~nd.binary_propagation(np.pad(np.zeros((108,110),bool),1,constant_values=1)&(m==0),mask=m==0,structure=four)&(m==0),6,four)
            p=small(m==1,4,eight)+small(m==2,4,eight);H[c,L]+=len(h);S[c,L]+=len(p)
            for z in h:eh[(c,z)]+=1
            for z in p:es[(c,z)]+=1
            low=max(low,np.where((m==2).any(1))[0].max())
      print(who,v,'| tiny holes, rows = trail level, columns = stand + 8 walk frames\n',H.T,'\n specks\n',S.T,'\n lowest wing row',low,'(ground line 88)');print('  ',eh.most_common(8),'\n  ',es.most_common(8))
