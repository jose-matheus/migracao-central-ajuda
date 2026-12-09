"""
Segunda leva dos prints novos (19/11/2026): troca as imagens quebradas (links temporários do Google Docs) de 10 artigos
por prints novos da plataforma e ajusta o texto onde o menu mudou de lugar. Mesmo método do piloto
(scripts/prints_novos_piloto.py). Imagens sem tela equivalente para fotografar sem alterar a conta são retiradas do
artigo (None), em vez de ficarem com o ícone de imagem quebrada.

Os PNG ficam em saida/prints_novos/ e precisam estar nos Arquivos do HubSpot (pasta "Knowledge Base Import") antes
da importação. Saída: saida/final/hubspot_import_prints_lote2.csv (importar com "Publicado" + "Substituir").
"""
import csv
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
HUBFS = "https://00000000.fs1.hubspotusercontent-na1.net/hubfs/00000000/Knowledge%20Base%20Import/"
QUEBRADA = re.compile(r'(<p>)?<img[^>]*src="https://lh7-rt\.googleusercontent\.com[^"]*"[^>]*>(</p>)?')

IMG = {
    "criar": ("agentes-criar-novo.png", "Tela Agentes de IA com o item do menu lateral e o botão Criar novo"),
    "etapa1": ("agente-etapa1-ecommerce.png", "Etapa Configurar Agente com identificador, opção Para e-commerce, mensagem padrão e botão Salvar e Avançar"),
    "conteudo": ("agente-etapa-conteudo.png", "Etapa Adicionar conteúdo com as opções Sitemap XML, Google Shopping, páginas e documentos"),
    "testar": ("agente-etapa-testar.png", "Etapa Testar Agente com o chat de simulação"),
    "fluxo": ("agente-etapa-fluxo.png", "Etapa Adicione em um fluxo com o botão Adicionar Agente"),
    "chamadas": ("fluxo-ver-melhores-chamadas.png", "Aba Qualifique seus Leads do fluxo com o botão Ver melhores chamadas"),
    "chamadas_ia": ("fluxo-chamadas-geradas-ia.png", "Janela Chamadas geradas por IA com o campo da URL e o botão Gerar Chamadas"),
    "bloco_ia": ("fluxo-bloco-agente-ia.png", "Bloco Acme AI no fluxo de perguntas"),
    "condicional": ("fluxo-condicional-intencao.png", "Bloco de condição criado a partir da intenção Problemas com a finalização da compra"),
    "intencao": ("fluxo-analise-intencao.png", "Campo Análise de Intenção com as intenções disponíveis"),
}


def img(chave):
    nome, alt = IMG[chave]
    return f'<p><img src="{HUBFS}{nome}" alt="{alt}" style="max-width: 100%; " /></p>'


MENU_ANTES = ("vá até a aba\xa0<strong>Agentes AI</strong>\xa0(no menu superior) e clique no botão\xa0"
              "<strong>+ Criar novo agente</strong>.")
MENU_DEPOIS = ("clique em\xa0<strong>Agentes de IA</strong>, no menu lateral, e depois no botão\xa0"
               "<strong>+ Criar novo</strong>.")

MUDANCAS = {
    "248": (["chamadas", "chamadas_ia"],
            [("<p>No vídeo abaixo, mostra como funciona essa configuração:</p>",
              "<p>Veja abaixo a janela de chamadas geradas por IA:</p>")]),
    "251": (["bloco_ia", "condicional", "intencao"], []),
    "271": (["criar", "etapa1"], [(MENU_ANTES, MENU_DEPOIS)]),
    "272": (["criar"], [(MENU_ANTES, MENU_DEPOIS)]),
    "274": (["criar"], [(MENU_ANTES, MENU_DEPOIS)]),
    "275": (["criar"], [(MENU_ANTES, MENU_DEPOIS)]),
    "277": (["criar"], [(MENU_ANTES, MENU_DEPOIS)]),
    "278": (["criar"], [(MENU_ANTES, MENU_DEPOIS)]),
    "280": (["criar", None], [(MENU_ANTES, MENU_DEPOIS)]),
    "285": (["criar", "etapa1", None, "conteudo", "testar", "fluxo"],
            [("Acesse a aba “<b>Agentes AI</b>” no menu superior e clique em “<b>+ Criar novo Agente</b>”.",
              "Acesse “<b>Agentes de IA</b>” no menu lateral e clique em “<b>+ Criar novo</b>”.")]),
}

ultimo = {}
for nome in ["hubspot_import.csv", "hubspot_import_correcoes.csv", "hubspot_import_topicos.csv"]:
    for r in csv.DictReader(open(os.path.join(FINAL, nome), encoding="utf-8")):
        ultimo[r["URL"].split("/article/")[1].split("-")[0]] = r

linhas = []
for num, (imagens, textos) in MUDANCAS.items():
    linha = dict(ultimo[num])
    corpo = linha["ARTICLE_BODY"]
    achadas = list(QUEBRADA.finditer(corpo))
    assert len(achadas) == len(imagens), (num, len(achadas))
    for m, chave in reversed(list(zip(achadas, imagens))):  # de trás para frente, para não deslocar as posições
        corpo = corpo[:m.start()] + (img(chave) if chave else "") + corpo[m.end():]
    for antes, depois in textos:
        assert corpo.count(antes) == 1, (num, antes)
        corpo = corpo.replace(antes, depois)
    assert "lh7-rt" not in corpo
    linha["ARTICLE_BODY"] = corpo
    linhas.append(linha)
    print(num, "ok:", sum(1 for c in imagens if c), "nova(s),", imagens.count(None), "retirada(s),", len(textos), "trecho(s)")

destino = os.path.join(FINAL, "hubspot_import_prints_lote2.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)
print("ok:", destino)
