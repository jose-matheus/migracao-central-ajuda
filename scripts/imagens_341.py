"""
Recupera as 10 imagens do artigo 341 que o importador do HubSpot não conseguiu copiar.

O artigo antigo puxava as imagens direto da central do RD Station (ajuda.rdstation.com/servlet/rtaImage?...),
um endereço sem extensão de arquivo. Na importação o HubSpot trocou cada uma pelo ícone de "imagem faltando".

Passo 1 (este script, sem argumento): baixa as imagens para saida/imagens_341/rd-341-NN.png.
Passo 2 (manual, pelo navegador): enviar os arquivos aos Arquivos do HubSpot e anotar as URLs em
         saida/imagens_341/urls_hubspot.json  ({"rd-341-01.png": "https://...hubfs/...", ...}).
Passo 3 (este script com --csv): troca os src no corpo do 341 (saida/final/hubspot_import.csv) e grava
         saida/final/hubspot_import_imagens_341.csv para importar com "Publicado" + "Substituir".
"""
import csv
import json
import os
import re
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "saida", "imagens_341")
os.makedirs(PASTA, exist_ok=True)
FONTE = re.compile(r'src="(https://ajuda\.rdstation\.com/servlet/rtaImage\?[^"]+)"')

linha = next(x for x in csv.DictReader(open(os.path.join(RAIZ, "saida", "final", "hubspot_import.csv"), encoding="utf-8"))
             if "/341-" in x["URL"])
corpo = linha["ARTICLE_BODY"]
originais = list(dict.fromkeys(FONTE.findall(corpo)))  # na ordem em que aparecem
assert len(originais) == 10, len(originais)
nomes = {u: f"rd-341-{i:02d}.png" for i, u in enumerate(originais, 1)}

if "--csv" not in sys.argv:
    for u, nome in nomes.items():
        req = urllib.request.Request(u.replace("&amp;", "&"), headers={"User-Agent": "Mozilla/5.0"})
        dados = urllib.request.urlopen(req, timeout=30).read()
        assert dados[:8] == b"\x89PNG\r\n\x1a\n", nome  # confere que é PNG de verdade
        open(os.path.join(PASTA, nome), "wb").write(dados)
        print(nome, len(dados))
    sys.exit()

urls = json.load(open(os.path.join(PASTA, "urls_hubspot.json"), encoding="utf-8"))
novo = corpo
for u, nome in nomes.items():
    assert urls[nome].startswith("https://"), nome
    novo = novo.replace(f'src="{u}"', f'src="{urls[nome]}"')
assert not FONTE.search(novo)
assert re.sub(r'src="[^"]+"', "", novo) == re.sub(r'src="[^"]+"', "", corpo)  # só os src mudaram
linha["ARTICLE_BODY"] = novo
destino = os.path.join(RAIZ, "saida", "final", "hubspot_import_imagens_341.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linha.keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerow(linha)
print("ok:", destino)
