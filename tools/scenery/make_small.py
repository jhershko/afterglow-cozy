"""Village flowers at the small size (about 18 by 27, like the misty forest's common flower).
Tulip, spire and peony blooms are shrunk from the big versions; stems, daisies and bellflowers are drawn here."""
import numpy as np,colorsys,os
from PIL import Image
from scipy import ndimage as N
hx=lambda s:[int(s[i:i+2],16) for i in(1,3,5)];G=[hx(c) for c in('#234b47','#3d7f57','#4f9e5c','#86bf5e','#cfe07a')]
OUT='small/'
def sat(c,s=1.35,v=1.06):
    h,S,V=colorsys.rgb_to_hsv(*[x/255 for x in c]);return [int(255*x) for x in colorsys.hsv_to_rgb(h,min(1,S*s+(.02 if S>.05 else 0)),min(1,V*v))]
def save(n,d,bloom):
    al=d[...,3]>0;ring=al&~N.binary_erosion(al);L=d[...,:3]@np.array([.3,.59,.11]);bad=ring&(L>105);assert not bad.any(),(n,bad.sum())
    g=np.zeros_like(d)
    for y,x in zip(*np.where(bloom&~ring&al)):g[y,x]=[*sat(d[y,x,:3]),255]
    im=Image.fromarray(d.astype('uint8'));b=im.getbbox();im.crop(b).save(OUT+n+'.png');Image.fromarray(g.astype('uint8')).crop(b).save(OUT+n+'-glow.png');print(n,b[2]-b[0],b[3]-b[1],end='; ')
def shrunk(n,head,col,leafy):                        # keep the bloom, make everything under it green again
    a=np.asarray(Image.open(OUT+n+'.png') if not os.path.exists('small-raw/'+n+'.png') else Image.open('small-raw/'+n+'.png')).astype(int).copy();h,w=a.shape[:2];y,x=np.mgrid[:h,:w]
    for Y in range(head,leafy):
        for X,c in((col-1,0),(col,2),(col+1,0)):a[Y,X]=[*G[c],255]
    low=(y>=head)&(a[...,3]>0)&(a[...,0]>a[...,1]-4)&(a[...,1]<150);a[low,:3]=G[0];al=a[...,3]>0;r=al&~N.binary_erosion(al)&(y>=head);a[r,:3]=G[0]
    save(n,a,(y<head)&~((a[...,1]>a[...,0]+12)&(a[...,1]>a[...,2]+12)))
K={'daisy-pink':['#7d2a5c','#d9659f','#f795c0','#ffc4d8'],'daisy-white':['#6b4a72','#c9b3cf','#f4e9ee','#fffaf0'],'bell-butter':['#7a4532','#dfa848','#f9d873','#fff0ae'],'bell-pink':['#7d2a5c','#dd6c9c','#fb9fbd','#ffd0da']}
def build(W,H):return np.zeros((H,W,4),int),np.zeros((H,W),bool)
def part(d,bl,m,cols,line,bloom):                     # m: {(x,y): color}, with a one pixel outline behind it
    for (x,y) in m:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if (x+a,y+b) not in m:d[y+b,x+a]=[*line,255];bl[y+b,x+a]=False
    for (x,y),c in m.items():d[y,x]=[*cols[c],255];bl[y,x]=bloom
def pic(rows,x,y,key):return {(x+i,y+j):key[c] for j,r in enumerate(rows) for i,c in enumerate(r) if c!='.'}
LEAF_L=["3.......","33......","233.....",".2233...",".122333.","..112223"];LEAF_R=[r[::-1].replace('3','4') for r in LEAF_L]
GK={'1':1,'2':2,'3':3,'4':3}
def daisy(n):
    d,b=build(30,30);R=[hx(c) for c in K[n]]+[hx('#ffcf4d'),hx('#e59a2e')];key={'-':1,'o':2,'+':3,'y':4,'Y':5}
    for pts in([(14,y) for y in range(9,26)],[(8+int((y-15)*.6),y) for y in range(15,26)],[(21-int((y-16)*.75),y) for y in range(16,26)]):part(d,b,{p:2 for p in pts},G,G[0],False)
    part(d,b,pic(LEAF_L,5,20,GK),G,G[0],False);part(d,b,pic(LEAF_R,16,20,GK),G,G[0],False);part(d,b,{(14,25):2,(14,26):2,(13,25):1,(15,25):1},G,G[0],False)
    big=["..++o..",".+o-oo.","++-y-oo","o-yyY-o","oo-Y-o-",".oo-o-.","..o--.."];sm=[".++o.","+o-oo","oyyYo","oo-o-",".o--."]
    part(d,b,pic(sm,6,11,key),R,R[0],True);part(d,b,pic(sm,19,12,key),R,R[0],True);part(d,b,pic(big,11,3,key),R,R[0],True);save(n,d,b)
def bell(n):
    d,b=build(34,32);R=[hx(c) for c in K[n]]+[hx('#fff8d0')];key={'-':1,'o':2,'+':3,'*':4}
    st=[(9,y) for y in range(12,28)]+[(9,11),(9,10),(10,9),(10,8),(11,7),(12,6),(13,5),(14,5),(15,4),(16,4),(17,4),(18,4),(19,5),(20,5),(21,6),(22,7),(23,8),(23,9),(24,10),(24,11)]
    part(d,b,{p:2 for p in st},G,G[0],False);part(d,b,{p:2 for p in((14,6),(14,7),(19,6),(19,7),(19,8))},G,G[0],False)
    part(d,b,pic(LEAF_L,0+1,22,GK),G,G[0],False);part(d,b,pic(LEAF_R,11,22,GK),G,G[0],False);part(d,b,{(9,27):2,(9,28):2,(8,27):1,(10,27):1},G,G[0],False)
    B=[".+o.",".+oo-"[:5],"++oo-","+ooo-","+o-o-"];B=["..+o..",".++oo.",".+ooo-"[:6],".+oo--","++ooo-","+o-o-o"];S=[".+o.","++o-","+oo-","o-o-"]
    part(d,b,pic(B,11,9,key),R,R[0],True);part(d,b,pic(S,18,10,key),R,R[0],True);part(d,b,pic(S,23,13,key),R,R[0],True);save(n,d,b)
if not os.path.exists('small-raw'):os.rename('small','small-raw');os.makedirs('small')
for c in('pink','yellow','white'):shrunk('tulip-'+c,14,9,22)
for c in('gold','pink','mint'):shrunk('spire-'+c,20,9,22)
for c in('coral','blush'):shrunk('peony-'+c,16,12,21)
for n in('daisy-pink','daisy-white'):daisy(n)
for n in('bell-butter','bell-pink'):bell(n)
n=['tulip-pink','tulip-yellow','tulip-white','daisy-pink','daisy-white','spire-gold','spire-pink','spire-mint','peony-coral','peony-blush','bell-butter','bell-pink'];o=Image.new('RGBA',(7*34,3*36),'#8fb56a');o.alpha_composite(Image.open('flower-common-1.png').convert('RGBA'),(6*34+8,8));o.paste('#2a1236',(0,72,238,108))
for i,k in enumerate(n):
    im=Image.open(OUT+k+'.png');o.alpha_composite(im,(i%6*34+17-im.width//2,(i//6+1)*36-1-im.height))
    if i in(0,3,5,8,10,11):g=Image.open(OUT+k+'-glow.png');o.alpha_composite(g,([0,3,5,8,10,11].index(i)*34+5,74))
o.resize((238*8,108*8),0).convert('RGB').save('/tmp/c.png')
