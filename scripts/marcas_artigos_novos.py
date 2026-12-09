"""
Tira as marcas internas ([VERIFICAR COM O TIME: ...], [PRINT: ...]) dos 8 artigos novos publicados, para a central
poder ir para o domínio help.exemplo.com.br. Onde o Brain ou a tela da plataforma responde à marca, o texto entra;
onde não responde, a marca sai e a pergunta fica registrada em saida/marcas/perguntas_para_o_time.md.

Fontes:
- conectar: canon precos-e-planos (2026-11-09): "Duas conexões: Plataforma e Coexistência (a Coexistência fica mais barata)".
- limite de acessos: tela Dashboard da conta interna (19/11/2026), quadro "Todos os Acessos" com "Acessos únicos ao site".
Saída: saida/marcas/<slug>.html e saida/final/hubspot_import_marcas.csv (publicado + substituir).
Uso: python scripts/marcas_artigos_novos.py [trechos-de-slug...]  (sem argumento: os 8)
"""
import csv
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
PASTA = os.path.join(RAIZ, "saida", "marcas")
os.makedirs(PASTA, exist_ok=True)
MARCA = re.compile(r"<p[^>]*>(?:(?!</p>).)*\[(?:VERIFICAR|PRINT|CONFERIR)[^\]]*\](?:(?!</p>).)*</p>", re.S | re.I)

# Trocas além de tirar a marca: (texto exato da marca, HTML que entra no lugar do parágrafo)
TROCAS = {
    "se a forma de conexão influencia o plano contratado":
        "<p>A forma de conexão também muda o valor do plano: o WhatsApp Suite tem preços para Coexistence e para API "
        "oficial (Plataforma), e o Coexistence sai mais barato. Para conhecer os valores, fale com o nosso time comercial.</p>",
    "onde fica a tela de acompanhamento de consumo":
        "<p>Para saber quanto da faixa de contatos a sua conta já usou no mês, fale com o nosso time de suporte pelo chat "
        "dentro da plataforma.</p>",
    "onde o cliente vê quantos acessos o site já teve no mês":
        "<p>No <strong>Dashboard</strong> da plataforma, o quadro <strong>Todos os Acessos</strong> mostra os acessos únicos "
        "ao site no período selecionado. Para saber quanto da faixa contratada já foi usado no mês, fale com o nosso time "
        "de suporte pelo chat dentro da plataforma.</p>",
}

filtro = sys.argv[1:]
linhas = []
for r in csv.DictReader(open(os.path.join(FINAL, "hubspot_import.csv"), encoding="utf-8")):
    slug = r["URL"].split("/article/")[1]
    if not slug.startswith("novo-") or (filtro and not any(f in slug for f in filtro)):
        continue
    corpo = r["ARTICLE_BODY"]
    achadas = MARCA.findall(corpo)
    if not achadas:
        continue
    novo = corpo
    for p in achadas:
        troca = next((html for chave, html in TROCAS.items() if chave in p), "")
        novo = novo.replace(p, troca, 1)
    assert not re.search(r"\[(VERIFICAR|PRINT|CONFERIR)", novo, re.I), slug
    novo = re.sub(r"(<br>\s*){2,}", "<br>", novo)
    open(os.path.join(PASTA, slug + ".html"), "w", encoding="utf-8").write(novo)
    r["ARTICLE_BODY"] = novo
    linhas.append(r)
    print(f"{slug}: {len(achadas)} parágrafo(s) com marca; {sum(any(c in p for c in TROCAS) for p in achadas)} trocado(s) por texto")

destino = os.path.join(FINAL, "hubspot_import_marcas.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)
print("ok:", destino, len(linhas), "artigos")
