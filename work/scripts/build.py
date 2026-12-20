import json, os, sys, re
import pymupdf
sys.path.insert(0, os.path.dirname(__file__))
from mapa import MAPA, EXTRAS, ABAIXO, SECOES, MANUAIS, INDIVIDUAIS, NOMES, QTD, CURTOS, CONFIRMADAS

BASE = 'C:/Users/thais/Desktop/site-remart'
PDF = 'C:/Users/thais/Downloads/Catálogo Remart  16-12.pdf'
G = json.load(open(f'{BASE}/work/groups.json', encoding='utf8'))
T = {r['cod']: r for r in json.load(open(f'{BASE}/work/tabela.json', encoding='utf8'))}

for c, (n, p) in MANUAIS.items(): T[c] = {'cod': '', 'nome': n, 'preco': p}
for c, n in NOMES.items(): T[c]['nome'] = n
for c, q in CONFIRMADAS.items(): T[c]['nome'] += ' ' + q.upper()

doc = pymupdf.open(PDF)
W, H = doc[0].rect.width, doc[0].rect.height
render = '--render' in sys.argv
os.makedirs(f'{BASE}/img', exist_ok=True)

usados = []
def itens(codes):
    out = []
    for c in codes.split():
        if c not in T:
            print('CODIGO NAO ENCONTRADO', c); continue
        usados.append(c)
        out.append({'c': T[c]['cod'], 'n': T[c]['nome'], 'p': T[c]['preco'], **({'k': CURTOS[c]} if c in CURTOS else {})})
    return out

pages = []
for pg in range(1, len(doc) + 1):
    if render:
        pix = doc[pg - 1].get_pixmap(dpi=140)
        pix.save(f'{BASE}/img/p{pg:02d}.jpg', jpg_quality=80)
    tags = []
    for idx, codes in MAPA.get(pg, {}).items():
        g = G[pg - 1]['groups'][idx]
        b = g['lb']
        tags.append({'t': g['label'], 'x': round((b[0] + b[2]) / 2 / W * 100, 2),
                     'y': round((b[3] if (pg, idx) in ABAIXO else b[1]) / H * 100, 2),
                     'below': (pg, idx) in ABAIXO, 'i': itens(codes)})
    for (epg, nome, x, y, codes) in EXTRAS:
        if epg == pg:
            tags.append({'t': nome, 'x': x, 'y': y, 'below': False, 'i': itens(codes)})
    for (ipg, grupo, y, pontos, tam) in INDIVIDUAIS:
        if ipg == pg:
            for x, c, *qtd in pontos:
                tags.append({'t': T[c]['nome'], 'g': grupo, 's': tam, 'x': x, 'y': y, 'below': False, 'i': itens(c), **({'q': qtd[0]} if qtd else {})})
    for t in tags:  # quantidade da caixa/pacote, quando todos os itens da etiqueta têm a mesma
        qs = {QTD.get(i['c']) for i in t['i']}
        if len(qs) == 1 and None not in qs: t.setdefault('q', qs.pop())
    tags.sort(key=lambda t: (round(t['y'] / 4), t['x']))
    pages.append({'n': pg, 'sec': SECOES.get(pg), 'tags': tags})

# groups.json não tem 'lb' salvo: conferir
faltando = [c for c in T if c not in usados]
dup = sorted({c for c in usados if usados.count(c) > 1})
print('itens usados', len(set(usados)), 'de', len(T), '| repetidos', dup)
print('FORA DO CATALOGO:', len(faltando))
for c in faltando: print('  ', c, T[c]['nome'], T[c]['preco'])
extras = [{'c': c, 'n': T[c]['nome'], 'p': T[c]['preco']} for c in sorted(faltando, key=lambda c: T[c]['nome'])]
json.dump({'pages': pages, 'outros': extras}, open(f'{BASE}/work/site-data.json', 'w', encoding='utf8'), ensure_ascii=False)

tpl = open(f'{BASE}/work/template.html', encoding='utf8').read()
data = json.dumps({'pages': pages, 'outros': extras}, ensure_ascii=False, separators=(',', ':'))
open(f'{BASE}/index.html', 'w', encoding='utf8').write(tpl.replace('__DATA__', data))
print('index.html ok')
