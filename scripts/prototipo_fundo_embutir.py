"""Gera saida/tema/prototipo_fundo/index.html a partir de modelo.html, com fundos e logos embutidos (arquivo único)."""
import base64
import os
import re

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "saida", "tema", "prototipo_fundo")
h = open(os.path.join(D, "modelo.html"), encoding="utf-8").read()
for nome in ("fundo-website-azul.jpg", "fundo-whatsapp-lp-a.jpg", "acme-logo-colorida.svg",
             "whatsapp-simbolo.svg", "acme-simbolo.svg", "shopbot-simbolo.svg"):
    mime = "image/jpeg" if nome.endswith(".jpg") else "image/svg+xml"
    dado = base64.b64encode(open(os.path.join(D, nome), "rb").read()).decode()
    h = h.replace(f'"{nome}"', f'"data:{mime};base64,{dado}"')
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(h)
print(len(h), "caracteres; sem embutir:", re.findall(r'"[\w-]+\.(?:jpg|svg)"', h))
