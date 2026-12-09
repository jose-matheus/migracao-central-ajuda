"""Gera texto alternativo (alt) para as imagens sem alt, a partir do texto do artigo.

Uso: python scripts/alt_gerar.py saida/alt/corpos.json [id1 id2 ...]
Regra: o alt é a última frase (ou item de lista) antes da imagem, no idioma do artigo.
Se essa frase for curta demais, junta o subtítulo da seção. Se não houver texto antes,
usa o título do artigo. Imagens seguidas com o mesmo texto ganham "imagem 2", "imagem 3".
Só acrescenta o atributo alt; o resto do HTML fica igual.
Gera saida/alt/novos.json (artigos alterados) e saida/alt/amostra.json (ids pedidos).
"""
import html
import json
import re
import sys
from pathlib import Path

corpos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
amostra_ids = {int(x) for x in sys.argv[2:]}

IMG = re.compile(r"<img\b[^>]*>", re.I)
ALT = re.compile(r'\balt="([^"]*)"', re.I)
HEAD = re.compile(r"<h[1-4][^>]*>(.*?)</h[1-4]>", re.I | re.S)
PALAVRA_IMG = {"pt-br": "imagem", "en-us": "image", "es": "imagen"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]")


def texto(s):
    s = re.sub(r"<(br|/p|/li|/h\d|/div|/td|/tr)\b[^>]*>", " ¶ ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = EMOJI.sub("", html.unescape(s))
    return re.sub(r"\s+", " ", s).strip()


def corta(s, n=125):
    s = s.strip(" ¶-–—•·")
    if len(s) <= n:
        return s
    return s[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def ultima_frase(antes):
    blocos = [b.strip() for b in texto(antes).split("¶") if b.strip()]
    if not blocos:
        return ""
    ult = blocos[-1]
    partes = [p.strip() for p in re.split(r"(?<=[.!?])\s+", ult) if p.strip()]
    return partes[-1] if partes else ult


def gerar_alt(corpo_antes, titulo, lang):
    frase = ultima_frase(corpo_antes)
    heads = HEAD.findall(corpo_antes)
    sub = texto(heads[-1]).replace("¶", "").strip() if heads else ""
    if re.match(r"^(Etapa|Step|Paso) \d+ (de|of) \d+", frase):
        base = titulo + " – " + frase
    elif len(frase.split()) < 4:
        base = " – ".join(x for x in (sub, frase) if x) or titulo
    else:
        base = frase
    base = base.strip().lstrip("*").strip().rstrip(":.").strip()
    return corta(base or titulo)


novos, amostra = [], []
total = 0
for a in corpos:
    corpo = a["corpo"] or ""
    usados = {}
    pedacos, pos, mudou, lista = [], 0, False, []
    for m in IMG.finditer(corpo):
        tag = m.group(0)
        alt = ALT.search(tag)
        if alt and alt.group(1).strip():
            continue
        novo_alt = gerar_alt(corpo[: m.start()], a["nome"], a["lang"])
        n = usados.get(novo_alt, 0) + 1
        usados[novo_alt] = n
        if n > 1:
            novo_alt = corta(novo_alt, 110) + f" ({PALAVRA_IMG[a['lang']]} {n})"
        esc = html.escape(novo_alt, quote=True)
        if alt:
            nova_tag = tag[: alt.start()] + f'alt="{esc}"' + tag[alt.end():]
        else:
            nova_tag = re.sub(r"^<img\b", f'<img alt="{esc}"', tag, flags=re.I)
        pedacos.append(corpo[pos:m.start()])
        pedacos.append(nova_tag)
        pos = m.end()
        mudou = True
        lista.append(novo_alt)
        total += 1
    if not mudou:
        continue
    pedacos.append(corpo[pos:])
    novo = "".join(pedacos)
    assert IMG.sub("", re.sub(r'\salt="[^"]*"', "", novo)) == IMG.sub("", re.sub(r'\salt="[^"]*"', "", corpo))
    item = {"id": a["id"], "lang": a["lang"], "nome": a["nome"], "path": a["path"],
            "tam_antigo": len(corpo), "novo": novo, "alts": lista}
    novos.append(item)
    if a["id"] in amostra_ids or a.get("pt") in amostra_ids:
        amostra.append(item)

saida = Path("saida/alt")
(saida / "novos.json").write_text(json.dumps(novos, ensure_ascii=False), encoding="utf-8")
(saida / "amostra.json").write_text(json.dumps(amostra, ensure_ascii=False, indent=1), encoding="utf-8")
import csv
with open(saida / "alts_revisao.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["idioma", "artigo", "endereco", "ordem", "alt"])
    for item in novos:
        for k, alt in enumerate(item["alts"], 1):
            w.writerow([item["lang"], item["nome"], item["path"], k, alt])
print(f"artigos alterados: {len(novos)}  alts gerados: {total}")
