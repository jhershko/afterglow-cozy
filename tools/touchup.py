"""Hand edits after the automatic steps: his side face matching his front, and sealing tiny gaps where the body peeks between back-view wings."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
h=lambda c:tuple(int(c[i:i+2],16) for i in (0,2,4))+(255,)
S,D,W,P,B,K,M=map(h,('fec092','471a40','fff3e4','8f3a58','75453a','f9a68c','cf6460'))     # skin, dark, shine, iris, brow, blush, mouth
m=Image.open('him-side-stern.png')
for y in range(9,20):
    for x in range(15,21):
        if not(y==9 and x<16) and not(x==20 and y<12):m.putpixel((x,y),S)
# His side face copies the features of his front view: same narrow eye and shine, same level brow one row above, same soft straight mouth.
F,L=h('4a2430'),h('e58471')
face={(15,10):F,(16,10):F,(17,10):F,(18,10):F, (17,12):D,(18,12):D, (17,13):W,(18,13):D, (17,14):D,(18,14):D, (17,15):D,(18,15):P, (18,18):L,(19,18):L,(20,18):L}
for q,c in face.items():m.putpixel(q,c)
m.save('him-side-fit.png')
def seal(body,strip,line,root):
    b=Image.open(body);s=Image.open(strip);n=s.width//108;A=np.asarray(s).copy();t=0
    B=Image.new('RGBA',(108,96));B.paste(b,(54-b.width//2,84-b.height));ba=np.asarray(B)[...,3]>0
    for i in range(n):
        f=A[:,i*108:(i+1)*108];w=f[...,3]>0;lab,k=nd.label(ba&~w,structure=np.ones((3,3)))
        for y in range(53,59):                                          # the spine: nothing dark may show between the wing roots
            row=[x for x in range(49,59) if ba[y,x] and not w[y,x]]
            if row and len(row)<=5:
                for x in row:f[y,x]=h(line);t+=1
        w=f[...,3]>0;lab,k=nd.label(ba&~w,structure=np.ones((3,3)))
        for q in range(1,k+1):
            r=lab==q
            if r.sum()<=8:c=np.where(r)[1].mean();f[r]=h(root if abs(c-53.5)<4 else line);t+=int(r.sum())
    Image.fromarray(A,'RGBA').save(strip);print(strip,'sealed',t,'pixels across',n,'frames')
if __name__=='__main__':
    seal('her-back-fit.png','views/blossomtails-back.png','963a68','963a68');seal('him-back-fit.png','views/dusk-back.png','3d3a78','3d3a78')
