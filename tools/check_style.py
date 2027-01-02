"""The numbers in dna.md. usage: python3 check_style.py picture.png ...   Pictures must be at game size."""
import sys,glob,numpy as np
from PIL import Image
from scipy import ndimage as N
def check(f,k=12):
    a=np.asarray(Image.open(f).convert('RGBA')).astype(int);m=a[...,3]>0;L=np.where(m,a[...,:3]@np.array([.3,.59,.11]),0);ch=np.zeros(m.shape);ct=np.zeros(m.shape);lone=m.copy()
    for ax in(0,1):
        d=np.abs(np.diff(L,axis=ax))>=8;o=(m[1:]&m[:-1]) if ax==0 else (m[:,1:]&m[:,:-1]);z=[(0,0),(0,0)];z[ax]=(0,1);ch+=np.pad(d&o,z);ct+=np.pad(o,z)
        for s in(1,-1):lone&=(np.abs(np.roll(L,s,ax)-L)>=8)&np.roll(m,s,ax)
    r=[ch[y:y+k,x:x+k].sum()/ct[y:y+k,x:x+k].sum() for y in range(0,m.shape[0]-k+1,4) for x in range(0,m.shape[1]-k+1,4) if ct[y:y+k,x:x+k].sum()>1.7*k*k];r=np.array(r)
    F=np.where(m,L,L[m].mean());ok=N.binary_erosion(m,np.ones((3,3)),border_value=0);gx=N.sobel(F,1)*ok;gy=N.sobel(F,0)*ok;g=lambda v:N.gaussian_filter(v,2.);A,B,D=g(gx*gx),g(gx*gy),g(gy*gy);e=A+D;c=np.average((np.sqrt((A-D)**2+4*B*B)/(e+1e-6))[ok],weights=np.minimum(e[ok],3000))
    return ch.sum()/ct.sum()*100,(r<.15).mean()*100 if len(r) else 0,(r>.55).mean()*100 if len(r) else 0,lone.sum()/m.sum()*100,c
if __name__=='__main__':
    for f in sys.argv[1:]:print('%-42s change %3.0f%%  empty squares %3.0f%%  packed squares %3.0f%%  lone pixels %4.1f%%  direction %.2f'%((f[-40:],)+check(f)))
