"""
Dá estrutura de tópicos (títulos H2 com id) aos artigos que não têm, para que todos mostrem o índice lateral
"Neste artigo" (o índice aparece com 2 ou mais H2; ver saida/tema/indice_lateral_snippet.html).

Como funciona: cada artigo tem, em TOPICOS, a lista de títulos a inserir e o trecho do HTML antes do qual cada um
entra ("^" = início do artigo). O texto do artigo não é reescrito: só ganha os títulos e o bloco "Neste artigo".
Os títulos foram escritos lendo cada artigo, sem acrescentar fato novo de produto.

Entrada: saida/final/hubspot_import.csv. Saída: saida/topicos/artigos.json e saida/topicos/previa.html (antes e depois).
Uso: python scripts/topicos_todos.py [números dos artigos]   (sem números: todos os que estão em TOPICOS)
"""
import csv
import html as H
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fase2_titulos_indice import slug, texto  # mesmas regras de id da Fase 2

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRADA = os.path.join(RAIZ, "saida", "final", "hubspot_import.csv")
SAIDA = os.path.join(RAIZ, "saida", "topicos")

# número do artigo -> [(trecho do HTML antes do qual o título entra, título)]
TOPICOS = {
    "33": [
        ("^", "Para que serve"),
        ("<p>Para realizar essa configuração", "Como configurar"),
        ("<p>Existem <b>8 tipos de regras", "Os 8 tipos de regra"),
        ('<ol start="3"', "Salvar o fluxo"),
        ("<p>Para complementar este passo", "Assista ao vídeo"),
    ],
    "320": [
        ("^", "O que são times"),
        ("<p>💡Na tela de", "Como editar ou excluir um time"),
    ],
    "355": [
        ("<ol>", "Como adicionar uma etiqueta na conversa"),
        ("<p>Além das conversas", "Como adicionar uma etiqueta ao contato"),
    ],
    # Trecho sem "<" no começo: o título entra antes do parágrafo que contém o trecho.
    "350": [("^", "Visão geral"), ("<p>Veja como fazer:", "Passo a passo"), ("<p>Pronto! ✅", "Depois de ativar")],
    "410": [("^", "Visão geral"), ("<p><b>No APP do WhatsApp:", "No app do WhatsApp"),
            ("<p><b>No WhatsApp Manager:", "No WhatsApp Manager")],
    "329": [("^", "Visão geral"), ("1. appointment_scheduling</strong>", "Agendamentos e contato"),
            ("4. delivery_confirmation_1", "Entregas e encomendas"), ("9. event_resv_confirmation_1", "Eventos"),
            ("11. feedback_collection", "Feedback e pesquisas"), ("13. followup_missed_calls", "Ligações e grupos"),
            ("16. installation_complete", "Instalação e visitas"), ("18. order_action_request_1", "Pedidos"),
            ("28. shipping_update", "Atualização de envio")],
    "92": [("^", "Visão geral"), ("Quer aprender como usar as chamadas de conversão", "Saiba mais")],
    "47": [("^", "Visão geral"), ("A configuração é bem simples", "Passo a passo"),
           ("tempo de variação</b>", "Variações da chamada")],
    "26": [("^", "Por que isso acontece"), ("Para todos os novos campos adicionados", "Como dar um nome ao campo"),
           ("Por último, como qualquer alteração", "Salve o fluxo")],
    "101": [("^", "Assista ao vídeo"), ("Novidade✨", "Dispositivo de conversão do lead")],
    "38": [("^", "Visão geral"), ("<p><strong>1 -</strong> Na plataforma", "Passo a passo"),
           ("É possível escolher designs diferentes", "Opções de aparência"),
           ("Você também pode fazer ajustes nas", "Configurações avançadas")],
    "64": [("^", "O problema"), ("Sempre pensando em proteger", "Como ajustar o espaçamento")],
    "60": [("^", "O que são parâmetros de URL"), ("O caminho para edição é em", "Como configurar no fluxo")],
    "118": [("^", "Visão geral"), ("Em 4 passos, veja abaixo", "Passo a passo")],
    "27": [("1. Acesse seu painel da Acme", "Na Acme: copie o código"),
           ("2. Agora vamos acessar seu painel do Wix", "No Wix: insira o código")],
    "25": [("^", "Visão geral"), ("Primeiro, acesse o painel do Google Tag Manager", "Crie a tag"),
           ("Desça na página e clique para escolher um acionador", "Escolha o acionador"),
           ("Verifique se a sua alteração foi gravada", "Publique as alterações")],
    "37": [("O código pode ser encontrado na seguinte", "Onde encontrar o código"),
           ("Caso você não saiba fazer isso", "Se você não souber instalar")],
    "41": [("^", "Visão geral"), ("<iframe", "Assista ao vídeo")],
    "17": [("^", "Onde encontrar o código"), ("Pronto! Caso tenha dúvidas quanto a instal", "Como instalar no site"),
           ("Já tem o código instalado em um site", "Instalar em outro site")],
    "117": [("^", "Visão geral"), ("Abaixo temos um exemplo de receber", "Exemplo: direcionar por cidade"),
            ("E por fim, um ponto muito importante", "Como descartar o lead")],
    "105": [("^", "Visão geral"), ("Gerenciar Fluxos&gt; Editar:", "Como configurar"),
            ("aplicar nosso filtro na a", "Filtro na aba de Leads")],
    "129": [("^", "Passo a passo"), ("<p>Obs.: Só é possível", "Pontos de atenção")],
    "62": [("^", "Para que serve"), ("<p>Para fazer isso basta inserir", "Como configurar")],
    "91": [("^", "Visão geral"), ("<iframe", "Assista ao vídeo")],
    "90": [("^", "Visão geral"), ("<iframe", "Assista ao vídeo")],
    "89": [("^", "Visão geral"), ("<iframe", "Assista ao vídeo")],
    "87": [("^", "Visão geral"), ("<iframe", "Assista ao vídeo")],
    "408": [("^", "Visão geral"), ("<p>Confira o <b>passo a passo", "Passo a passo")],
    "86": [("^", "Visão geral"), ("Logo abaixo temos o passo a passo criado", "Na Pluga: crie a automatização"),
           ("Agora você precisará configurar o envio de dados", "Na Acme: configure o webhook"),
           ("</strong> Agora pode voltar para a Pluga", "De volta à Pluga: finalize")],
    "30": [("^", "Visão geral"), ("<p>Primeiro acesse a página de integrações", "Passo a passo")],
    "18": [("^", "Visão geral"), ("<p>Vamos lá?", "Passo a passo")],
    "49": [("^", "Visão geral"), ("<p>Você pode desativar relatórios semanais", "Como desativar")],
    "74": [("^", "Antes de começar"), ("<p><strong>1</strong> - Acesse a Acme", "Passo a passo")],
    "73": [("^", "Visão geral"), ("<ol><li> Acesse a sua conta", "Faturas e boletos"),
           ('<ol start="4"', "Nota fiscal"), ('<ol start="5"', "Forma de pagamento")],
    "68": [("^", "Como alterar o plano"), ("<p>Caso queira cancelar", "Cancelamento")],
    "204": [("^", "Como solicitar o cancelamento"), ("<p>No módulo de pagamento", "Prazos por tipo de pagamento"),
            ("<p>Utiliza o nosso plano gratuito", "Plano gratuito"),
            ("<p>Tem um plano pago e deseja", "Como cancelar um plano pago")],
    "244": [("^", "Como funcionam os planos pagos"), ("<p>Neste plano, você tem acesso a:", "O que está incluído"),
            ("<p>A partir dessas funcionalidades", "Limites e pagamento")],
    "243": [("^", "Como funcionam os planos pagos"), ("<p>Neste plano, você tem acesso a:", "O que está incluído"),
            ("<p>A partir dessas funcionalidades", "Limites e pagamento")],
    "242": [("^", "Como funcionam os planos pagos"), ("<p>Neste plano, você tem acesso a:", "O que está incluído"),
            ("<p>A partir dessas funcionalidades", "Limites e pagamento")],
    "67": [("^", "Visão geral"), ("<p><strong>Starter</strong>", "Starter"), ("<p><strong>Pro</strong>", "Pro"),
           ("<p><strong>Full</strong>", "Full"), ("<p>A partir do plano, você escolhe", "Acessos, valores e pagamento"),
           ("Caso você gere <b>menos de 15", "Plano gratuito")],
}

