#!/usr/bin/env python3
"""Gives the game's files a new version number, so browsers never mix old saved files with new ones.
Run before every push: python3 tools/stamp.py      (add --check to only ask whether it is up to date)
The number is made from what is in the files. Art has its own, so a code change doesn't make anyone download the pictures again."""
import hashlib,json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def files(*tops):
    for t in tops:
        for d,ds,fs in os.walk(os.path.join(R,t)):
            ds.sort()
            for f in sorted(fs):yield os.path.join(d,f)
def number(paths,extra=b''):
    h=hashlib.sha256(extra)
    for p in paths:h.update(os.path.relpath(p,R).encode());h.update(open(p,'rb').read())
    return h.hexdigest()[:10]
page=os.path.join(R,'index.html');html=open(page).read();bare=re.sub(r'data-version="[^"]*"','data-version=""',html)
code=number([p for p in files('game','game-parts','map') if p.endswith(('.js','.json','.woff2'))]+[os.path.join(R,'art/village/lamp/lamp.json')],bare.encode())
art=number(p for p in files('art') if p.endswith('.png') and '/reference/' not in p and '/prompts/' not in p)
new=json.dumps({'code':code,'art':art})+'\n';file=os.path.join(R,'version.json');old=open(file).read() if os.path.exists(file) else ''
if '--check' in sys.argv:
    ok=old==new and f'data-version="{code}"' in html;print('version is up to date' if ok else 'VERSION IS OUT OF DATE: run tools/stamp.py');sys.exit(not ok)
open(page,'w').write(bare.replace('data-version=""',f'data-version="{code}"'));open(file,'w').write(new);print('version',code,'art',art)
