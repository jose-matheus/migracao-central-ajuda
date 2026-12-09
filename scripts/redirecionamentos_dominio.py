"""
Redirecionamentos que faltam depois da troca de domínio (24/11/2026):
- 38 páginas de coleção e categoria do Help Scout -> categoria nova (mapa do artefato de SEO do Luby);
- 7 artigos fundidos (saida/final/redirecionamentos_fusoes.csv, aprovado na Fase 1);
- 4 artigos arquivados que estavam publicados (sugestão do artefato do Luby).
O redirecionamento flexível /article/{slug} -> /pt-br/article/{slug} já existe no HubSpot e cobre o resto.
Saída: saida/final/redirecionamentos_dominio.csv e conferência de cada destino no ar.
"""
import csv
import os
import urllib.request
import urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
D = "https://help.exemplo.com.br"
CAT = {
    "conta": "/pt-br/conta-e-planos",
    "integ": "/pt-br/integra%C3%A7%C3%B5es",
    "leads": "/pt-br/leads-e-relat%C3%B3rios",
    "shop": "/pt-br/shopbot",
    "web": "/pt-br/website-suite",
    "wpp": "/pt-br/whatsapp-suite",
}
COLECOES = [
    ("/category/300-conheca-a-acme", "conta"), ("/category/302-configuracoes-da-conta", "conta"),
    ("/category/207-tutoriais-de-integracoes-nativas", "integ"), ("/category/208-tutoriais-de-integracoes-nao-nativas", "integ"),
    ("/category/209-com-quais-ferramentas-posso-integrar-a-acme", "integ"),
    ("/category/268-configuracoes-adicionais-das-integracoes", "integ"), ("/category/279-recebimento-de-lead", "leads"),
    ("/category/270-shopbot", "shop"), ("/category/11-performance", "web"), ("/category/269-como-configurar-a-assistente-ia", "web"),
    ("/category/288-aumentar-taxa-de-conversao", "web"), ("/category/289-qualificacao-condicionais-e-lead-scoring", "web"),
    ("/category/290-personalize-o-conteudo-do-seu-fluxo", "web"), ("/category/291-fluxos-personalizados-por-pagina", "web"),
    ("/category/292-design-e-exibicao-do-seu-fluxo", "web"), ("/category/293-recebimento-de-leads-whatsapp-e-e-mail", "web"),
    ("/category/294-pagina-de-captura", "web"), ("/category/296-teste-ab", "web"),
    ("/category/297-como-monitorar-os-eventos-do-chatbot", "web"), ("/category/303-implementacao", "web"),
    ("/category/348-live-chat", "web"), ("/category/70-marca", "web"), ("/category/318-configuracoes", "wpp"),
    ("/category/331-erros-e-correcoes", "wpp"), ("/category/332-templates-e-utilidades", "wpp"), ("/category/335-relatorio", "wpp"),
    ("/category/337-gestao-de-conversas", "wpp"), ("/category/345-campanhas-de-whatsapp", "wpp"), ("/category/367-conta", "wpp"),
    ("/category/388-agente-no-whatsapp", "wpp"), ("/category/399-rastrear-origem-e-disparar-eventos-de-conversao", "wpp"),
    ("/category/413-onboarding---acme-whatsapp-suite", "wpp"), ("/collection/96-integracao", "integ"),
    ("/collection/1-gerencie-seus-leads", "web"), ("/collection/217-assistente-ai", "web"),
    ("/collection/4-tudo-sobre-o-seu-fluxo", "web"), ("/collection/7-configuracoes-da-conta", "web"),
    ("/collection/314-whatsapp-suite", "wpp"),
]
ARQUIVADOS = [
    ("/article/276-como-integracao-a-megazord", "/pt-br/article/58-como-configurar-uma-integracao-via-webhook"),
    ("/article/305-como-criar-uma-caixa-de-entrada-do-chat-realtime", CAT["web"]),
    ("/article/396-como-adicionar-os-atendentes-na-caixa-de-entrada", "/pt-br/article/400-como-adicionar-um-agente-a-caixa-de-entrada"),
    ("/article/404-como-configurar-o-tracking-de-dados-do-whatsapp", CAT["wpp"]),
]

linhas = [(D + o, D + CAT[c], "coleção/categoria do Help Scout") for o, c in COLECOES]
for r in csv.DictReader(open(os.path.join(FINAL, "redirecionamentos_fusoes.csv"), encoding="utf-8")):
    linhas.append((r["url_antiga"], r["redirecionar_para"].replace("/article/", "/pt-br/article/"), r["motivo"]))
linhas += [(D + o, D + d, "arquivado") for o, d in ARQUIVADOS]


def status(u):
    try:
        return urllib.request.urlopen(urllib.request.Request(u + "?cb=r1", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).status
    except urllib.error.HTTPError as e:
        return e.code


cache = {}
for o, d, m in linhas:
    if d not in cache:
        cache[d] = status(d)
ruins = [(d, s) for d, s in cache.items() if s != 200]
print(len(linhas), "redirecionamentos;", len(cache), "destinos;", "destinos com erro:", ruins)

with open(os.path.join(FINAL, "redirecionamentos_dominio.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["url_antiga", "redirecionar_para", "motivo"])
    w.writerows(linhas)
# Formato do importador do HubSpot: URL original, URL de destino (sem cabeçalho extra)
with open(os.path.join(FINAL, "hubspot_redirecionamentos_dominio.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Original URL", "Redirect to"])
    w.writerows((o, d) for o, d, _ in linhas)
# A regra flexível /article/{slug} -> /pt-br/article/{slug} passa na frente dos específicos no HubSpot.
# Por isso os 11 artigos (fusões e arquivados) também ganham redirecionamento a partir do caminho com /pt-br.
segundo = [(o.replace("/article/", "/pt-br/article/"), d) for o, d, m in linhas if "/article/" in o]
with open(os.path.join(FINAL, "hubspot_redirecionamentos_dominio_ptbr.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Original URL", "Redirect to"])
    w.writerows(segundo)
print("ok;", len(segundo), "com /pt-br")
