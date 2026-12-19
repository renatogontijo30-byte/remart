import pymupdf, json, sys
from PIL import Image, ImageDraw
d=pymupdf.open('C:/Users/thais/Downloads/Catálogo Remart  16-12.pdf')
G=json.load(open('C:/Users/thais/Desktop/site-remart/work/groups.json',encoding='utf8'))
pages=[int(x) for x in sys.argv[1:]]
for pg in pages:
    p=d[pg-1]
    pix=p.get_pixmap(dpi=60); im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    dr=ImageDraw.Draw(im); s=60/72
    for i,g in enumerate(G[pg-1]['groups']):
        if g['crop']:
            c=[v*s for v in g['crop']]; dr.rectangle(c,outline=(255,0,0),width=2); dr.text((c[0]+3,c[1]+3),str(i),fill=(0,0,255))
        lb=g.get('lb')
    im.save(f'C:/Users/thais/Desktop/site-remart/work/chk{pg:02d}.png')
