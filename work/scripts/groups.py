import pymupdf, json, sys
PDF='C:/Users/thais/Downloads/Catálogo Remart  16-12.pdf'
d=pymupdf.open(PDF)
res=[]
for pi,p in enumerate(d):
    W,H=p.rect.width,p.rect.height
    # labels: split lines into segments by x gap
    segs=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            spans=[s for s in l['spans'] if s['text'].strip()]
            if not spans: continue
            cur=None
            for s in spans:
                x0,y0,x1,y1=s['bbox']
                if cur and x0-cur['b'][2]<25:
                    cur['t']+=s['text']; cur['b'][2]=x1; cur['b'][3]=max(cur['b'][3],y1)
                else:
                    if cur: segs.append(cur)
                    cur={'t':s['text'],'b':[x0,y0,x1,y1],'size':s['size']}
            if cur: segs.append(cur)
    # merge vertically adjacent segments (multi-line labels) with x overlap
    segs.sort(key=lambda s:(s['b'][1],s['b'][0]))
    labels=[]
    for s in segs:
        t=s['t'].strip()
        if len(t)<=4 and t.upper().endswith('G'): continue  # '15G','70G' tiny tags
        for L in labels:
            b=L['b']
            if 0<=s['b'][1]-b[3]<8 and min(b[2],s['b'][2])-max(b[0],s['b'][0])>0:
                L['t']+=' '+t; b[0]=min(b[0],s['b'][0]); b[2]=max(b[2],s['b'][2]); b[3]=s['b'][3]; break
        else:
            labels.append({'t':t,'b':list(s['b'])})
    imgs=[]
    for info in p.get_image_info():
        x0,y0,x1,y1=info['bbox']
        if (x1-x0)*(y1-y0)>0.5*W*H: continue
        # decorative watercolor corners
        if (x0<0 and y0>550) or (x0>500 and y0<0): continue
        imgs.append([max(0,x0),max(0,y0),min(W,x1),min(H,y1)])
    groups=[{'label':L['t'],'lb':L['b'],'imgs':[]} for L in labels]
    for im in imgs:
        cx=(im[0]+im[2])/2; cy=(im[1]+im[3])/2
        best=None
        for g in groups:
            b=g['lb']
            if b[1] < cy-20: continue
            dx=0 if b[0]-15<=cx<=b[2]+15 else min(abs(cx-b[0]),abs(cx-b[2]))
            score=(b[1]-cy)+dx*1.5
            if best is None or score<best[0]: best=(score,g)
        if best: best[1]['imgs'].append(im)
    out=[]
    for g in groups:
        if not g['imgs']:
            out.append({'label':g['label'],'lb':[round(v,1) for v in g['lb']],'crop':None}); continue
        xs0=min(i[0] for i in g['imgs']); ys0=min(i[1] for i in g['imgs'])
        xs1=max(i[2] for i in g['imgs']); ys1=max(i[3] for i in g['imgs'])
        ys1=min(ys1,g['lb'][1])
        out.append({'label':g['label'],'lb':[round(v,1) for v in g['lb']],'crop':[round(xs0),round(ys0),round(xs1),round(ys1)],'n':len(g['imgs'])})
    res.append({'page':pi+1,'groups':out})
json.dump(res,open('C:/Users/thais/Desktop/site-remart/work/groups.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for r in res:
    print(r['page'],' || '.join(f"{g['label'][:40]}" + ('' if g['crop'] else '(SEM IMG)') for g in r['groups']))