# Sem texto suficiente para duas seções: ficam como estão (registrados no relatório).
SEM_ESTRUTURA = {
    "423": "só tem um vídeo, sem texto: precisa ganhar conteúdo escrito",
    "100": "um parágrafo só",
    "99": "um parágrafo só",
    "36": "uma lista só (as formas de instalação)",
    "56": "uma lista de passos só",
}


BLOCOS = ("p", "ol", "ul", "div", "h2", "h3", "h4", "blockquote", "table", "figure", "hr", "br", "iframe")
RE_FIM = re.compile(r"^(qualquer d[uú]vida|ficou com (alguma|qualquer) d|abra[cç]os|em caso de d[uú]vida|se (ainda )?(tiver|restar)|"
                    r"estamos (à|a) disposi|caso (tenha|ainda tenha|reste|fique)|d[uú]vidas\?|precisa de ajuda|conte com)", re.I)
RE_ATENCAO = re.compile(r"^(importante|aten[cç][aã]o|observa[cç][aã]o|obs\b|dica|lembre|lembrando|nota\b|aviso|cuidado)", re.I)
RE_LEAD = re.compile(r"(passo|siga|seguir|abaixo|como fazer|confira|veja como|para isso|basta)", re.I)


def blocos(h):
    """Divide o HTML em blocos de nível superior: [(início, fim, tipo, texto)]."""
    res, i, n = [], 0, len(h)
    abre = re.compile(r"<(/?)(\w+)[^>]*?(/?)>", re.S)
    while i < n:
        m = abre.search(h, i)
        if not m:
            break
        if m.group(1) or m.group(2).lower() not in BLOCOS:
            i = m.end()
            continue
        tag = m.group(2).lower()
        if tag in ("br", "hr") or m.group(3):
            res.append((m.start(), m.end(), tag, ""))
            i = m.end()
            continue
        prof, j = 0, m.start()
        for t in re.finditer(rf"<(/?){tag}\b[^>]*>", h[m.start():], re.I):
            prof += -1 if t.group(1) else 1
            if prof == 0:
                j = m.start() + t.end()
                break
        else:
            j = n
        res.append((m.start(), j, tag, texto(h[m.start():j])))
        i = j
    out = []
    for ini, fim, tag, t in res:
        frag = h[ini:fim]
        if tag in ("h2", "h3", "h4"):
            tipo = "titulo"
        elif "<iframe" in frag:
            tipo = "video"
        elif tag == "ol":
            tipo = "ol"
        elif tag in ("br", "hr") or (not t and "<img" not in frag):
            tipo = "vazio"
        elif not t:
            tipo = "img"
        elif RE_FIM.match(re.sub(r"^\W+", "", t)):
            tipo = "fim"
        elif RE_ATENCAO.match(re.sub(r"^\W+", "", t)):
            tipo = "atencao"
        else:
            tipo = "texto"
        out.append((ini, fim, tipo, t))
    return out


