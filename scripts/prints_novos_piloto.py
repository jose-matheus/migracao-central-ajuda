"""
Piloto dos prints novos (19/11/2026, aprovado pelo Matheus): troca as imagens quebradas (links temporários do Google Docs,
lh7-rt.googleusercontent.com) dos artigos 236, 273 e 283 por prints novos da plataforma, já enviados aos Arquivos do
HubSpot, e ajusta o texto dos passos em que o menu mudou de lugar (nomes conferidos na tela da plataforma em 19/11/2026).

Corpo de partida: a última versão importada de cada artigo (hubspot_import_topicos.csv para 236 e 273,
hubspot_import.csv para 283). Saída: saida/final/hubspot_import_prints_piloto.csv (importar com "Publicado" + "Substituir").
"""
import csv
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
HUBFS = "https://00000000.fs1.hubspotusercontent-na1.net/hubfs/00000000/Knowledge%20Base%20Import/"


def img(nome, alt):
    return f'<img src="{HUBFS}{nome}" alt="{alt}" style="max-width: 100%; " />'


MUDANCAS = {
    "236": {
        "fonte": "hubspot_import_topicos.csv",
        "imagens": [img("menu-minha-conta.png", "Menu do usuário no canto inferior esquerdo com a opção Minha Conta"),
                    img("empresa-idioma.png", "Aba Informações da Empresa com o campo Idioma e o botão Salvar alterações")],
        "textos": [("No canto superior direito, ao lado do nome da empresa, clique na seta e selecione a opção &quot;Minha conta&quot;:",
                    "No canto inferior esquerdo da tela, clique no ícone da Acme e selecione a opção &quot;Minha Conta&quot;:")],
    },
    "273": {
        "fonte": "hubspot_import_topicos.csv",
        "imagens": [img("agentes-criar-novo.png", "Tela Agentes de IA com o item do menu lateral e o botão Criar novo")],
        "textos": [("vá até a aba <strong>Agentes AI</strong> (no menu superior) e clique no botão\xa0<strong>+ Criar novo agente</strong>.",
                    "clique em <strong>Agentes de IA</strong>, no menu lateral, e depois no botão\xa0<strong>+ Criar novo</strong>.")],
    },
    "283": {
        "fonte": "hubspot_import.csv",
        "imagens": [img("agente-historico-mensagens.png", "Analytics do agente com a opção Histórico de mensagens")],
        "textos": [("Vá até a aba <strong>“Assistente AI”</strong> no menu lateral:",
                    "Vá até a aba <strong>“Agentes de IA”</strong> no menu lateral:"),
                   ("no assistente desejado;", "no agente desejado;")],
    },
}
QUEBRADA = re.compile(r'<img[^>]*src="https://lh7-rt\.googleusercontent\.com[^"]*"[^>]*>')

linhas = []
for num, m in MUDANCAS.items():
    linha = next(x for x in csv.DictReader(open(os.path.join(FINAL, m["fonte"]), encoding="utf-8"))
                 if f"/article/{num}-" in x["URL"])
    corpo = linha["ARTICLE_BODY"]
    quebradas = QUEBRADA.findall(corpo)
    assert len(quebradas) == len(m["imagens"]), (num, len(quebradas))
    for velha, nova in zip(quebradas, m["imagens"]):
        corpo = corpo.replace(velha, nova, 1)
    for antes, depois in m["textos"]:
        assert corpo.count(antes) == 1, (num, antes)
        corpo = corpo.replace(antes, depois)
    assert "lh7-rt" not in corpo
    linha["ARTICLE_BODY"] = corpo
    linhas.append(linha)
    print(num, "ok:", len(quebradas), "imagem(ns),", len(m["textos"]), "trecho(s)")

destino = os.path.join(FINAL, "hubspot_import_prints_piloto.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)
print("ok:", destino)
