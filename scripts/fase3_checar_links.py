"""
Fase 3: confere os links e imagens externos dos artigos (status HTTP e redirecionamento).
Saída: saida/fase3/links.csv (url, tipo, status, url_final, artigos)
Uso: python scripts/fase3_checar_links.py
"""
import csv
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import requests

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arts = json.load(open(os.path.join(RAIZ, "saida", "fase2", "artigos.json"), encoding="utf-8"))["artigos"]

urls = {}
for a in arts:
    for u in re.findall(r'<a[^>]+href="([^"]+)"', a["html"], re.I):
        if u.startswith(("http://", "https://")):
            urls.setdefault((u.replace("&amp;", "&"), "link"), set()).add(a["numero"])
    for u in re.findall(r'<img[^>]+src="([^"]+)"', a["html"], re.I):
        if "s3.amazonaws.com/helpscout.net" in u:
            continue  # 483 imagens do próprio Help Scout: conferidas por amostragem abaixo
        urls.setdefault((u.replace("&amp;", "&"), "imagem"), set()).add(a["numero"])

# Amostra das imagens hospedadas no Help Scout (S3)
amostra = [u for a in arts for u in re.findall(r'<img[^>]+src="([^"]+)"', a["html"]) if "s3.amazonaws.com/helpscout.net" in u][:15]
for u in amostra:
    urls.setdefault((u, "imagem-helpscout-amostra"), set())

S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (verificador de links da central de ajuda)"


def checar(item):
    (u, tipo), nums = item
    if "localhost" in u:
        return u, tipo, "inválido (localhost)", "", nums
    try:
        r = S.head(u, allow_redirects=True, timeout=15)
        if r.status_code in (403, 405, 400) or r.status_code >= 500:
            r = S.get(u, allow_redirects=True, timeout=20, stream=True)
        return u, tipo, str(r.status_code), r.url if r.url != u else "", nums
    except requests.RequestException as e:
        return u, tipo, f"erro: {type(e).__name__}", "", nums


with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(checar, urls.items()))

os.makedirs(os.path.join(RAIZ, "saida", "fase3"), exist_ok=True)
with open(os.path.join(RAIZ, "saida", "fase3", "links.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["url", "tipo", "status", "url_final", "artigos"])
    for u, tipo, st, fin, nums in sorted(res, key=lambda x: x[2]):
        w.writerow([u, tipo, st, fin, " ".join(map(str, sorted(nums)))])

ok = sum(1 for r in res if r[2].startswith("2"))
print(f"{len(res)} URLs conferidas, {ok} com status 2xx.")
for u, tipo, st, fin, nums in res:
    if not st.startswith("2") or ("marcaantiga" in u):
        print(f"  [{st}] {tipo} {u[:90]} -> {fin[:70]}  (artigos {sorted(nums)})")
