"""
Fase 2: padroniza títulos (H2/H3 com id) e cria o índice "Neste artigo".

Mexe só nos títulos e insere o bloco do índice. Imagens, vídeos, tabelas, links e o texto
ficam como estão: o resto do HTML é preservado byte a byte (substituição pontual, sem re-serializar).

Uso:
    python scripts/fase2_titulos_indice.py --teste 74 328 425   # gera antes/depois em saida/fase2/teste/
    python scripts/fase2_titulos_indice.py --todos              # (só depois de aprovado) saida/fase2/artigos.json
"""
import argparse
import csv
import difflib
import html as H
import json
import os
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Índice só com 3+ seções (H2). H3 entram no índice quando o artigo é longo.
MIN_SECOES = 3
LONGO_CHARS = 5000
MAX_H3_NO_INDICE = 15

RE_TITULO = re.compile(r"<(h[1-6])(\s[^>]*)?>(.*?)</\1\s*>", re.I | re.S)
RE_P_NEGRITO = re.compile(
    # O miolo não pode atravessar outro <p> (senão o casamento engole parágrafos vizinhos).
    # Nem fechar o negrito no meio: "<p><b>2 -</b> texto <b>x</b></p>" não é parágrafo inteiro em negrito.
    r"<p(\s[^>]*)?>\s*<(strong|b)(\s[^>]*)?>((?:(?!</?p[\s>]|</(?:strong|b)>).)*?)</\2>\s*(?:<br\s*/?>\s*|&nbsp;\s*)*</p>",
    re.I | re.S)
RE_PREFIXO_SECAO = re.compile(r"^(etapa|passo|parte|m[eé]todo|op[cç][aã]o)\s*\d+", re.I)
RE_NUMERADO = re.compile(r"^\d+\s*[\.\)\-–]")
RE_SUBNUMERADO = re.compile(r"^\d+\.\d+")
# Texto mínimo depois de um parágrafo numerado em negrito para ele contar como seção
# (passo a passo costuma ser "1. Clique em X" + uma imagem; seção tem parágrafos ou subtítulos).
MIN_CONTEUDO_SECAO = 200


def dentro_de(html, pos, tags=("li", "td", "th", "blockquote")):
    """Posição está dentro de lista, célula de tabela ou citação?"""
    antes = html[:pos].lower()
    for t in tags:
        if len(re.findall(rf"<{t}[\s>]", antes)) > len(re.findall(rf"</{t}\s*>", antes)):
            return True
    return False


def texto(fragmento):
    t = H.unescape(re.sub(r"<[^>]+>", " ", fragmento)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t).strip()


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    t = t[:60].rsplit("-", 1)[0] if len(t) > 60 else t
    return t or "secao"


def negrito_vira_titulo(inner):
    """Parágrafo inteiro em negrito é título de seção? (regras conservadoras)"""
    if re.search(r"<(img|iframe|a|table|ul|ol)\b", inner, re.I):
        return False
    t = texto(inner)
    if not (3 <= len(t) <= 120):
        return False
    if RE_SUBNUMERADO.match(t) and len(t) <= 90:   # "6.3. Botões": numeração de subseção é sempre título
        return True
    if RE_NUMERADO.match(t):                  # numerado: decidido depois, pelo conteúdo que segue
        return "numerado"
    if t.endswith(":"):                       # rótulo ("Mensagem:", "Dica:")
        return False
    if not t[0].isalpha():                    # começa com emoji, símbolo ou "**"
        return bool(RE_PREFIXO_SECAO.match(t))
    if re.match(r"^(ol[aá]|oi)\b", t, re.I):  # saudação ("Olá! Como vai?") não é seção
        return False
    if RE_PREFIXO_SECAO.match(t):             # "Etapa 1: ...", "Método 2 ..."
        return True
    if t.endswith("?"):                       # pergunta ("Como configurar?")
        return True
    if t[-1] in ".!;,":                       # frase com pontuação final = texto, não título
        return False
    return len(t) <= 70


