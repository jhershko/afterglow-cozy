"""Makes the misty forest's own trees and mushrooms. The trees are the valley's leafy puff trees, grown a little taller and colored for deep, misty
woods. There is a half-misty one for the stretch where the two forests mix. tools/valley-build/build.js plants them: see "mistyForest" in map/valley.json.
usage: python3 tools/misty_trees.py"""
import os,glob
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LUM=np.array([.3,.59,.11])
LEAF=[(26,30,56),(30,48,74),(36,70,92),(48,98,110),(76,132,130),(120,168,152)]
BARK=[(40,28,50),(58,42,64),(76,56,76),(96,72,88),(118,92,102)]
def ramp(l,colors,lo,hi):return np.array(colors,float)[np.clip(((l-lo)/(hi-lo)*len(colors)).astype(int),0,len(colors)-1)]
def misty(o,t,dim=1.):
    """Colors a tree for the misty forest. t: 1 all the way, 0 not at all. dim: below 1 for trees standing deeper in the shade."""
    c=o[...,:3];l=c@LUM;leaf=c[...,1]>c[...,0]-26;m=np.where(leaf[...,None],ramp(l,LEAF,46,196),ramp(l,BARK,34,138))*dim;q=o.copy();q[...,:3]=(c*(1-t)+m*t).round();return q
def taller(o,a,b,times):
    """An older tree: the plain stretch of trunk between rows a and b is repeated, so the crown stands higher."""
    return np.concatenate([o[:a],np.repeat(o[a:b],times,0),o[b:]])
def mushroom(w,colors,tall=1.05,lean=0):
    """A plain, chunky mushroom: a round cap in five shades with big spots, a dark line of gills, a cream stem."""
    h=int(w*tall);o=np.zeros((h+4,w+8,4));yy,xx=np.mgrid[0:h+4,0:w+8].astype(float);cx=(w+7)/2;ch=w*.46;sw=w*.15
    sx=cx+lean*(yy-ch)/h*w;stem=(abs(xx-sx)<sw*(1+.35*np.clip((yy-ch)/(h-ch),0,1)))&(yy>ch-2)&(yy<h+2);u=(xx-sx)/sw
    o[stem,:3]=ramp(-u[stem]+np.where(yy[stem]<ch+w*.1,-.9,0),[(148,104,104),(196,158,134),(232,206,168),(250,232,196)],-1.5,1.1);o[stem,3]=255
    u=(xx-cx)/(w/2);v=(yy-ch)/ch;cap=(u*u+np.where(v<0,v*v,(v*3.4)**2)<1)&(yy>=1);light=-u*.45-v*.75-(u*u)*.35;o[cap,:3]=ramp(light[cap],colors,-.75,.72);o[cap,3]=255
    gill=cap&(v>.08)&(u*u+(v*3.4)**2<1);o[gill,:3]=np.array(colors[0])*.8
    for a,b,r in((-.42,-.42,.16),(.12,-.66,.13),(.5,-.3,.12),(-.02,-.24,.11),(-.76,-.1,.08)):
        s=cap&~gill&(((u-a)/r)**2+((v-b)/(r*1.25))**2<1);o[s,:3]=(255,240,214) if a<.3 else (244,208,186)
    al=o[...,3]>0;p=np.pad(al,1);rim=al&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]);o[rim,:3]=np.where((stem&~cap)[rim][:,None],(104,66,80),np.array(colors[0])*.72);glow=np.zeros_like(o);k=cap&~gill&~rim;glow[k,:3]=255-(255-o[k,:3])*.9;glow[k,3]=255;return o,glow
RED=[(132,34,66),(178,50,78),(222,80,90),(244,122,112),(255,170,142)];GOLD=[(150,84,44),(196,120,52),(232,164,68),(250,204,104),(255,232,158)]
save=lambda o,n:Image.fromarray(o.clip(0,255).round().astype('uint8')).save(f'{R}/art/{n}.png')
if __name__=='__main__':
    for f in sorted(glob.glob(R+'/art/forest/tree-puff-[0-9].png')):
        n=f[-5];o=np.asarray(Image.open(f).convert('RGBA')).astype(float);old=taller(o,126,132,3) if n=='1' else o
        save(misty(old,1),f'forest/tree-misty-{n}');save(misty(old,1,.78),f'forest/tree-misty-deep-{n}');save(misty(o,.5),f'forest/tree-misty-half-{n}');print(n,old.shape[1],old.shape[0])
    for k,(w,col) in enumerate(((58,RED),(50,GOLD),(28,RED),(24,GOLD),(18,RED)),1):
        o,g=mushroom(w,col,lean=(-.06 if k%2 else .06));save(o,f'forest/misty-mushroom-{k}');save(g,f'forest/misty-mushroom-{k}-glow');print('mushroom',k,o.shape[1],o.shape[0])
