"""
Fase 5: monta saida/final/hubspot_import.csv (formato do CLAUDE.md), o checklist de revisão e a
lista de redirecionamentos dos artigos fundidos.

Entradas: saida/fase3/artigos.json (conteúdo), saida/fase1/mapa_categorias.csv (categorias e ações),
saida/fase4/novos.json (artigos novos), saida/fase3/relatorio_defasados.csv (correções manuais).

Fusões: o artigo de origem sai do CSV e ganha redirect para o artigo que fica. Quando a origem é só
uma aula em vídeo (88, 93, 95), o vídeo é anexado no fim do artigo que fica. As fusões de texto
(119, 128, 14, 412) ficam no checklist para revisão humana.

Uso: python scripts/fase5_montar_csv.py
"""
import csv
import html as H
import json
import os
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida", "final")
CABECALHO = ["URL", "TITLE", "CATEGORY", "SUBCATEGORY", "ARTICLE_BODY", "KEYWORDS", "META_DESCRIPTION", "SUBTITLE"]
MAX_POR_ARQUIVO = 400
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tabelas_em_listas  # noqa: E402  (o HubSpot descarta <table> na importação)

FUSAO_VIDEO = {88: 105, 93: 47, 95: 84}          # origem só com vídeo -> vídeo vai para o destino
FUSAO_TEXTO = {119: 18, 128: 248, 14: 92, 412: 406}


def texto(h):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")).strip()


def limpa_titulo(t):
    return re.sub(r"[​‌‍﻿]", "", t).strip()


def meta_descricao(h, titulo):
    """Primeiro parágrafo com texto (sem índice e marcadores), até 155 caracteres."""
    h = re.sub(r'<div class="neste-artigo">.*?</ul></div>', "", h, flags=re.S)
    t = ""
    for p in re.findall(r"<p[^>]*>(.*?)</p>", h, re.S | re.I):
        pt = texto(p)
        if len(pt) >= 40 and not pt.startswith("["):
            t = pt
            break
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r":$", ".", t) or titulo        # "por estas quatro vias:" -> "por estas quatro vias."
    return t if len(t) <= 155 else t[:152].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def escapar_hubl(h):
    """O HubSpot interpreta {{ }} e {% %} do corpo como código HubL e apaga o conteúdo
    (ex.: os exemplos {{1}} e {{nome}} somem). Troca as chaves por entidades HTML, que aparecem iguais na tela."""
    # Teste 1 (entidades &#123;) falhou: o HubSpot decodifica na importação. Agora: tag raw do HubL.
    n = len(re.findall(r"\{\{.*?\}\}", h, re.S))
    h = re.sub(r"(\{\{.*?\}\})", r"{% raw %}\1{% endraw %}", h, flags=re.S)
    return h, n


def videos(h):
    return re.findall(r'<div class="video[^"]*"[^>]*>\s*<iframe.*?</iframe>\s*</div>|<iframe.*?</iframe>', h, re.S | re.I)


