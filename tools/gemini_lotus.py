"""Makes the royal lake entrance from Gemini's calm lotus (art/source/gemini/7-royal-lake-calm.png), which is already on the game's pixel grid.
It slides the big lily pad up until it touches the doorway, and saves three pictures: the whole thing, the front layer (the flower without the mist in
its doorway, so a faerie walks in behind the petals), and the night glow. usage: python3 tools/gemini_lotus.py"""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
from gemini_grid import read,unfringe,calm
from declutter import join
LUM=np.array([.3,.59,.11])
o=read(R+'/art/source/gemini/7-royal-lake-calm.png',4);o,k=unfringe(o,[(lambda n:n[0]>n[1]+25,(112,38,76)),(lambda n:n[2]>n[1]+4 and n[1]>120,(112,38,76)),(lambda n:True,(44,92,78))]);o=calm(o,40);print('fringe',k)
H,W=o.shape[:2];yy,xx=np.mgrid[0:H,0:W];c=o[...,:3];al=o[...,3]>0;green=al&(c[...,1]>c[...,0]+4)
pad=al&(yy>189)&(xx<126)&(c[...,0]<=c[...,1]+8);lab,n=N.label(pad);pad=lab==lab[215,70];assert pad.sum()>2000
mist=green&~pad&(xx>78)&(xx<134)&(yy>106)&(yy<200);l2,_=N.label(mist);mist=N.binary_fill_holes(l2==l2[150,105])
UP=12;q=np.zeros_like(o);fl=pad.copy();fo=o.copy();X0,X1=np.nonzero(pad.any(0))[0][[0,-1]];fl[:,X0:X1+1]=pad[:,X0:X1+1][:,::-1];fo[:,X0:X1+1]=o[:,X0:X1+1][:,::-1]      # mirrored, so its notch points away from the doorway
ys,xs=np.nonzero(fl);rest=al&~pad;q[rest]=o[rest]
box=(xx>82)&(xx<126)&(yy>178)&(yy<202);rest&=~(box&~mist&~green&~N.binary_opening(rest&~mist&~green,np.ones((3,3))))      # the thin line along the bottom of the doorway
under=np.zeros((H,W),bool);under[ys-UP,xs]=1;t=under&~(rest&~mist);p=np.zeros_like(o);p[ys-UP,xs]=fo[ys,xs];q[t]=p[t]      # the pad goes in front of the mist and behind the petals
front=rest&~mist&~green;leaf=rest&green&~mist;l3,_=N.label(front);front=l3==np.bincount(l3[front]).argmax()
f=np.zeros_like(o);f[front]=o[front];g=np.zeros_like(o);L=c@LUM;hot=front&(L>150);g[hot,:3]=255-(255-c[hot])*.95;g[hot,3]=255
ys,xs=np.nonzero(q[...,3]);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1;print('offset',x0,y0,'size',x1-x0,y1-y0)
for im,n in((q,''),(f,'-front'),(g,'-front-glow')):
    Image.fromarray(im[y0:y1,x0:x1].clip(0,255).round().astype('uint8')).save(R+'/art/valley/entrance-royal-lake'+('-angled' if not n else n)+'.png')
m=np.nonzero(mist);b=[(x-x0,m[0][m[1]==x].max()-y0) for x in(m[1].min()+1,m[1].max()-1)];print('doorway',b)