def processar(art_html, comprimento_texto):
    """Devolve (novo_html, info)."""
    cands = []  # (inicio, fim, tipo, nivel_original, inner, attrs)
    for m in RE_TITULO.finditer(art_html):
        cands.append((m.start(), m.end(), "h", int(m.group(1)[1]), m.group(3), m.group(2) or ""))
    ocupados = [(c[0], c[1]) for c in cands]
    passos_ignorados = 0
    numerados = []
    for m in RE_P_NEGRITO.finditer(art_html):
        if any(a <= m.start() < b for a, b in ocupados):
            continue
        if dentro_de(art_html, m.start()):   # negrito dentro de lista/tabela não é título
            continue
        inner = m.group(4)
        r = negrito_vira_titulo(inner)
        if r == "numerado":
            numerados.append((m.start(), m.end(), "p", None, inner, ""))
        elif r:
            cands.append((m.start(), m.end(), "p", None, inner, ""))
    # Parágrafo numerado em negrito só vira título se vier seguido de conteúdo de seção.
    # Também vira título quando abre uma numeração de subseções ("2. Por que..." seguido de "2.1 ...").
    todos = sorted([(c[0], texto(c[4])) for c in cands] + [(n[0], texto(n[4])) for n in numerados])
    for n in numerados:
        t = texto(n[4])
        num = re.match(r"\d+(?:\.\d+)*", t).group(0)
        prox = next((x for x in todos if x[0] > n[0]), (len(art_html), ""))
        abre_sub = prox[1].startswith(num + ".") and RE_SUBNUMERADO.match(prox[1])
        if abre_sub or len(texto(art_html[n[1]:prox[0]])) >= MIN_CONTEUDO_SECAO:
            cands.append(n)
        else:
            passos_ignorados += 1
    cands.sort()

    # Títulos vazios (só &nbsp;/<br>) não viram seção.
    cands = [c for c in cands if texto(c[4])]

    # Níveis: o nível mais alto usado vira H2, o seguinte H3, os demais H3.
    niveis = sorted({c[3] for c in cands if c[2] == "h"})
    mapa_nivel = {n: (2 if i == 0 else 3) for i, n in enumerate(niveis)}
    tem_titulo_real = bool(niveis)

    secoes = []  # (nivel_novo, texto, id)
    usados = set()
    substituicoes = []
    viu_h2 = False
    for ini, fim, tipo, nivel, inner, attrs in cands:
        t = texto(inner)
        if RE_SUBNUMERADO.match(t):           # "2.1 ..." é subseção
            novo = 3
        elif RE_NUMERADO.match(t):            # "2. ..." é seção
            novo = 2
        elif tipo == "h":
            novo = mapa_nivel[nivel]
        else:
            novo = 3 if (tem_titulo_real and viu_h2) else 2
        if novo == 2:
            viu_h2 = True
        base = slug(t)
        sid, k = base, 2
        while sid in usados:
            sid, k = f"{base}-{k}", k + 1
        usados.add(sid)
        # Conteúdo do título: tira só o <strong>/<b> que embrulha tudo (o título já é negrito).
        conteudo = inner.strip()
        m2 = re.fullmatch(r"<(strong|b)(\s[^>]*)?>(.*)</\1>", conteudo, re.S | re.I)
        if m2:
            conteudo = m2.group(3).strip()
        # Mantém atributos originais que não sejam id (ex.: style), sem o id antigo gerado pelo Help Scout.
        attrs_limpos = re.sub(r'\s+id="[^"]*"', "", attrs)
        substituicoes.append((ini, fim, f'<h{novo} id="{sid}"{attrs_limpos}>{conteudo}</h{novo}>'))
        secoes.append((novo, t, sid))

    novo_html = art_html
    for ini, fim, rep in sorted(substituicoes, reverse=True):
        novo_html = novo_html[:ini] + rep + novo_html[fim:]

    qtd_h2 = sum(1 for s in secoes if s[0] == 2)
    indice = qtd_h2 >= MIN_SECOES
    obs = []
    if indice:
        longo = comprimento_texto >= LONGO_CHARS and sum(1 for s in secoes if s[0] == 3) <= MAX_H3_NO_INDICE
        itens, aberto = [], False
        for nivel, t, sid in secoes:
            if nivel == 2:
                if aberto:
                    itens.append("</ul></li>")
                    aberto = False
                itens.append(f'<li><a href="#{sid}">{H.escape(t)}</a>')
                itens.append("</li>")
            elif longo:
                if itens and itens[-1] == "</li>":
                    itens.pop()
                    itens.append("<ul>")
                    aberto = True
                if aberto:
                    itens.append(f'<li><a href="#{sid}">{H.escape(t)}</a></li>')
        if aberto:
            itens.append("</ul></li>")
        bloco = ('<div class="neste-artigo"><p><strong>Neste artigo</strong></p><ul>'
                 + "".join(itens) + "</ul></div>")
        # Logo após o primeiro parágrafo com texto, se ele vier antes do primeiro título.
        primeiro_titulo = re.search(r"<h[23] id=", novo_html)
        pos = None
        for mp in re.finditer(r"<p(\s[^>]*)?>.*?</p>", novo_html, re.S | re.I):
            if primeiro_titulo and mp.start() > primeiro_titulo.start():
                break
            if texto(mp.group(0)):
                pos = mp.end()
                break
        if pos is None:
            pos = primeiro_titulo.start() if primeiro_titulo else 0
            obs.append("Sem parágrafo antes do primeiro título: índice no topo.")
        novo_html = novo_html[:pos] + bloco + novo_html[pos:]
        if longo and any(s[0] == 3 for s in secoes):
            obs.append("Artigo longo: índice inclui H3.")
    if passos_ignorados:
        obs.append(f"{passos_ignorados} passo(s) numerado(s) em negrito mantido(s) como parágrafo (não são seções).")
    info = {"qtd_secoes": qtd_h2, "qtd_subsecoes": sum(1 for s in secoes if s[0] == 3),
            "indice_criado": indice, "secoes": secoes, "observacao": " ".join(obs)}
    return novo_html, info


