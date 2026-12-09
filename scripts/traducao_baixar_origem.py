"""
Tradução da central (25/11/2026), passo 1: baixa a versão publicada de cada artigo de help.exemplo.com.br.
A versão no ar é a fonte, porque vários artigos foram mexidos depois dos CSVs (editor do HubSpot, slugs sem "novo-").
Saída: saida/traducao/origem.json (lista com url, slug, titulo, subtitulo, categoria, subcategoria, meta, corpo).
"""
import html
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida", "traducao")
os.makedirs(SAIDA, exist_ok=True)
D = "https://help.exemplo.com.br"
UA = {"User-Agent": "Mozilla/5.0"}


def baixar(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8")


def bloco_div(s, marcador):
    """Devolve o HTML de dentro da <div> que contém o marcador, contando aberturas e fechamentos."""
    i = s.find(marcador)
    if i < 0:
        return None
    ini = s.find(">", i) + 1
    prof, pos = 1, ini
    for m in re.finditer(r"<(/?)div\b", s[ini:]):
        prof += -1 if m.group(1) else 1
        if prof == 0:
            return s[ini:ini + m.start()]
    return None


def texto(padrao, s):
    m = re.search(padrao, s, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""


def artigo(url):
    s = baixar(url + "?cb=trad1")
    migalhas = re.findall(r'<a[^>]*class="[^"]*hs-kb-breadcrumb[^"]*"[^>]*>(.*?)</a>', s, re.S)
    return {
        "url": url,
        "slug": url.rsplit("/", 1)[-1],
        "titulo": texto(r"<h1[^>]*>(.*?)</h1>", s),
        "subtitulo": texto(r'<h3[^>]*class="[^"]*kb-article-subtitle[^"]*"[^>]*>(.*?)</h3>', s),
        "meta": texto(r'<meta name="description" content="([^"]*)"', s),
        "migalhas": [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in migalhas],
        "corpo": bloco_div(s, 'id="hs_cos_wrapper_kb-article-module-5_"'),
    }


mapa = baixar(D + "/sitemap.xml?cb=trad1")
urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", mapa) if "/article/" in u]
with ThreadPoolExecutor(8) as ex:
    arts = list(ex.map(artigo, urls))
sem = [a["url"] for a in arts if not a["corpo"] or not a["titulo"]]
json.dump(arts, open(os.path.join(SAIDA, "origem.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(arts), "artigos; sem corpo ou título:", sem)
print("exemplo de migalhas:", arts[0]["migalhas"], "| subtítulo:", arts[0]["subtitulo"][:60])
print("caracteres de texto (sem tags):", sum(len(re.sub(r"<[^>]+>", "", a["corpo"] or "")) for a in arts))
