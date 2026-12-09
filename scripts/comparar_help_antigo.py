"""
Compara o texto de artigos da central antiga (help.exemplo.com.br, Help Scout) com a central nova (HubSpot).
Uso: python scripts/comparar_help_antigo.py 341 236 ...
Grava saida/comparacao/<num>.txt com as frases que só existem em uma das versões.
"""
import difflib
import html
import json
import os
import re
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida", "comparacao")
os.makedirs(SAIDA, exist_ok=True)
NOVA = "https://00000000.hs-sites.com/pt-br/article/"
arts = {str(a["numero"]): a for a in json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))["artigos"]}


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def texto(h):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<img[^>]*>", " [imagem] ", h)
    h = re.sub(r"(?i)</?(p|li|h\d|br|div|tr)[^>]*>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return [re.sub(r"\s+", " ", l).strip() for l in t.split("\n") if re.sub(r"\s+", " ", l).strip()]


def corpo_antigo(h):
    m = re.search(r'(?is)<article[^>]*id="fullArticle"[^>]*>(.*?)</article>', h)
    return m.group(1) if m else h


def corpo_novo(h):
    # o nome da classe também aparece no CSS do cabeçalho: procurar a tag de abertura no corpo da página
    m = re.search(r'<[a-z]+[^>]*class="[^"]*\bhs-kb-content\b(?!-)[^"]*"', h[h.find("</head>"):])
    i = h.find("</head>") + m.start()
    h1 = h.find("<h1", i)
    f = h.find("hs-kb-feedback", i)
    return h[h1 if h1 > 0 else i:f if f > 0 else None]


for num in sys.argv[1:]:
    a = arts[num]
    url_antiga = a["url_publica"]
    slug = url_antiga.split("/article/")[1]
    antigo = texto(corpo_antigo(baixar(url_antiga)))
    novo = texto(corpo_novo(baixar(NOVA + slug)))
    # frases (normalizadas) que só aparecem de um lado
    norm = lambda s: re.sub(r"[^\w]+", " ", s.lower()).strip()
    sa, sn = {norm(x): x for x in antigo}, {norm(x): x for x in novo}
    so_antigo = [sa[k] for k in sa if k not in sn and k != "imagem"]
    so_novo = [sn[k] for k in sn if k not in sa and k != "imagem"]
    linhas = [f"{num} | {a['titulo']}", f"antigo: {url_antiga}", f"novo:   {NOVA}{slug}",
              f"imagens: antigo {sum(x.count('[imagem]') for x in antigo)} / novo {sum(x.count('[imagem]') for x in novo)}", "",
              "--- só na central antiga ---"] + so_antigo + ["", "--- só na central nova ---"] + so_novo
    open(os.path.join(SAIDA, f"{num}.txt"), "w", encoding="utf-8").write("\n".join(linhas))
    print(num, "antigo", len(antigo), "novo", len(novo), "| só antigo", len(so_antigo), "| só novo", len(so_novo))
