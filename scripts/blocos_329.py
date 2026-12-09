"""
Aplica os blocos visuais (protótipo saida/tema/prototipo_blocos) no artigo 329.

Lê o corpo atual do artigo no CSV de tópicos (saida/final/hubspot_import_topicos.csv), troca cada modelo
("🟩 N. nome / Título / Mensagem / Botões") por um cartão com prévia de WhatsApp e grava:
  - saida/blocos/artigo_329.html (corpo novo, para conferência)
  - saida/final/hubspot_import_blocos_329.csv (1 artigo, para importar com "Publicado" + "Substituir")

O visual vem do CSS do cabeçalho da central (classes lds-*, em scripts/tema_gerar_css.py); o botão de copiar
o nome é criado pelo script do cabeçalho, porque o editor do HubSpot pode descartar <button> e <svg> no corpo.
As variáveis {{x}} continuam protegidas com {% raw %} (senão o HubSpot as apaga).
"""
import csv
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRADA = os.path.join(RAIZ, "saida", "final", "hubspot_import_topicos.csv")
SAIDA_DIR = os.path.join(RAIZ, "saida", "blocos")
os.makedirs(SAIDA_DIR, exist_ok=True)

linha = next(x for x in csv.DictReader(open(ENTRADA, encoding="utf-8")) if "/329-" in x["URL"])
corpo = linha["ARTICLE_BODY"]
RAW = re.compile(r"\{% raw %\}\{\{(.*?)\}\}\{% endraw %\}")


def texto(p):
    return re.sub(r"<[^>]+>", "", RAW.sub(r"{{\1}}", p)).strip()


def variaveis(p):
    return RAW.sub(r'<span class="lds-var">{% raw %}{{\1}}{% endraw %}</span>', p)


def modelo(trecho):
    m = re.search(r"<strong>(\d+)\.\s*([\w_]+)</strong>", trecho)
    if not m:
        return None
    num, nome = m.groups()
    titulo, botoes, linhas, depois = "", [], [], []
    passou_botao = False
    for p in re.findall(r"<p>(.*?)</p>", trecho, flags=re.S):
        t = texto(p)
        if passou_botao:          # texto depois dos botões (ex.: "Ficou com alguma dúvida?") sai do cartão
            depois.append(f"<p>{p}</p>")
        elif nome in t:
            continue
        elif t.startswith("Título:"):
            titulo = t[len("Título:"):].strip()
        elif re.match(r"Bot(ões|ão):", t):
            botoes = [b.strip() for b in t.split(":", 1)[1].split("|") if b.strip()]
            passou_botao = True
        elif t == "Mensagem:" or not t:
            continue
        else:
            linhas.append(p)
    return dict(num=num, nome=nome, titulo=titulo, botoes=botoes, linhas=linhas, depois=depois)


def cartao(md):
    msg = "".join(f"<p>{variaveis(l)}</p>" for l in md["linhas"])
    bts = "".join(f'<span class="lds-wa-botao">{b}</span>' for b in md["botoes"])
    tit = (f'<p class="lds-campo"><span>Título do modelo</span>{md["titulo"]}</p>' if md["titulo"] else "")
    bts = f'<div class="lds-wa-botoes">{bts}</div>' if bts else ""
    return (f'<div class="lds-modelo"><div class="lds-modelo-topo"><span class="lds-num">{md["num"]}</span>'
            f'<code class="lds-nome">{md["nome"].replace("_", "_<wbr>")}</code></div>{tit}'
            f'<div class="lds-wa"><div class="lds-wa-balao">{msg}</div>'
            f'{bts}</div></div>')


partes = re.split(r'(<h2 id="[^"]+">.*?</h2>)', corpo)
novo = [partes[0]]  # bloco "Neste artigo" fica como está (o índice lateral depende dele)
total = 0
for i in range(1, len(partes), 2):
    h2, conteudo = partes[i], partes[i + 1]
    hid = re.match(r'<h2 id="([^"]+)">', h2).group(1)
    if hid == "visao-geral":
        novo.append(h2 + conteudo.replace("<br>", ""))
        novo.append('<div class="lds-aviso"><p><strong>Como usar estes exemplos</strong></p>'
                    '<p>Use o texto como base ao criar o seu template. Os trechos entre chaves, como '
                    '<span class="lds-var">{% raw %}{{nome}}{% endraw %}</span>, são variáveis: a plataforma troca '
                    'pelo dado de cada contato.</p></div>')
        continue
    cartoes, resto = [], []
    for t in re.split(r'<hr role="separator">', conteudo):
        md = modelo(t)
        if md:
            cartoes.append(cartao(md))
            resto.extend(md["depois"])
        elif texto(t):
            resto.append(t.replace("<br>", ""))
    total += len(cartoes)
    novo.append(h2)
    novo.append(f'<p class="lds-contagem">{len(cartoes)} modelo{"s" if len(cartoes) != 1 else ""}</p>')
    novo.append(f'<div class="lds-grade">{"".join(cartoes)}</div>')
    novo.extend(r.replace("<br>", "") for r in resto)

html = "".join(novo)
# Conferências: os 28 modelos, nenhuma variável sem proteção, nenhum texto perdido
assert total == 28, total
assert "{{" not in RAW.sub("", html), "variável sem {% raw %}"
for palavra in ("appointment_scheduling", "shipping_update", "Status da linha", "Abraços", "Ficou com alguma dúvida"):
    assert palavra in html.replace("<wbr>", ""), palavra
assert html.count("{% raw %}") == corpo.count("{% raw %}") + 1  # +1: o {{nome}} do aviso

open(os.path.join(SAIDA_DIR, "artigo_329.html"), "w", encoding="utf-8").write(html)
linha["ARTICLE_BODY"] = html
destino = os.path.join(RAIZ, "saida", "final", "hubspot_import_blocos_329.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linha.keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerow(linha)
print(f"ok: {total} modelos; corpo {len(corpo)} -> {len(html)} caracteres; {destino}")
