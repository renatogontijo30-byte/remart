# Uso: comparar.py catalogo_antigo.pdf catalogo_novo.pdf tabela_antiga.pdf tabela_nova.pdf
import pymupdf, re, sys, hashlib, collections
ca, cn, ta, tn = sys.argv[1:]
def tab(f):
    R=[];linhas=0
    for p in pymupdf.open(f):
        t=p.get_text()
        linhas+=len(re.findall(r'^[\d\.]+,\d\d$',t,re.M))
        R+=re.findall(r'^(\w+)\n(.+?)\n[\d,]+\n[\d,]+\n([\d\.]+,\d\d)$',t,re.M)
    print(f[-25:],len(R),'lidos; linhas de preco:',linhas,'; codigos repetidos:',[c for c,n in collections.Counter(r[0] for r in R).items() if n>1])
    return {c:(n.strip(),p) for c,n,p in R}
A,N=tab(ta),tab(tn)
f=lambda p:float(p.replace('.','').replace(',','.'))
print('== SAIRAM DA TABELA'); [print(c,*A[c]) for c in A if c not in N]
print('== ENTRARAM'); [print(c,*N[c]) for c in N if c not in A]
print('== PRECO'); [print(c,N[c][0],A[c][1],'->',N[c][1],'' if f(N[c][1])>f(A[c][1]) else 'BAIXOU') for c in N if c in A and A[c][1]!=N[c][1]]
print('== NOME'); [print(c,A[c][0],'->',N[c][0]) for c in N if c in A and A[c][0]!=N[c][0]]
a,n=pymupdf.open(ca),pymupdf.open(cn)
print('== CATALOGO paginas',len(a),len(n))
def info(p):
    w=p.get_text().split()
    im=collections.Counter((hashlib.md5(p.parent.extract_image(i[0])['image']).hexdigest()[:8]) for i in p.get_images())
    return w,im,hashlib.md5(p.get_pixmap(dpi=50).samples).hexdigest()
for i in range(max(len(a),len(n))):
    if i>=len(a) or i>=len(n): print('pagina extra',i+1); continue
    x,y=info(a[i]),info(n[i])
    if x[2]!=y[2]:
        wa,wn=collections.Counter(x[0]),collections.Counter(y[0])
        print('pag',i+1,'| texto saiu',dict(wa-wn),'| entrou',dict(wn-wa),'| fotos sairam',sum((x[1]-y[1]).values()),'entraram',sum((y[1]-x[1]).values()))
