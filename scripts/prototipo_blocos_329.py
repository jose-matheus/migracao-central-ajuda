"""
Protótipo dos "blocos visuais" nos tutoriais (ideia do time, 17/11/2026), usando o artigo 329
(modelos de mensagem de utilidade). Lê o HTML atual do artigo (saida/topicos/artigos.json), reconhece cada modelo
(nome, título, mensagem, botões) e mostra como cartão com prévia em balão de WhatsApp.

Saída: saida/tema/prototipo_blocos/index.html (arquivo único). Não altera nada no HubSpot.
"""
import html as H
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "saida", "tema", "prototipo_blocos")
os.makedirs(OUT, exist_ok=True)

artigos = json.load(open(os.path.join(RAIZ, "saida", "topicos", "artigos.json"), encoding="utf-8"))
art = next(a for a in artigos if str(a["numero"]) == "329")
corpo = art["html"]

# {% raw %}{{x}}{% endraw %} (proteção contra o HubL) volta a ser {{x}} na prévia
corpo = re.sub(r"\{% raw %\}(\{\{.*?\}\})\{% endraw %\}", r"\1", corpo)


def variaveis(t):
    return re.sub(r"\{\{(.*?)\}\}", r'<span class="var">{{\1}}</span>', t)


def texto(p):
    return re.sub(r"<[^>]+>", "", p).strip()


def modelo(trecho):
    """Lê um bloco '🟩 N. nome / Título / Mensagem / Botões'. Devolve None se não for um modelo."""
    m = re.search(r"<strong>(\d+)\.\s*([\w_]+)</strong>", trecho)
    if not m:
        return None
    num, nome = m.groups()
    paras = re.findall(r"<p>(.*?)</p>", trecho, flags=re.S)
    titulo, botoes, linhas = "", [], []
    for p in paras:
        t = texto(p)
        if nome in t:
            continue
        if t.startswith("Título:"):
            titulo = t[len("Título:"):].strip()
        elif re.match(r"Bot(ões|ão):", t):
            botoes = [b.strip() for b in t.split(":", 1)[1].split("|") if b.strip()]
        elif t == "Mensagem:":
            continue
        elif t:
            linhas.append(p)  # mantém <em> etc.
    return dict(num=num, nome=nome, titulo=titulo, botoes=botoes, linhas=linhas)


COPIAR = ('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/>'
          '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>')


def cartao(md):
    msg = "".join(f"<p>{variaveis(l)}</p>" for l in md["linhas"])
    botoes = "".join(f'<span class="wa-botao">{H.escape(b)}</span>' for b in md["botoes"])
    titulo = (f'<p class="campo"><span>Título do modelo</span>{H.escape(md["titulo"])}</p>' if md["titulo"] else "")
    return f"""
    <article class="modelo">
      <header>
        <span class="num">{md["num"]}</span>
        <code class="nome" title="Nome do modelo">{md["nome"].replace("_", "_<wbr>")}</code>
        <button class="copiar" type="button" data-nome="{md["nome"]}" title="Copiar nome" aria-label="Copiar nome do modelo">{COPIAR}</button>
      </header>
      {titulo}
      <div class="wa">
        <div class="wa-balao">{msg}<span class="wa-hora">10:24</span></div>
        {f'<div class="wa-botoes">{botoes}</div>' if botoes else ''}
      </div>
    </article>"""


# Monta o artigo novo: intro, depois cada H2 com uma grade de cartões
secoes = re.split(r'(<h2 id="[^"]+">.*?</h2>)', corpo)
intro_html = re.sub(r'<div class="neste-artigo">.*?</div>', "", secoes[0])
novo = []
indice = []
total = 0
for i in range(1, len(secoes), 2):
    h2 = secoes[i]
    conteudo = secoes[i + 1]
    hid, htxt = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', h2).groups()
    trechos = re.split(r'<hr role="separator">', conteudo)
    cartoes, resto = [], []
    for t in trechos:
        md = modelo(t)
        if md:
            cartoes.append(cartao(md))
            total += 1
            # texto depois do último modelo (ex.: "Ficou com alguma dúvida?") continua como texto
            sobra = re.split(r"<strong>Bot(?:ões|ão):</strong>[^<]*</p>", t)
            if len(sobra) > 1 and texto(sobra[-1]):
                resto.append(sobra[-1])
        elif texto(t):
            resto.append(t)
    indice.append((hid, htxt, len(cartoes)))
    if hid == "visao-geral":
        novo.append(f'{h2}{conteudo.replace("<br>", "")}')
        novo.append("""
      <div class="aviso">
        <span class="aviso-icone" aria-hidden="true">i</span>
        <div><strong>Como usar estes exemplos</strong>
        <p>Copie o nome do modelo e use o texto como base ao criar o seu template. Os trechos entre chaves, como
        <span class="var">{{nome}}</span>, são variáveis: a plataforma troca pelo dado de cada contato.</p></div>
      </div>""")
        continue
    contagem = f'<span class="contagem">{len(cartoes)} modelo{"s" if len(cartoes) != 1 else ""}</span>' if cartoes else ""
    novo.append(f'<div class="secao-titulo">{h2}{contagem}</div>')
    if cartoes:
        novo.append(f'<div class="grade">{"".join(cartoes)}</div>')
    novo.extend(r.replace("<br>", "") for r in resto)

lista_indice = "".join(f'<li><a href="#{h}">{H.escape(t)}</a>{f"<small>{n}</small>" if n else ""}</li>' for h, t, n in indice)

# Versão de hoje (para comparar), com o mesmo CSS base do artigo
hoje = re.sub(r"\{\{(.*?)\}\}", r"{{\1}}", corpo)

pagina = open(os.path.join(RAIZ, "scripts", "prototipo_blocos_modelo.html"), encoding="utf-8").read()
pagina = (pagina.replace("__TITULO__", H.escape(art["titulo"]))
          .replace("__NOVO__", "".join(novo))
          .replace("__HOJE__", hoje)
          .replace("__INDICE__", lista_indice)
          .replace("__TOTAL__", str(total)))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(pagina)
print(f"ok: {total} modelos em {len(indice)} seções -> saida/tema/prototipo_blocos/index.html")