def main():
    f3 = {a["numero"]: a for a in json.load(open(os.path.join(RAIZ, "saida", "fase3", "artigos.json"), encoding="utf-8"))["artigos"]}
    mapa = {int(r["numero"]): r for r in csv.DictReader(open(os.path.join(RAIZ, "saida", "fase1", "mapa_categorias.csv"), encoding="utf-8-sig"))}
    novos = json.load(open(os.path.join(RAIZ, "saida", "fase4", "novos.json"), encoding="utf-8"))["artigos"]
    rel = list(csv.DictReader(open(os.path.join(RAIZ, "saida", "fase3", "relatorio_defasados.csv"), encoding="utf-8-sig")))

    # Fusões de vídeo
    anexos = {}
    for origem, destino in FUSAO_VIDEO.items():
        vs = videos(f3[origem]["html"])
        assert vs, f"sem vídeo no {origem}"
        anexos.setdefault(destino, []).append((origem, vs))

    linhas, info, com_tabela, com_chaves = [], [], set(), set()
    for n, a in f3.items():
        m = mapa[n]
        if m["acao"] in ("fundir", "arquivar"):
            continue
        corpo = a["html"]
        for origem, vs in anexos.get(n, []):
            titulo_o = limpa_titulo(f3[origem]["titulo"])
            corpo += f"<h2>Vídeo: {H.escape(titulo_o)}</h2>" + "".join(vs)
        titulo = limpa_titulo(a["titulo"])
        if "<table" in corpo.lower():
            corpo, _ = tabelas_em_listas.converter(corpo)
            com_tabela.add(a["url_publica"])
        corpo, n_chaves = escapar_hubl(corpo)
        if n_chaves:
            com_chaves.add(a["url_publica"])
        linhas.append({"URL": a["url_publica"], "TITLE": titulo, "CATEGORY": m["categoria_nova"],
                       "SUBCATEGORY": m["subcategoria_nova"], "ARTICLE_BODY": corpo, "KEYWORDS": "",
                       "META_DESCRIPTION": meta_descricao(corpo, titulo), "SUBTITLE": ""})
        info.append((n, titulo, corpo, a["url_publica"]))
    for a in novos:
        a = dict(a)
        a["html"], n_chaves = escapar_hubl(a["html"])
        if n_chaves:
            com_chaves.add(a["url"])
        linhas.append({"URL": a["url"], "TITLE": a["titulo"], "CATEGORY": a["categoria_nova"], "SUBCATEGORY": a["subcategoria_nova"],
                       "ARTICLE_BODY": a["html"], "KEYWORDS": "", "META_DESCRIPTION": a["meta_description"], "SUBTITLE": ""})
        info.append(("novo", a["titulo"], a["html"], a["url"]))

    ordem_cat = ["WhatsApp Suite", "Website Suite", "ShopBot", "Integrações", "Leads e relatórios", "Conta e planos"]
    linhas.sort(key=lambda r: (ordem_cat.index(r["CATEGORY"]), r["SUBCATEGORY"], r["TITLE"]))

    # ---------------- Validação
    erros = []
    titulos = Counter(r["TITLE"].strip().lower() for r in linhas)
    erros += [f"título duplicado: {t}" for t, c in titulos.items() if c > 1]
    urls = Counter(r["URL"] for r in linhas)
    erros += [f"URL duplicada: {u}" for u, c in urls.items() if c > 1]
    for r in linhas:
        if not r["CATEGORY"].strip():
            erros.append(f"CATEGORY vazio: {r['TITLE']}")
        if not r["META_DESCRIPTION"].strip() or len(r["META_DESCRIPTION"]) > 155:
            erros.append(f"META_DESCRIPTION inválida ({len(r['META_DESCRIPTION'])}): {r['TITLE']}")
        if not r["URL"].startswith("https://help.exemplo.com.br/article/"):
            erros.append(f"URL fora do padrão: {r['URL']}")
    if erros:
        raise SystemExit("ERROS:\n" + "\n".join(erros))

    os.makedirs(SAIDA, exist_ok=True)
    arquivos = []
    for i in range(0, len(linhas), MAX_POR_ARQUIVO):
        nome = "hubspot_import.csv" if len(linhas) <= MAX_POR_ARQUIVO else f"hubspot_import_{i // MAX_POR_ARQUIVO + 1}.csv"
        with open(os.path.join(SAIDA, nome), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CABECALHO, quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(linhas[i:i + MAX_POR_ARQUIVO])
        arquivos.append(nome)
    # Releitura: cabeçalho exato e total
    with open(os.path.join(SAIDA, arquivos[0]), encoding="utf-8") as f:
        primeira = f.readline().strip()
        assert primeira == ",".join(f'"{c}"' for c in CABECALHO), primeira
    total_lido = sum(sum(1 for _ in csv.DictReader(open(os.path.join(SAIDA, a), encoding="utf-8"))) for a in arquivos)
    assert total_lido == len(linhas), (total_lido, len(linhas))

    # CSV de correção pós-importação: artigos que tinham tabela ou chaves {{ }} (reimportar com "substituir")
    with open(os.path.join(SAIDA, "hubspot_import_correcoes.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CABECALHO, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows([r for r in linhas if r["URL"] in com_tabela | com_chaves])
    assert not any("<table" in r["ARTICLE_BODY"].lower() for r in linhas), "sobrou tabela"
    assert not any(re.search(r"\{\{", re.sub(r"\{% raw %\}.*?\{% endraw %\}", "", r["ARTICLE_BODY"], flags=re.S)) for r in linhas), "sobrou chave HubL"
    with open(os.path.join(SAIDA, "hubspot_import_teste_428.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CABECALHO, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows([r for r in linhas if "/article/428-" in r["URL"]])
    print(f"correções: {len(com_tabela)} com tabela + {len(com_chaves)} com chaves = {len(com_tabela | com_chaves)} artigos")

    # ---------------- Redirecionamentos das fusões
    with open(os.path.join(SAIDA, "redirecionamentos_fusoes.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["url_antiga", "redirecionar_para", "motivo"])
        for origem, destino in {**FUSAO_VIDEO, **FUSAO_TEXTO}.items():
            w.writerow([f3[origem]["url_publica"], f3[destino]["url_publica"], f"artigo {origem} fundido no {destino}"])

    # ---------------- Checklist
    def lista(titulo_secao, itens, vazio="Nenhum."):
        return f"\n## {titulo_secao} ({len(itens)})\n\n" + ("\n".join(itens) if itens else vazio) + "\n"

    def item(n, t, url, extra=""):
        rot = f"[novo] {t}" if n == "novo" else f"{n} · {t}"
        return f"- [ ] {rot} — {url}" + (f" — {extra}" if extra else "")

    tabelas = [item(n, t, u, "tabela convertida em lista: conferir a leitura no HubSpot") for n, t, c, u in info if u in com_tabela]
    google = [item(n, t, u, f"{len(re.findall(r'lh7-rt.googleusercontent.com', c))} imagem(ns)") for n, t, c, u in info if "lh7-rt.googleusercontent.com" in c]
    prints = [item(n, t, u, f"{c.count('[PRINT:')} marcador(es)") for n, t, c, u in info if "[PRINT:" in c]
    verif = [item(n, t, u, f"{c.count('[VERIFICAR COM O TIME:')} marcador(es)") for n, t, c, u in info if "[VERIFICAR COM O TIME:" in c]
    fus = [f"- [ ] {o} → {d}: incorporar no {d} o que o {o} tem de diferente ({limpa_titulo(f3[o]['titulo'])}); "
           f"depois conferir o texto do {d}" for o, d in FUSAO_TEXTO.items()]
    fus += [f"- [x] {o} → {d}: vídeo anexado automaticamente no fim do {d} (conferir posição)" for o, d in FUSAO_VIDEO.items()]
    manuais = [r for r in rel if r["tipo_correcao"] == "manual" and int(r["numero"]) in {x[0] for x in info if x[0] != "novo"}]
    sev = Counter(r["severidade"] for r in manuais)
    manual_alta = [f"- [ ] {r['numero']} · {r['titulo']} — {r['problema']}" for r in manuais if r["severidade"] == "alta"]

    md = f"""# Checklist de revisão antes de publicar

Gerado por `scripts/fase5_montar_csv.py`. Arquivo de importação: `saida/final/{', '.join(arquivos)}`
({len(linhas)} artigos: {len(linhas) - len(novos)} migrados + {len(novos)} novos). Todos entram no HubSpot como **rascunho**.

## Antes de importar

- [ ] Fazer o teste de importação de 1 artigo (sugestão: 425) e conferir se o HubSpot mantém os `id` dos títulos
      e se os links do índice "Neste artigo" rolam até a seção. Se remover os `id`, avisar antes da importação total.
- [ ] Confirmar o formato da URL final no HubSpot e, se for preciso, trocar os links internos (hoje apontam para
      `https://help.exemplo.com.br/article/...`, que vai redirecionar).
- [ ] Confirmar se as imagens hospedadas no Help Scout (s3.amazonaws.com/helpscout.net) continuam no ar depois
      do cancelamento do Help Scout ou se precisam ser copiadas para o HubSpot.
- [ ] Criar as categorias e subcategorias no HubSpot antes de importar (6 categorias, 33 subcategorias).
- [ ] Criar os redirects das fusões (`saida/final/redirecionamentos_fusoes.csv`) e o redirect `/article/*` → `/pt-br/article/*`.
{lista("Artigos que tinham tabela (o HubSpot descarta tabela: convertidas em listas por scripts/tabelas_em_listas.py; reimportar saida/final/hubspot_import_tabelas.csv com 'substituir')", tabelas)}
{lista("Artigos com imagens temporárias do Google Docs (já quebradas: refazer os prints)", google)}
{lista("Artigos com marcador [PRINT]", prints)}
{lista("Artigos com marcador [VERIFICAR COM O TIME] (não publicar antes de resolver)", verif)}
{lista("Fusões", fus)}
## Correções manuais pendentes da Fase 3 ({len(manuais)}: {sev['alta']} alta, {sev['média']} média, {sev['baixa']} baixa)

Lista completa em `saida/fase3/relatorio_defasados.csv`. As de severidade alta:

{chr(10).join(manual_alta)}
"""
    open(os.path.join(SAIDA, "checklist_revisao.md"), "w", encoding="utf-8").write(md)

    print(f"CSV: {arquivos} | {len(linhas)} artigos ({len(linhas) - len(novos)} migrados + {len(novos)} novos)")
    print("por categoria:", dict(Counter(r["CATEGORY"] for r in linhas)))
    print(f"subcategorias: {len({(r['CATEGORY'], r['SUBCATEGORY']) for r in linhas})} | sem subcategoria: {sum(1 for r in linhas if not r['SUBCATEGORY'])}")
    print(f"tabelas: {len(tabelas)} | google: {len(google)} | print: {len(prints)} | verificar: {len(verif)} | manuais: {dict(sev)}")
    print("meta > 150:", sum(1 for r in linhas if len(r["META_DESCRIPTION"]) > 150), "| meta = título (sem parágrafo):",
          sum(1 for r in linhas if r["META_DESCRIPTION"] == r["TITLE"]))


if __name__ == "__main__":
    main()
