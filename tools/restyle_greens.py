"""Gives every tree, flower leaf and lake plant the cottages' greens, and the pink trees the petal roof's pinks. Also rebuilds the tops of the forked
trees from the mature tree's own leaf clumps, and rounds the clawed tips of the roots. Shapes, sizes and light stay as they were.
It always starts from the first versions kept in art/source/first-style, so it can be run again.
usage: python3 tools/restyle_greens.py      (after tools/simple_trunks.py; afterward run tools/misty_forest.py, which copies these trees)"""
from cottage_style import *
def greenish(o):
    """Leaf pixels: green, teal or the navy of their shadows. Pink, brown, gold, white and lilac are left alone."""
    r,g,b=(o[...,i] for i in range(3));return (o[...,3]>0)&(((g>r+3)&(g>b-32))|((b>r+12)&(g>r-6)&(r<80)))
def round_roots(o,y,leaf):
    """Cuts off the parts of the roots that are thinner than three pixels, then draws the outline again."""
    al=o[...,3]>0;low=np.arange(al.shape[0])[:,None]>=y;disk=np.ones((3,3),bool) ;keep=N.binary_opening(al,np.array([[0,1,1,0],[1,1,1,1],[1,1,1,1],[0,1,1,0]],bool));keep=N.binary_dilation(keep,np.array([[0,1,0],[1,1,1],[0,1,0]],bool))&al
    lab,n=N.label(keep|(al&~low),np.ones((3,3)));cut=low&al&(lab!=1+np.argmax(N.sum(al,lab,range(1,n+1))));cut|=low&al&~keep;q=o.copy();q[cut]=0;e=rim(q[...,3]>0)&low&~leaf;q[e,:3]=(58,26,48);return q
# ---------------------------------------------------------------- the mature tree's leaf clumps, used again for the forked trees
M=first('forest/tree-mature-1');ml=greenish(M);MK=np.where(ml,shade_of(M[...,:3]@LUM,TREE,50,178),-1)
CLUMPS=dict(big=(50,50,23,18),right=(88,67,22,17),small=(90,39,17,13),low=(21,78,19,15),side=(19,45,15,15),top=(66,20,32,19))
def tuft(name):
    x,y,a,b=CLUMPS[name];yy,xx=np.mgrid[0:M.shape[0],0:M.shape[1]].astype(float);t=np.arctan2(yy-y,xx-x);d=np.hypot((xx-x)/a,(yy-y)/b);m=ml&(d<1+.07*np.sin(t*13)+.05*np.sin(t*29+1))
    s=np.s_[max(0,y-b-3):y+b+4,max(0,x-a-3):x+a+4];k=np.where(m,MK,-1)[s];return k
def canopy(shape,plan,n=7):
    """Shade numbers for a round treetop: dark inside, then clumps from back to front. plan: clump, middle across and down, shades darker, mirrored."""
    k=np.where(shape,1,-1);h,w=shape.shape
    for name,x,y,dark,flip in plan:
        t=tuft(name);t=t[:,::-1] if flip else t;a,b=t.shape[1]//2,t.shape[0]//2;x=min(max(x,a),w-t.shape[1]+a);y=min(max(y,b-2),h);ys,xs=np.nonzero(t>=0);v=np.clip(t[ys,xs]-dark,0,6);edge=rim(t>=0)[ys,xs];Y=ys+y-t.shape[0]//2;X=xs+x-t.shape[1]//2;ok=(Y>=0)&(Y<h)&(X>=0)&(X<w)
        here=np.zeros_like(shape);here[Y[ok],X[ok]]=1;under=N.binary_dilation(here,iterations=2)&~here&(k>0);k[under]=np.maximum(k[under]-2,1)      # each clump drops a little shade on the ones behind it
        k[Y[ok],X[ok]]=np.where(edge,np.minimum(v,1),v)[ok]
    return k
