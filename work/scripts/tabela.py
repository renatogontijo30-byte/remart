# Uso: python work/scripts/tabela.py "caminho/da/TabelaDeProdutos.pdf"  -> atualiza work/tabela.json
import pymupdf, re, json, sys
rows = []
for p in pymupdf.open(sys.argv[1]):
    for m in re.finditer(r'^(\w+)\n(.+?)\n[\d,]+\n[\d,]+\n([\d\.]+,\d\d)$', p.get_text(), re.M):
        rows.append({'cod': m.group(1), 'nome': m.group(2).strip(), 'preco': m.group(3)})
json.dump(rows, open('C:/Users/thais/Desktop/site-remart/work/tabela.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(len(rows), 'produtos lidos')
