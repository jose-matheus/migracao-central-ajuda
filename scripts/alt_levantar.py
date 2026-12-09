"""Levanta as imagens sem texto alternativo (alt) nos corpos dos artigos.

Uso: python scripts/alt_levantar.py <arquivo_json_dos_corpos>
O JSON de entrada é uma lista de {"id", "lang", "path", "nome", "corpo"} baixada do HubSpot.
Gera saida/alt/imagens.json: uma entrada por src único, com o contexto (título do artigo,
subtítulo e texto mais próximos antes da imagem) em cada idioma em que aparece.
"""
import collections
import html
import json
import re
import sys
from pathlib import Path

entrada = Path(sys.argv[1])
artigos = json.loads(entrada.read_text(encoding="utf-8"))

IMG = re.compile(r"<img\b[^>]*>", re.I)
SRC = re.compile(r'\bsrc="([^"]+)"', re.I)
ALT = re.compile(r'\balt="([^"]*)"', re.I)
HEAD = re.compile(r"<h[1-4][^>]*>(.*?)</h[1-4]>", re.I | re.S)


def texto(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


imagens = collections.OrderedDict()
total = sem_alt = 0
for a in artigos:
    corpo = a["corpo"] or ""
    for m in IMG.finditer(corpo):
        total += 1
        tag = m.group(0)
        alt = ALT.search(tag)
        if alt and alt.group(1).strip():
            continue
        sem_alt += 1
        s = SRC.search(tag)
        if not s:
            continue
        src = html.unescape(s.group(1))
        antes = corpo[: m.start()]
        heads = HEAD.findall(antes)
        sub = texto(heads[-1]) if heads else ""
        ctx = texto(antes)[-300:]
        depois = texto(corpo[m.end():])[:120]
        item = imagens.setdefault(src, {"src": src, "usos": []})
        item["usos"].append({"id": a["id"], "lang": a["lang"], "artigo": a["nome"],
                             "subtitulo": sub, "antes": ctx, "depois": depois})

saida = Path("saida/alt")
saida.mkdir(parents=True, exist_ok=True)
(saida / "imagens.json").write_text(json.dumps(list(imagens.values()), ensure_ascii=False, indent=1),
                                    encoding="utf-8")
langs = collections.Counter(u["lang"] for i in imagens.values() for u in i["usos"])
print(f"imagens: {total}  sem alt: {sem_alt}  src únicos sem alt: {len(imagens)}  usos por idioma: {dict(langs)}")
