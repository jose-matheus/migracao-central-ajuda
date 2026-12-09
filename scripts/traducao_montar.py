"""
Tradução da central, passo 4: confere as traduções e remonta os artigos em inglês e espanhol.

Entrada: saida/traducao/segmentos.json, estrutura.json e traduzido/lote_NN.json ({id: [inglês, espanhol]}).
Uso:
  python scripts/traducao_montar.py lote_07   -> só confere esse lote (marcadores e trechos faltando)
  python scripts/traducao_montar.py           -> confere tudo e gera saida/traducao/en.json, es.json e revisao.html
"""
import html
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "saida", "traducao")
TRAD = os.path.join(PASTA, "traduzido")
os.makedirs(TRAD, exist_ok=True)
seg = json.load(open(os.path.join(PASTA, "segmentos.json"), encoding="utf-8"))
MARC = re.compile(r"</?x\d+/?>")


def conferir(origem, trad, nome):
    erros = []
    for i, o in origem.items():
        if i not in trad:
            erros.append((i, "faltando"))
            continue
        par = trad[i]
        if not (isinstance(par, list) and len(par) == 2):
            erros.append((i, "formato"))
            continue
        for lg, t in zip(("en", "es"), par):
            if Counter(MARC.findall(t)) != Counter(MARC.findall(o)):
                erros.append((i, lg, "marcadores", MARC.findall(o), MARC.findall(t)))
            if not t.strip():
                erros.append((i, lg, "vazio"))
    extras = [i for i in trad if i not in origem]
    print(nome, ":", len(origem), "trechos;", "erros:", erros or "nenhum", "| extras:", extras or "nenhum")
    return not erros


if len(sys.argv) > 1:
    nome = sys.argv[1]
    origem = json.load(open(os.path.join(PASTA, "lotes", nome + ".json"), encoding="utf-8"))
    trad = json.load(open(os.path.join(TRAD, nome + ".json"), encoding="utf-8"))
    sys.exit(0 if conferir(origem, trad, nome) else 1)

# ---- montagem completa ----
from traducao_segmentar_lib import aplicar_tags  # noqa: E402

trad = {}
for f in sorted(os.listdir(TRAD)):
    if f.endswith(".json"):
        trad.update(json.load(open(os.path.join(TRAD, f), encoding="utf-8")))
faltam = [i for i in seg if i not in trad]
print("trechos traduzidos:", len(seg) - len(faltam), "de", len(seg))
if faltam:
    sys.exit("faltam trechos: " + ", ".join(faltam[:20]))
ok = conferir(seg, trad, "tudo")

estrut = json.load(open(os.path.join(PASTA, "estrutura.json"), encoding="utf-8"))
origem = {a["slug"]: a for a in json.load(open(os.path.join(PASTA, "origem.json"), encoding="utf-8"))}


def montar(e, k):
    out = []
    for p in e:
        if isinstance(p, str):
            out.append(p)
        else:
            out.append(p["a"] + aplicar_tags(trad[p["s"]][k], p["tags"]) + p["d"])
    h = "".join(out)
    return re.sub("⟦ALT:(s\\d+)⟧", lambda m: html.escape(trad[m.group(1)][k], quote=True), h)


def estrutura_html(h):
    return {"img": re.findall(r'<img[^>]*src="([^"]+)"', h), "iframe": re.findall(r'<iframe[^>]*src="([^"]+)"', h),
            "href": re.findall(r'href="([^"]+)"', h), "id": re.findall(r'\sid="([^"]+)"', h),
            "pre": re.findall(r"<pre\b.*?</pre>", h, re.S),
            "tags": Counter(re.findall(r"<([a-zA-Z0-9]+)\b", h))}


_c = os.path.join(PASTA, "metas_curtas.json")
curtas = json.load(open(_c, encoding="utf-8")) if os.path.exists(_c) else {}
resultado = {"en": [], "es": []}
problemas = []
for e in estrut:
    o = origem[e["slug"]]
    for k, lg in enumerate(("en", "es")):
        corpo = montar(e["corpo"], k)
        a, b = estrutura_html(o["corpo"]), estrutura_html(corpo)
        dif = [c for c in a if a[c] != b[c]]
        if dif:
            problemas.append((e["slug"], lg, dif))
        meta = trad[e["meta"]][k] if e["meta"] else ""
        if e["meta"] and (curtas.get(e["meta"]) or [None, None])[k]:
            meta = curtas[e["meta"]][k]
        if len(meta) > 155:
            problemas.append((e["slug"], lg, "meta com %d caracteres" % len(meta)))
        resultado[lg].append({"url_pt": e["url"], "slug_pt": e["slug"], "titulo": trad[e["titulo"]][k],
                              "meta": meta, "corpo": corpo})
print("artigos com diferença de estrutura ou meta longa:", problemas or "nenhum")
for lg in resultado:
    json.dump(resultado[lg], open(os.path.join(PASTA, lg + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- página de revisão: português, inglês e espanhol lado a lado, com índice ----
CSS = """body{font-family:system-ui,sans-serif;margin:0;background:#FCFCFC;color:#090806}
header{padding:16px 24px;border-bottom:1px solid #E5E5E5;position:sticky;top:0;background:#FCFCFC;z-index:2}
h1{font-size:20px;margin:0 0 8px}select{max-width:100%;font-size:14px;padding:6px}
.art{padding:16px 24px;border-bottom:1px solid #E5E5E5}.grade{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.col{background:#fff;border:1px solid #E5E5E5;border-radius:12px;padding:16px;min-width:0;font-size:14px;line-height:1.5}
.col h2{font-size:18px}.lg{font-size:12px;font-weight:700;color:#367BF7;text-transform:uppercase}
.meta{font-size:12px;color:#76797E;border-left:3px solid #E5E5E5;padding-left:8px}img,iframe{max-width:100%!important;height:auto}
table{display:block;overflow:auto}pre{white-space:pre-wrap;font-size:11px;max-height:200px;overflow:auto;background:#f4f4f4}
@media(max-width:900px){.grade{grid-template-columns:1fr}}"""
opcoes = "".join(f"<option value='a{n}'>{html.escape(o['titulo'])}</option>" for n, o in enumerate(origem.values()))
partes = [f"<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
          f"<title>Revisão da tradução</title><style>{CSS}</style><header><h1>Tradução da central: {len(estrut)} artigos "
          f"(português, inglês, espanhol)</h1><select onchange=\"location.hash=this.value\">{opcoes}</select></header>"]
for n, e in enumerate(estrut):
    o = origem[e["slug"]]
    cols = [("Português (no ar)", o["titulo"], o["meta"], o["corpo"])]
    cols += [(nm, resultado[lg][n]["titulo"], resultado[lg][n]["meta"], resultado[lg][n]["corpo"])
             for lg, nm in (("en", "Inglês (EUA)"), ("es", "Espanhol (América Latina)"))]
    partes.append(f"<div class='art' id='a{n}'><div class='grade'>" + "".join(
        f"<div class='col'><div class='lg'>{nm}</div><h2>{html.escape(ti)}</h2><p class='meta'>Meta: {html.escape(me)}</p>{co}</div>"
        for nm, ti, me, co in cols) + "</div></div>")
open(os.path.join(PASTA, "revisao.html"), "w", encoding="utf-8").write("".join(partes))
print("ok:", "gerados en.json, es.json e revisao.html" if ok else "gerados, mas com erros acima")
