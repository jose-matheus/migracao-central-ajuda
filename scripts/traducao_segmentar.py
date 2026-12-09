"""
Tradução da central, passo 2: separa o texto traduzível de cada artigo (saida/traducao/origem.json) em trechos.

- Cada trecho é o conteúdo de um bloco (parágrafo, item de lista, título, célula...) com as marcações internas
  trocadas por marcadores curtos (<x1>...</x1>, <x2/>), para a tradução não mexer em links, imagens e atributos.
- Texto alternativo de imagem, título e meta description viram trechos próprios.
- Blocos de código (<pre>), scripts e estilos não são traduzidos.
- Trechos iguais são traduzidos uma vez só.
Saída: saida/traducao/segmentos.json (id -> texto), saida/traducao/estrutura.json (como remontar cada artigo)
e saida/traducao/lotes/lote_NN.json (lotes de trechos para traduzir).
"""
import html
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "saida", "traducao")
LOTES = os.path.join(PASTA, "lotes")
os.makedirs(LOTES, exist_ok=True)

BLOCO = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "div", "blockquote", "table", "thead", "tbody",
         "tfoot", "tr", "td", "th", "figure", "figcaption", "iframe", "hr", "section", "dl", "dt", "dd", "caption",
         "video", "source", "center", "article", "header", "footer", "nav", "main", "aside", "form", "button"}
PULAR = {"pre", "script", "style"}
TAG = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)
NOME = re.compile(r"<\s*/?\s*([a-zA-Z0-9]+)")
ALT = re.compile(r'(\balt=")([^"]*)(")')
ARQUIVO = re.compile(r"^[\w.\-]+\.(png|jpe?g|gif|webp|svg)$", re.I)

segmentos = {}   # texto -> id
textos = {}      # id -> texto


def sid(texto):
    if texto not in segmentos:
        i = "s%05d" % (len(segmentos) + 1)
        segmentos[texto] = i
        textos[i] = texto
    return segmentos[texto]


def traduzivel(t):
    limpo = html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
    return bool(re.search(r"[A-Za-zÀ-ÿ]{2,}", limpo)) and not re.fullmatch(r"https?://\S+", limpo)


def marcar(tokens):
    """Troca as tags internas por marcadores numerados. Devolve (texto com marcadores, lista de tags originais)."""
    saida, tags, pilha = [], [], []
    for t in tokens:
        if t.startswith("<") and not t.startswith("<!--"):
            nome = (NOME.match(t).group(1) if NOME.match(t) else "").lower()
            if re.match(r"<\s*/", t):
                tags.append(t)
                if pilha:
                    # fechamento ligado à abertura pelo número: </xN> fecha <xN>, mesmo se a ordem mudar na tradução
                    saida.append(f"</x{pilha.pop()}>")
                    tags[-1] = ("FECHA", t)
                else:
                    saida.append(f"<x{len(tags)}/>")
            elif t.rstrip().endswith("/>") or nome in ("img", "br", "wbr", "input"):
                tags.append(t)
                saida.append(f"<x{len(tags)}/>")
            else:
                tags.append(t)
                pilha.append(len(tags))
                saida.append(f"<x{len(tags)}>")
        else:
            saida.append(t)
    return "".join(saida), tags


