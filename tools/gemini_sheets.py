"""Lays our own versions out on blue, as the picture Gemini gets for each sheet. Same spot and same size for each thing."""
import os,sys
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'
SHEETS={ # name: (screen pixels per game pixel, columns, pictures)
 '1-flowers':(8,3,['flowers/tulip-pink','flowers/daisy-white','flowers/spire-gold','flowers/peony-coral','flowers/bell-butter','flowers/meadow-pink']),
 '2-pond':(8,2,['pond/water-lily-pink','pond/lily-pad-large','pond/cattails','pond/lily-pad-small']),
 '3-gate':(4,1,['valley/valley-gate-angled']),
 '4-bridges':(3,2,['valley/bridge-across','valley/bridge-updown']),
 '5-misty-forest':(3,1,['valley/entrance-misty-forest']),
 '6-firefly-hollow':(3,1,['valley/entrance-firefly-hollow-angled']),
 '8-lamp':(4,4,['village/lamp/lamp-01','village/lamp/lamp-05','village/lamp/lamp-08','village/lamp/lamp-12']),
 '7-royal-lake':(3,1,['valley/entrance-royal-lake-angled'])}
for n,(z,c,P) in SHEETS.items():
    if not all(os.path.exists(R+p+'.png') for p in P):print('waiting for pictures:',n);continue
    im=[Image.open(R+p+'.png').convert('RGBA') for p in P];rows=-(-len(P)//c);S=1024//z;o=Image.new('RGBA',(S,S),'#0000ff')
    hs=[max(i.height for i in im[r*c:r*c+c]) for r in range(rows)];gap=(S-sum(hs))//(rows+1);assert gap>=2,(n,gap);y=gap
    for r in range(rows):
        row=im[r*c:r*c+c];g=(S-sum(i.width for i in row))//(len(row)+1);assert g>=2,(n,g);x=g
        for i in row:o.alpha_composite(i,(x,y+hs[r]-i.height));x+=i.width+g
        y+=hs[r]+gap
    o=o.resize((S*z,S*z),0).convert('RGB');q=Image.new('RGB',(1024,1024),'#0000ff');q.paste(o,((1024-S*z)//2,)*2);q.save(R+f'reference/gemini-sheets/{n}.png');print(n,'ok, grid',S)