def smoother(m):return N.binary_opening(N.gaussian_filter(m.astype(float),2.2)>.5,np.ones((3,3)))
def forked(name,colors):
    """Keeps trunk and branches; swaps the two speckled treetops for clumps from the mature tree, and takes away the thin hanging vines."""
    g=first('forest/tree-forked-1');q=first(name);leaf=greenish(g);lab,n=N.label(leaf);size=N.sum(leaf,lab,range(1,n+1));two=np.argsort(-size)[:2]+1;vine=leaf&~np.isin(lab,two);q[vine]=0;q[...,:3][leaf]=0;q[leaf]=0
    hole=N.binary_closing(q[...,3]>0,iterations=3)&vine;c=q[...,:3].copy();near=N.distance_transform_edt(q[...,3]==0,return_indices=True)[1];q[hole]=q[near[0][hole],near[1][hole]]      # bark where a vine crossed the branch
    wood=q[...,3]>0;branch=rim(wood);q[branch,:3]=(58,26,48)
    for i in two:
        m=N.binary_fill_holes(lab==i);ys,xs=np.nonzero(m);x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max();w,h=x1-x0,y1-y0;X=lambda u:int(x0+w*u);Y=lambda v:int(y0+h*v);big=w>70
        plan=[('side',X(.86),Y(.50),1,True),('side',X(.15),Y(.5),0,False),('top',X(.56),Y(.26),0,False),('low',X(.80),Y(.70),2,True),('low',X(.2),Y(.72),1,False),('small',X(.76),Y(.44),1,False),('right',X(.60),Y(.70),1,True),('big',X(.38),Y(.5),0,False)] if big else [('side',X(.82),Y(.52),1,True),('small',X(.62),Y(.24),0,True),('side',X(.34),Y(.34),0,False),('low',X(.76),Y(.74),2,True),('low',X(.2),Y(.68),1,False),('right',X(.52),Y(.56),0,True)]
        k=canopy(np.zeros_like(m),plan);al=k>=0;solid=N.binary_fill_holes(al|(smoother(m)&(np.arange(m.shape[0])[:,None]<Y(.93))&N.binary_erosion(N.binary_dilation(al,iterations=4),iterations=4)));k[solid&~al]=0;al=k>=0
        if len(colors)==8:k=np.where(al,np.array([0,2,3,4,5,6,7])[np.clip(k,0,6)],-1)
        k[rim(al)]=0;q[al,:3]=colors[k[al]];q[al,3]=255
    return q
# ---------------------------------------------------------------- leaves of flowers and lake plants
FLOWERS=[f'flowers/{n}' for n in 'bell-butter bell-pink daisy-pink daisy-white meadow-coral meadow-gold meadow-pink meadow-white peony-blush peony-coral spire-gold spire-mint spire-pink tulip-pink tulip-white tulip-yellow'.split()]
LAKE=[f'lake/lake-{n}-{i}' for n in('leaves','reeds','vines','pads') for i in(1,2)]
if __name__=='__main__':
    for f in('forest/tree-mature-1','forest/tree-mature-1-hollow','forest/tree-young-1','forest/tree-young-2'):
        o=first(f);m=greenish(o);young='young' in f;q=recolor(o,m,TREE,*((62,196) if young else (50,186)));save(round_roots(q,o.shape[0]-(12 if young else 34),m),f)
    for f in('valley/tree-blossom-1','valley/tree-blossom-young-1'):
        o=first(f);young='young' in f;g=first('forest/tree-'+('young-1' if young else 'mature-1'));m=greenish(g);q=o.copy();k=shade_of(g[...,:3]@LUM,TREEPINK,*((40,186) if young else (36,172)));q[m,:3]=TREEPINK[k[m]]      # same leaves as the green tree, so they get the same fine light and shade;save(round_roots(q,o.shape[0]-(12 if young else 34),m),f)
    for f,c in(('forest/tree-forked-1',TREE),('valley/tree-blossom-forked-1',TREEPINK)):q=forked(f,c);save(round_roots(q,q.shape[0]-32,np.zeros(q.shape[:2],bool)),f)
    for f in FLOWERS:
        o=first(f);r,g,b=(o[...,i] for i in range(3));m=greenish(o)&(g>b-14)
        if f.endswith('mint'):m&=np.arange(o.shape[0])[:,None]>=22      # its blossoms are mint green themselves
        save(recolor(o,m,FLOWERLEAF,50,176),f)
    for f in LAKE:o=first(f);save(recolor(o,greenish(o),WATERLEAF,46,182),f)
