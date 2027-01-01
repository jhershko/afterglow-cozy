"""Cuts a Gemini picture with several things on it into separate pictures, each still on blue, ready for clean_art.py.
usage: split_sheet.py sheet.png out-folder name1 name2 ...   (names go left to right, top row first)"""
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as N
src,out,names=sys.argv[1],sys.argv[2],sys.argv[3:];im=Image.open(src).convert('RGB');a=np.asarray(im).astype(int);H,W=a.shape[:2]
blue=(a[...,2]>150)&(a[...,0]<90)&(a[...,1]<90)&(a[...,2]-np.maximum(a[...,0],a[...,1])>90);thing=N.binary_opening(~blue,iterations=1)
for gap in range(4,60,4):                                # join loose bits until there are as many things as names
    lab,n=N.label(N.binary_dilation(thing,iterations=gap//2));sz=N.sum(thing,lab,range(1,n+1));big=[i+1 for i in range(n) if sz[i]>.0006*H*W]
    if len(big)<=len(names):break
if len(big)!=len(names):sys.exit(f'Found {len(big)} separate things but got {len(names)} names. Two of them may touch.')
box=[];
for i in big:
    ys,xs=np.where((lab==i)&thing);box.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1,i))
box.sort(key=lambda b:b[1]+b[3]);rows=[]
for b in box:                                            # things whose middles line up are one row
    for r in rows:
        if r[0][1]<(b[1]+b[3])/2<r[0][3]:r.append(b);break
    else:rows.append([b])
order=[b for r in rows for b in sorted(r)];os.makedirs(out,exist_ok=True)
for nm,(x0,y0,x1,y1,i) in zip(names,order):
    m=24;c=np.zeros((y1-y0+2*m,x1-x0+2*m,3),'uint8');c[...,2]=255;s=a[y0:y1,x0:x1];k=(lab[y0:y1,x0:x1]==i);t=c[m:m+y1-y0,m:m+x1-x0];t[k]=s[k];Image.fromarray(c).save(f'{out}/{nm}.png');print(nm,x1-x0,'by',y1-y0)