def auto_topicos(h):
    """Títulos por regra: visão geral, passo a passo, pontos de atenção e vídeo. Devolve [(posição, título)]."""
    bs = blocos(h)
    novos = []
    tem_titulo = any(b[2] == "titulo" for b in bs)
    ultimo = -99  # índice do último título (existente ou novo)
    passos = video = atencao = False

    def anterior_util(k):
        while k >= 0 and bs[k][2] in ("vazio", "img"):
            k -= 1
        return k

    for k, (ini, fim, tipo, t) in enumerate(bs):
        if tipo == "titulo":
            ultimo = k
            if re.search(r"passo|como (criar|configurar|fazer|ativar|integrar|instalar)", t, re.I):
                passos = True
            continue
        if tipo == "ol" and not passos:
            p = anterior_util(k - 1)
            alvo = k
            if p >= 0 and bs[p][2] == "texto" and (bs[p][3].endswith(":") or RE_LEAD.search(bs[p][3])) and len(bs[p][3]) < 220:
                alvo = p
            if alvo - ultimo > 1:
                novos.append((bs[alvo][0], "Passo a passo"))
                ultimo = alvo
            passos = True
        elif tipo == "video" and not video:
            p = anterior_util(k - 1)
            alvo = k
            if p >= 0 and bs[p][2] in ("texto", "atencao") and re.search(r"v[ií]deo|assista", bs[p][3], re.I) and len(bs[p][3]) < 260:
                alvo = p
            if alvo - ultimo > 1 or not novos and not tem_titulo:
                novos.append((bs[alvo][0], "Assista ao vídeo"))
                ultimo = alvo
            video = True
        elif tipo == "atencao" and passos and not atencao and k - ultimo > 1:
            novos.append((ini, "Pontos de atenção"))
            ultimo = k
            atencao = True
    # Visão geral: o texto que vem antes do primeiro título
    primeiro_titulo = min([p for p, _ in novos] + [b[0] for b in bs if b[2] == "titulo"] or [len(h)])
    intro = [b for b in bs if b[0] < primeiro_titulo and b[2] in ("texto", "atencao")]
    if intro and primeiro_titulo < len(h):
        inicio = next(b[0] for b in bs if b[2] != "vazio")
        novos.append((inicio, "Visão geral"))
    return sorted(novos)