def segmentar(corpo):
    """Devolve a estrutura do corpo: lista de pedaços fixos (str) e trechos ({"s": id, "tags": [...], "a": antes, "d": depois})."""
    # texto alternativo das imagens vira trecho próprio
    def troca_alt(m):
        v = m.group(2)
        if traduzivel(v) and not ARQUIVO.match(v.strip()):
            return f'{m.group(1)}⟦ALT:{sid(html.unescape(v))}⟧{m.group(3)}'
        return m.group(0)
    corpo = ALT.sub(troca_alt, corpo)

    partes = [p for p in TAG.split(corpo) if p != ""]
    estrutura, atual, pular = [], [], None

    def fechar():
        if not atual:
            return
        bruto = "".join(atual)
        if traduzivel(bruto):
            m = re.match(r"^(\s*)(.*?)(\s*)$", bruto, re.S)
            meio_tokens = [p for p in TAG.split(m.group(2)) if p != ""]
            texto, tags = marcar(meio_tokens)
            estrutura.append({"s": sid(texto), "tags": tags, "a": m.group(1), "d": m.group(3)})
        else:
            estrutura.append(bruto)
        atual.clear()

    for p in partes:
        if p.startswith("<") and not p.startswith("<!--"):
            nome = (NOME.match(p).group(1) if NOME.match(p) else "").lower()
            fecha = bool(re.match(r"<\s*/", p))
            if pular:
                estrutura.append(p)
                if fecha and nome == pular:
                    pular = None
                continue
            if nome in PULAR and not fecha:
                fechar()
                estrutura.append(p)
                pular = nome
                continue
            if nome in BLOCO:
                fechar()
                estrutura.append(p)
                continue
            atual.append(p)
        else:
            if pular:
                estrutura.append(p)
            else:
                atual.append(p)
    fechar()
    # junta pedaços fixos vizinhos
    junto = []
    for e in estrutura:
        if isinstance(e, str) and junto and isinstance(junto[-1], str):
            junto[-1] += e
        else:
            junto.append(e)
    return junto


from traducao_segmentar_lib import aplicar_tags  # noqa: E402


def remontar(estrutura, trad):
    """Teste de ida e volta: com trad = original, o HTML tem de sair igual ao de entrada (fora os alts marcados)."""
    out = []
    for e in estrutura:
        if isinstance(e, str):
            out.append(e)
        else:
            t = trad[e["s"]]
            out.append(e["a"] + aplicar_tags(t, e["tags"]) + e["d"])
    h = "".join(out)
    return re.sub("⟦ALT:(s\\d+)⟧", lambda m: html.escape(trad[m.group(1)], quote=True), h)


arts = json.load(open(os.path.join(PASTA, "origem.json"), encoding="utf-8"))
estrut = []
for a in arts:
    estrut.append({"url": a["url"], "slug": a["slug"], "titulo": sid(a["titulo"]),
                   "meta": sid(a["meta"]) if a["meta"].strip() else None, "corpo": segmentar(a["corpo"])})

# conferência de ida e volta
ident = {i: (html.unescape(t) if False else t) for i, t in textos.items()}
erros = 0
for a, e in zip(arts, estrut):
    volta = remontar(e["corpo"], ident)
    orig = ALT.sub(lambda m: m.group(1) + (html.escape(html.unescape(m.group(2)), quote=True)
                   if traduzivel(m.group(2)) and not ARQUIVO.match(m.group(2).strip()) else m.group(2)) + m.group(3), a["corpo"])
    if volta != orig:
        erros += 1
        if erros <= 3:
            k = next(i for i in range(min(len(volta), len(orig))) if volta[i] != orig[i]) if volta[:len(orig)] != orig[:len(volta)] else min(len(volta), len(orig))
            print("diferença em", a["slug"], "| original:", repr(orig[k-60:k+60]), "| remontado:", repr(volta[k-60:k+60]))
print("artigos que não voltam iguais:", erros)

json.dump(textos, open(os.path.join(PASTA, "segmentos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(estrut, open(os.path.join(PASTA, "estrutura.json"), "w", encoding="utf-8"), ensure_ascii=False)

# lotes de até ~9 mil caracteres, mantendo a ordem dos artigos (contexto)
for f in os.listdir(LOTES):
    if f.startswith("lote_"):
        os.remove(os.path.join(LOTES, f))
lotes, atual, tam = [], {}, 0
for i, t in textos.items():
    if tam + len(t) > 9000 and atual:
        lotes.append(atual); atual, tam = {}, 0
    atual[i] = t; tam += len(t)
if atual:
    lotes.append(atual)
for n, l in enumerate(lotes, 1):
    json.dump(l, open(os.path.join(LOTES, "lote_%02d.json" % n), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(textos), "trechos únicos;", sum(len(t) for t in textos.values()), "caracteres;", len(lotes), "lotes")