def carregar():
    d = json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))
    mapa = {int(r["numero"]): r for r in csv.DictReader(
        open(os.path.join(RAIZ, "saida", "fase1", "mapa_categorias.csv"), encoding="utf-8-sig"))}
    return d, mapa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teste", nargs="+", type=int)
    ap.add_argument("--todos", action="store_true")
    a = ap.parse_args()
    d, mapa = carregar()
    arts = {x["numero"]: x for x in d["artigos"]}

    if a.teste:
        pasta = os.path.join(RAIZ, "saida", "fase2", "teste")
        os.makedirs(pasta, exist_ok=True)
        for n in a.teste:
            art = arts[n]
            novo, info = processar(art["html"], len(texto(art["html"])))
            open(os.path.join(pasta, f"{n}_antes.html"), "w", encoding="utf-8").write(art["html"])
            open(os.path.join(pasta, f"{n}_depois.html"), "w", encoding="utf-8").write(novo)
            quebra = lambda s: re.sub(r"(<(?:p|h[1-6]|div|ul|li|table|tr)[\s>])", r"\n\1", s).splitlines()
            diff = difflib.unified_diff(quebra(art["html"]), quebra(novo), "antes", "depois", lineterm="", n=0)
            open(os.path.join(pasta, f"{n}_diff.txt"), "w", encoding="utf-8").write("\n".join(diff))
            print(f"\n### {n} {art['titulo']} ({len(texto(art['html']))} caracteres)")
            print(f"H2: {info['qtd_secoes']} | H3: {info['qtd_subsecoes']} | índice: {info['indice_criado']} | {info['observacao']}")
            for nivel, t, sid in info["secoes"]:
                print(f"  {'  ' if nivel == 3 else ''}h{nivel} #{sid}  {t}")
        return

    if a.todos:
        saida = os.path.join(RAIZ, "saida", "fase2")
        os.makedirs(saida, exist_ok=True)
        novos, rel = [], []
        for art in d["artigos"]:
            m = mapa[art["numero"]]
            if m["acao"] == "arquivar":
                continue
            novo, info = processar(art["html"], len(texto(art["html"])))
            c = dict(art)
            c["html"] = novo
            c["categoria_nova"], c["subcategoria_nova"], c["acao_fase1"] = m["categoria_nova"], m["subcategoria_nova"], m["acao"]
            novos.append(c)
            rel.append({"numero": art["numero"], "url": art["url_publica"], "titulo": art["titulo"],
                        "qtd_secoes": info["qtd_secoes"], "qtd_subsecoes": info["qtd_subsecoes"],
                        "indice_criado": "sim" if info["indice_criado"] else "não",
                        "observacao": info["observacao"]})
        json.dump({"origem": "dados/export/artigos.json + saida/fase1/mapa_categorias.csv",
                   "total": len(novos), "artigos": novos},
                  open(os.path.join(saida, "artigos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        with open(os.path.join(saida, "relatorio.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rel[0]), quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(rel)
        print(f"{len(novos)} artigos processados; índice criado em {sum(r['indice_criado'] == 'sim' for r in rel)}.")


if __name__ == "__main__":
    main()
