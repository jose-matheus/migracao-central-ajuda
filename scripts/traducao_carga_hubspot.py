"""Monta o arquivo de carga das variantes EN/ES para o HubSpot.

Saída: saida/traducao/carga_hubspot.json
  [{"slug_pt", "path_pt", "en": {"nome", "meta", "corpo", "path"}, "es": {...}}, ...]

- Corpo: {{ }} vira {% raw %}{{ }}{% endraw %} (o HubSpot interpreta HubL no corpo e apaga).
- Meta: tira {% raw %} / {% endraw %} (no campo de meta o HubSpot não interpreta HubL; a tag aparece como texto).
- Path: "article/<número>-<título traduzido em slug>".
Uso: python scripts/traducao_carga_hubspot.py [slug1 slug2 ...]   (sem argumentos = todos)
"""
import json, os, re, sys, unicodedata

PASTA = os.path.join(os.path.dirname(__file__), "..", "saida", "traducao")


def escapar_hubl(h):
    h = re.sub(r"\{% raw %\}(.*?)\{% endraw %\}", r"\1", h, flags=re.S)
    return re.sub(r"(\{\{.*?\}\})", r"{% raw %}\1{% endraw %}", h, flags=re.S)


def meta_limpa(m):
    return re.sub(r"\{% (end)?raw %\}", "", m)


def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    t = re.sub(r"-{2,}", "-", t)
    if len(t) > 80:
        t = t[:81].rsplit("-", 1)[0]
    return t.strip("-")


def main(filtro):
    en = {a["slug_pt"]: a for a in json.load(open(os.path.join(PASTA, "en.json"), encoding="utf-8"))}
    es = {a["slug_pt"]: a for a in json.load(open(os.path.join(PASTA, "es.json"), encoding="utf-8"))}
    saida, vistos = [], {"en": set(), "es": set()}
    for slug, a in en.items():
        if filtro and not any(slug.startswith(f) for f in filtro):
            continue
        num = re.match(r"^(\d+)-", slug)
        item = {"slug_pt": slug, "path_pt": "article/" + slug}
        for lg, fonte in (("en", a), ("es", es[slug])):
            path = "article/" + ((num.group(1) + "-") if num else "") + slugify(fonte["titulo"])
            while path in vistos[lg]:
                path += "-2"
            vistos[lg].add(path)
            item[lg] = {"nome": fonte["titulo"], "meta": meta_limpa(fonte["meta"]),
                        "corpo": escapar_hubl(fonte["corpo"]), "path": path}
        saida.append(item)
    nome = "carga_hubspot_teste.json" if filtro else "carga_hubspot.json"
    json.dump(saida, open(os.path.join(PASTA, nome), "w", encoding="utf-8"), ensure_ascii=False)
    print(nome, len(saida), "artigos")
    for i in saida[:5]:
        print(" ", i["slug_pt"], "->", i["en"]["path"], "|", i["es"]["path"])


if __name__ == "__main__":
    main(sys.argv[1:])