def numero(url):
    return url.rsplit("/", 1)[-1].split("-", 1)[0]


def inserir_titulos(h, topicos):
    usados = set(re.findall(r'<h[23][^>]*\bid="([^"]+)"', h))
    for trecho, titulo in topicos:
        sid = slug(titulo)
        while sid in usados:
            sid += "-2"
        usados.add(sid)
        tag = f'<h2 id="{sid}">{H.escape(titulo)}</h2>'
        if trecho == "^":
            h = tag + h.lstrip()
            # um <br> solto logo depois do título vira espaço sobrando
            h = re.sub(r"^(<h2[^>]*>.*?</h2>)\s*<br\s*/?>", r"\1", h)
            continue
        pos = h.find(trecho)
        if pos < 0:
            raise ValueError(f"trecho não encontrado: {trecho!r}")
        if not trecho.startswith("<"):  # volta para o começo do bloco que contém o trecho
            pos = max(h.rfind(f"<{t}", 0, pos) for t in ("p>", "p ", "div", "ul", "ol", "blockquote"))
        h = h[:pos] + tag + h[pos:]
    return h


def arrumar(h):
    """Dá id aos H2 que não têm e tira o parágrafo que só repete o texto de um título (ex.: "Passo a passo" em negrito)."""
    usados = set(re.findall(r'<h[23][^>]*\bid="([^"]+)"', h))

    def com_id(m):
        sid = slug(texto(m.group(1)))
        while sid in usados:
            sid += "-2"
        usados.add(sid)
        return f'<h2 id="{sid}">{m.group(1)}</h2>'
    h = re.sub(r"<h2>(.*?)</h2>", com_id, h, flags=re.S)
    norm = lambda s: re.sub(r"[\W_]+", " ", s.lower()).strip()
    titulos = {norm(texto(t)) for t in re.findall(r"<h2[^>]*>(.*?)</h2>", h, re.S)}
    def tira(m):
        return "" if norm(texto(m.group(0))) in titulos else m.group(0)
    return re.sub(r"<p(\s[^>]*)?>(?:(?!</?p\b).)*?</p>", tira, h, flags=re.S | re.I)


def inserir_posicoes(h, novos):
    usados = set(re.findall(r'<h[23][^>]*\bid="([^"]+)"', h))
    ids = []
    for _, titulo in novos:
        sid = slug(titulo)
        while sid in usados:
            sid += "-2"
        usados.add(sid)
        ids.append(sid)
    for (pos, titulo), sid in sorted(zip(novos, ids), reverse=True):
        h = h[:pos] + f'<h2 id="{sid}">{H.escape(titulo)}</h2>' + h[pos:]
    return h


def bloco_neste_artigo(h):
    """Refaz o bloco "Neste artigo" com os H2 do artigo (2 ou mais)."""
    h = re.sub(r'<div class="neste-artigo">.*?</ul></div>', "", h, flags=re.S)
    h2 = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', h, re.S)
    if len(h2) < 2:
        return h
    itens = "".join(f'<li><a href="#{sid}">{H.escape(texto(t))}</a></li>' for sid, t in h2)
    bloco = f'<div class="neste-artigo"><p><strong>Neste artigo</strong></p><ul>{itens}</ul></div>'
    primeiro = re.search(r"<h2 id=", h)
    for mp in re.finditer(r"<p(\s[^>]*)?>.*?</p>", h, re.S | re.I):
        if mp.start() > primeiro.start():
            break
        if texto(mp.group(0)):
            return h[:mp.end()] + bloco + h[mp.end():]
    return bloco + h  # o artigo já começa com título


