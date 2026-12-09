"""Resumo do export: python scripts/resumo_export.py > saida/fase0/resumo_export.md"""
import json
import os
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))
arts = d["artigos"]
pub = [a for a in arts if a["status"] == "published"]

print(f"# Resumo do export ({d['exportado_em']})\n")
print(f"- Total no JSON: {len(arts)}  |  status: {dict(Counter(a['status'] for a in arts))}")
print(f"- Publicados: {len(pub)}  |  com rascunho pendente: {sum(1 for a in pub if a['tem_rascunho'])}")
print(f"- Publicados em mais de uma categoria: "
      f"{sum(1 for a in pub if len([c for c in a['categorias'] if c['nome'] and c['nome'].lower() != 'uncategorized']) > 1)}")
print(f"- Publicados sem categoria: {sum(1 for a in pub if not [c for c in a['categorias'] if c['nome'] and c['nome'].lower() != 'uncategorized'])}")
print(f"- Com <table>: {sum(1 for a in pub if '<table' in a['html'].lower())}")
print(f"- Com imagem lh7-rt.googleusercontent.com: {sum(1 for a in pub if 'lh7-rt.googleusercontent.com' in a['html'])}")
print(f"- Citam 'MarcaAntiga': {sum(1 for a in pub if 'marcaantiga' in (a['html'] + a['titulo']).lower())}")
print(f"- Visualizações somadas (publicados): {sum(a['visualizacoes'] or 0 for a in pub):,}".replace(",", "."))

print("\n## Artigos publicados por coleção\n\n| Coleção | Publicados | Não publicados | Visualizações |\n|---|---:|---:|---:|")
cols = {}
for a in arts:
    c = cols.setdefault(a["colecao"]["nome"], [0, 0, 0])
    if a["status"] == "published":
        c[0] += 1
        c[2] += a["visualizacoes"] or 0
    else:
        c[1] += 1
for n, (p, np_, v) in cols.items():
    print(f"| {n} | {p} | {np_} | {v:,} |".replace(",", "."))

def linha(i, a):
    cat = ", ".join(c["nome"] for c in a["categorias"] if c["nome"]) or "-"
    return (f"| {i} | {a['titulo']} | {a['colecao']['nome']} / {cat} | "
            f"{(a['visualizacoes'] or 0):,} | {(a['ultima_publicacao'] or '')[:10]} |").replace(",", ".")

print("\n## 20 mais vistos (publicados)\n\n| # | Título | Coleção / categoria | Views | Última publicação |\n|---|---|---|---:|---|")
for i, a in enumerate(sorted(pub, key=lambda a: -(a["visualizacoes"] or 0))[:20], 1):
    print(linha(i, a))

print("\n## 20 com publicação mais antiga (publicados)\n\n| # | Título | Coleção / categoria | Views | Última publicação |\n|---|---|---|---:|---|")
for i, a in enumerate(sorted(pub, key=lambda a: a["ultima_publicacao"] or "")[:20], 1):
    print(linha(i, a))

print("\n## Não publicados (fora do CSV)\n")
for a in arts:
    if a["status"] != "published":
        print(f"- [{a['status']}] {a['titulo']} ({a['colecao']['nome']})")
