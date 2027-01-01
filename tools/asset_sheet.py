"""Builds the asset sheet page from art/assets.json and the real art files. Run it from the repository's main folder."""
import json,base64,io,html
from PIL import Image,ImageChops
K=3                                                                      # pictures are shown at 3 times their game size, unless a section says otherwise
D=json.load(open('art/assets.json'))
def uri(im):b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def load(i):
    m=Image.open(i['file']).convert('RGBA')
    if 'wings' not in i:return m,m.size
    w=Image.open(i['wings']).convert('RGBA').crop((0,0,108,96));b=Image.new('RGBA',(108,96));b.paste(m,(54-m.width//2,84-m.height))
    o=Image.alpha_composite(b,w) if i.get('over') else Image.alpha_composite(w,b);return o.crop(o.getbbox()[:1]+(o.getbbox()[1],o.getbbox()[2],84)),m.size
def fig(im,name,small='',cls=''):return f'<figure{cls}><img src="{uri(im)}" width="{im.width*K}" alt="{html.escape(name)}"><figcaption><b>{html.escape(name)}</b>{small}</figcaption></figure>'
def tint(g):                                                             # each thing glows in the color of its own lit parts
    p=[q[:3] for q in g.get_flattened_data() if q[3]];return '#%02x%02x%02x'%tuple(sum(c)//len(p) for c in zip(*p))
body='';night='';count=0
for s in D['sections']:
    f='';K=s.get('zoom',3)                                                # big places are shown smaller
    for i in s['items']:
        im,(w,h)=load(i);only=i.get('scale_only');count+=not only
        f+=fig(im,i['name'],f'<span>{h} tall</span>' if only else f'<span>{w} by {h}</span><span>{html.escape(i["file"].replace("art/",""))}</span>')
        if 'glow' in i:
            a=i and im.getchannel('A');dark=ImageChops.multiply(im.convert('RGB'),Image.new('RGB',im.size,'#6b4488')).convert('RGBA');dark.putalpha(a)
            g=Image.open(i['glow']).convert('RGBA');night+=f'<figure><div><img src="{uri(dark)}" width="{im.width*K}" alt="{html.escape(i["name"])} at night"><img class="glow" style="--g:{tint(g)}" src="{uri(g)}" width="{im.width*K}" alt=""></div><figcaption><b>{html.escape(i["name"])}</b></figcaption></figure>'
    body+=f'<section><h2>{html.escape(s["title"])}</h2>'+(f'<p>{html.escape(s["note"])}</p>' if 'note' in s else '')+f'<div class="shelf">{f}</div></section>'
need=''.join(f'<li>{html.escape(n)}</li>' for n in D['still_needed'])
open('prototypes/asset-sheet.html','w').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Afterglow asset sheet</title>
<meta name="claude:search" content="Reference sheet of every finished picture for Afterglow, a cozy pixel art game about faeries in an enchanted valley. Shows the faeries, trees, stones, crystals and flowers at the same scale with their names, sizes and file names, how the glowing ones look at night, and what art is still needed.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Delius&family=Sansita+Swashed:wght@400;700&display=swap">
<style>
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:#ffd9d6;color:#4f1236;font:17px/1.45 Delius,Verdana,sans-serif;color-scheme:light;overflow-x:clip}}
header,section{{max-width:1980px;margin:auto;padding:0 24px}}
header{{padding-block:34px 6px}}
h1,h2{{font-family:"Sansita Swashed",Georgia,serif;font-weight:400;line-height:1.1;margin:0}}
h1{{font-size:52px}}h2{{font-size:36px}}
p{{margin:6px 0 0;max-width:68ch}}
section{{padding-block:34px 10px}}
/* Everything stands on one strip of grass, so sizes are easy to compare. */
.shelf{{display:flex;flex-wrap:wrap;align-items:flex-end;margin-top:22px}}
figure{{margin:0;padding:0;flex:0 1 auto;text-align:center}}
figure>img,figure>div{{display:block;margin:0 auto;padding-inline:14px;box-sizing:content-box;max-width:calc(100vw - 76px)}}
img{{image-rendering:pixelated;height:auto}}
figcaption{{border-top:9px solid #8abb48;height:112px;padding:10px 12px 0;min-width:154px}}
figcaption b{{display:block}}figcaption span{{display:block;font-size:14px;color:#7d2f58;overflow-wrap:anywhere}}
#night{{max-width:none;background:#2d1338;color:#ffdfe2;margin-top:30px;padding-block:38px 20px}}
#night>*{{max-width:1932px;margin-inline:auto}}#night p{{margin-top:6px}}#night .shelf{{margin-top:26px}}
#night figcaption{{border-color:#4f3a3c;height:74px}}
#night div>div,#night figure>div{{position:relative;width:max-content}}#night img{{display:block}}
.glow{{position:absolute;left:14px;top:0;filter:drop-shadow(0 0 5px var(--g)) drop-shadow(0 0 16px var(--g))}}
ul{{margin:12px 0 0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:6px 34px}}li{{border-bottom:3px solid #d92f63;padding-bottom:2px}}
#need{{padding-bottom:60px}}
</style></head><body>
<header><h1>Afterglow asset sheet</h1><p>{count} finished pictures. Each one is shown at 3 times its game size, except the big places, which are at 1. Sizes are in game pixels, width by height. For the faeries, sizes leave out the wings.</p></header>
{body}
<section id="night"><h2>At night</h2><p>Only these parts light up. The game adds the glow and the light around them.</p><div class="shelf">{night}</div></section>
<section id="need"><h2>Still needed</h2><p>The game uses simple stand-ins for these until the real art is ready.</p><ul>{need}</ul></section>
</body></html>''')
print(count,'pictures')