def main():
    csv.field_size_limit(10**9)
    linhas = list(csv.DictReader(open(ENTRADA, encoding="utf-8-sig")))
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    relatorio = "--relatorio" in sys.argv
    os.makedirs(SAIDA, exist_ok=True)
    saida, previa, poucos = [], [], []
    for r in linhas:
        n = numero(r["URL"])
        antes = r["ARTICLE_BODY"]
        if len(re.findall(r"<h2[^>]*\bid=", antes, re.I)) >= 2:
            continue  # já tem índice
        if args and n not in args:
            continue
        if n in SEM_ESTRUTURA:
            poucos.append(n)
            continue
        if n in TOPICOS:
            depois = inserir_titulos(antes, TOPICOS[n])
        else:
            depois = inserir_posicoes(antes, auto_topicos(antes))
        depois = bloco_neste_artigo(arrumar(depois))
        qtd = len(re.findall(r"<h2 id=", depois))
        if qtd < 2:
            poucos.append(n)
        saida.append({"numero": n, "url": r["URL"], "titulo": r["TITLE"], "html": depois})
        previa.append((r["TITLE"], antes, depois))
        if relatorio:
            partes = []
            for m in re.finditer(r'<h2 id="[^"]+">(.*?)</h2>', depois):
                seguinte = texto(depois[m.end():m.end() + 400])[:70]
                partes.append(f"  [{H.unescape(m.group(1))}] -> {seguinte}")
            print(f"## {n} {r['TITLE'][:70]} ({'manual' if n in TOPICOS else 'auto'}, {qtd} H2)")
            print("\n".join(partes))
    print(f"{len(saida)} artigos processados; com menos de 2 títulos: {len(poucos)} {poucos}")

    # CSV para importar no HubSpot: mesma linha do arquivo final, só com o corpo trocado.
    novos = {a["url"]: a["html"] for a in saida}
    assert not any("{{" in re.sub(r"\{% raw %\}.*?\{% endraw %\}", "", h, flags=re.S) for h in novos.values())
    final = os.path.join(RAIZ, "saida", "final")
    for nome, filtro in (("hubspot_import_topicos.csv", None), ("hubspot_import_topicos_teste_355.csv", "355")):
        with open(os.path.join(final, nome), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
            w.writeheader()
            for r in linhas:
                if r["URL"] in novos and (filtro is None or numero(r["URL"]) == filtro):
                    w.writerow({**r, "ARTICLE_BODY": novos[r["URL"]]})
    with open(os.path.join(SAIDA, "sem_estrutura.md"), "w", encoding="utf-8") as f:
        f.write("# Artigos que ficaram sem índice de tópicos\n\n")
        f.write("".join(f"- {n}: {motivo}\n" for n, motivo in SEM_ESTRUTURA.items()))
    json.dump(saida, open(os.path.join(SAIDA, "artigos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    css = ("body{font-family:'Plus Jakarta Sans',-apple-system,'Segoe UI',sans-serif;background:#FCFCFC;color:#4E5A6E;margin:0}"
           "main{max-width:1200px;margin:0 auto;padding:40px 16px}h1{color:#090806;letter-spacing:-.03em}"
           ".par{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:24px 0 64px}"
           ".col{background:#fff;border:1px solid #E5E5E5;border-radius:28px;padding:8px 28px;min-width:0}"
           ".rot{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#367BF7;margin:16px 0}"
           ".col h2{color:#090806;font-size:22px;letter-spacing:-.02em;background:#EAF1FE;border-radius:10px;padding:6px 10px}"
           ".neste-artigo{border:1px solid #E5E5E5;border-radius:20px;padding:4px 20px;margin:16px 0}"
           ".imagem{display:inline-block;background:#EDEDED;border-radius:8px;padding:2px 8px;font-size:12px}"
           "@media(max-width:800px){.par{grid-template-columns:1fr}}")
    corpo = []
    for titulo, antes, depois in previa:
        limpa = lambda x: re.sub(r"<img[^>]*>", '<span class="imagem">[imagem]</span>',
                                 re.sub(r"<iframe[^>]*>.*?</iframe>", '<span class="imagem">[vídeo]</span>', x, flags=re.S))
        corpo.append(f'<h1>{H.escape(titulo)}</h1><div class="par">'
                     f'<div class="col"><p class="rot">Antes</p>{limpa(antes)}</div>'
                     f'<div class="col"><p class="rot">Depois (títulos novos em azul claro)</p>{limpa(depois)}</div></div>')
    open(os.path.join(SAIDA, "previa.html"), "w", encoding="utf-8").write(
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Tópicos: antes e depois</title>'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700&display=swap" rel="stylesheet">'
        f"<style>{css}</style></head><body><main>{''.join(corpo)}</main></body></html>")


if __name__ == "__main__":
    main()
