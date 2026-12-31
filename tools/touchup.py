"""Hand edits after the automatic steps: his friendlier side face, and sealing tiny gaps where the body peeks between back-view wings."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
h=lambda c:tuple(int(c[i:i+2],16) for i in (0,2,4))+(255,)
S,D,W,P,B,K,M=map(h,('fec092','471a40','fff3e4','8f3a58','75453a','f9a68c','cf6460'))     # skin, dark, shine, iris, brow, blush, mouth
m=Image.open('him-side-stern.png')
for y in range(9,20):
    for x in range(15,21):
        if not(y==9 and x<16) and not(x==20 and y<12):m.putpixel((x,y),S)
face={(16,10):B,(17,10):B,(18,10):B,(19,10):B, (16,12):D,(17,12):D,(18,12):D, (15,13):D,(16,13):D,(17,13):W,(18,13):D, (16,14):D,(17,14):D,(18,14):D, (16,15):W,(17,15):D,(18,15):P,
 (14,16):K,(15,16):K,(16,16):K,(14,17):K,(15,17):K, (18,17):M,(19,18):M,(20,18):M}
for q,c in face.items():m.putpixel(q,c)
m.save('him-side-fit.png')
def seal(body,strip,line,root):
    b=Image.open(body);s=Image.open(strip);n=s.width//108;A=np.asarray(s).copy();t=0
    B=Image.new('RGBA',(108,96));B.paste(b,(54-b.width//2,84-b.height));ba=np.asarray(B)[...,3]>0
    for i in range(n):
        f=A[:,i*108:(i+1)*108];w=f[...,3]>0;lab,k=nd.label(ba&~w,structure=np.ones((3,3)))
        for q in range(1,k+1):
            r=lab==q
            if r.sum()<=8:c=np.where(r)[1].mean();f[r]=h(root if abs(c-53.5)<4 else line);t+=int(r.sum())
    Image.fromarray(A,'RGBA').save(strip);print(strip,'sealed',t,'pixels across',n,'frames')
if __name__=='__main__':
    seal('her-back-fit.png','views/blossomtails-back.png','963a68','d98a4a');seal('him-back-fit.png','views/dusk-back.png','3d3a78','ffd98a')
