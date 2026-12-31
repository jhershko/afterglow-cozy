"""Draws shoe choices on the first faerie. Each picture below is rows 46 to 53, one letter per pixel.
Front and back show her left half only; the other foot is a mirror. Letters are explained in COLORS."""
from PIL import Image
SKIN=dict(f='983358',h='fcc295',e='e28876')
SOLE={'front':[".fhahef","fhahaef","fhhhhf.",".oooo.."],'side':["..fehahhhfhahhhf","..fhhhahhhfoooo.","..ofhhhhhhf.....","...oooooooo....."],'back':[".fhhhhef",".fhaahef",".fhhhhef",".oooooo."]}
SHOES={
 'socks':(dict(o='4d1d45',a='ba7462',c='8f3342',g='e28876',b='ffa9cb',w='ffd3e2',r='ee86ad'),dict(front=[".obbbbo",".orbrbo","..owwwo",".oaaooo",".occaco","oagaaco","oaaaco.",".oooo.."],
   side=["..obbbbbbobbbo..","..orbrbrborbro..","...owwwwwowwo...","..ocooaaoccccoo.","..occacccoocaggo","..occaaaagaocaao","..ooocaaaaaoooo.",".....oooooo....."],
   back=[".obbbbbo",".orbrbro","..owwwwo",".ocaoooo","occaaaco","ocaaaaco","occaaaco",".oooooo."])),
 'sandals':(dict(o='5c2b3c',a='8f4a3c'),dict(front=["..fhhhf","..fhhhf","..oaaao","..fhhef"]+SOLE['front'],
   side=["...feehhhfeef...","...fehhhhfeef...","...oaaaaaoaao...","...fehhhfeaheff."]+SOLE['side'],back=["..fhhhef","..fhhhhf","..oaaaao","..fhhhef"]+SOLE['back'])),
 'vines':(dict(o='5c2b3c',a='2f8f6c',p='ff7fb8'),dict(front=["..fhaaf","..faahf","..fhhaf","..paahf"]+SOLE['front'],
   side=["...feahhhfeaf...","...fehaahfaef...","...faahhhfeaf...","...fpahhfeaheff."]+SOLE['side'],back=["..fhaaef","..faahhf","..fhhaaf","..paahef"]+SOLE['back'])),
 'boots':(dict(o='4d1d45',a='8a4b3a',b='b87455',d='6b3436',l='fde3b8'),dict(front=["..obbbo","..olalo","..oalao","..olalo",".oaalao","oabaado","oaaado.",".oooo.."],
   side=["...obbbbbobbo...","...oaaalaodlo...","...oaaaaloldo...","..oaaaalaolaaoo.","..oaaaaalaoaabbo","..oaaaaaabbodaao","..ooaaaaaaaoooo.","....ooooooo....."],
   back=["..obbbbo","..oaaaao","..oaaado",".oaaaado","oaaaaado","oabaaado","oddddddo",".oooooo."])),
 'petalboots':(dict(o='22475b',a='2f8a7e',b='ffa9cb',c='6cc09c',d='236a6c'),dict(front=[".obbbbo",".oobobo","..oaaao","..oacao",".oacado","oacaado","oaaado.",".oooo.."],
   side=["..obbbbbbobbbo..","..oobobobobobo..","...oaaaaaoddo...","..oaaacaaodaaoo.","..oaaaacaaoaacco","..oaaaaaaccodaao","..ooaaaaaaaoooo.","....ooooooo....."],
   back=[".obbbbbo",".obobobo","..oaaado",".oaaaado","oacaaado","oacaaado","oddddddo",".oooooo."])),
}
VIEW={'front':('her.png',13,41),'side':('her-side-fit.png',8,None),'back':('her-back-fit.png',9,35)}
h=lambda c:tuple(int(c[i:i+2],16) for i in (0,2,4))+(255,)
def draw(name,view):
    src,x0,mir=VIEW[view];m=Image.open(src).copy();col,pics=SHOES[name];col={**SKIN,**col}
    for y in range(46,54):
        for x in range(m.width):m.putpixel((x,y),(0,0,0,0))
    n=16 if view=='side' else 7 if view=='front' else 8
    for r,row in enumerate(pics[view]):
        assert len(row)==n,(name,view,r,row,len(row))
        for i,k in enumerate(row):
            if k!='.':
                m.putpixel((x0+i,46+r),h(col[k]))
                if mir:m.putpixel((mir-x0-i,46+r),h(col[k]))
    return m
if __name__=='__main__':
    import os;os.makedirs('shoes',exist_ok=True)
    for v,(src,_,_) in VIEW.items():Image.open(src).save(f'shoes/slippers-{v}.png')
    for n in SHOES:
        for v in VIEW:draw(n,v).save(f'shoes/{n}-{v}.png')
    N=['slippers']+list(SHOES);o=Image.new('RGBA',(118*len(N),26),'#8abb48')
    for i,n in enumerate(N):
        for v,x in (('front',2),('side',46),('back',78)):a=Image.open(f'shoes/{n}-{v}.png');o.alpha_composite(a.crop((0,30,a.width,54)),(i*118+x,1))
    w=o.width;a=o.crop((0,0,118*3,26)).resize((118*3*5,130),0);b=o.crop((118*3,0,w,26)).resize(((w-354)*5,130),0);q=Image.new('RGB',(1770,270),'white');q.paste(a.convert('RGB'),(0,0));q.paste(b.convert('RGB'),(0,140));q.save('shoes.png')
