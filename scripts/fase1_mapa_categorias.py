"""
Fase 1: gera saida/fase1/mapa_categorias.csv e a contagem da árvore proposta.
Uso: python scripts/fase1_mapa_categorias.py
"""
import csv
import json
import os
import sys
from collections import OrderedDict

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida", "fase1")

WA, WS, INT, SB, CP = "WhatsApp Suite", "Website Suite", "Integrações", "ShopBot", "Conta e planos"
LR = "Leads e relatórios"
# Categorias compartilhadas pelos três produtos (cada artigo existe uma vez só;
# cada produto ganha um artigo-índice com links para elas).
COMPARTILHADAS = [INT, LR, CP]

# Árvore proposta, na ordem de exibição.
ARVORE = OrderedDict([
    (WA, ["Primeiros passos", "Caixa de entrada e conversas", "Equipe e configurações",
          "Agente de IA", "Campanhas e disparos", "Templates", "Integrações e rastreamento de origem",
          "Relatórios", "Erros e soluções"]),
    (WS, ["Instalação no site", "Criar e editar o fluxo", "Qualificação e condicionais",
          "Chamadas de conversão", "Design e exibição", "Fluxos por página e dispositivo",
          "Redirecionamento para WhatsApp e agenda", "Eventos de conversão (GA4, Meta e Ads)",
          "Agente de IA e Live Chat", "Leads do chat do site", "Dashboard e Analytics"]),
    (SB, ["Configurar o ShopBot", "Conectar sua loja"]),
    (INT, ["Visão geral e solução de problemas", "RD Station", "CRMs",
           "Automação de marketing e outras ferramentas", "Webhook e conectores",
           "Eventos de marketing (Meta e GA4)"]),
    (LR, ["Recebimento e relatórios de leads"]),
    (CP, ["Conheça a Acme", "Planos e teste grátis", "Assinatura, pagamento e cancelamento",
          "Acesso, usuários e segurança"]),
])

# Subcategoria antiga -> subcategoria nova "equivalente" (para decidir manter x mover).
EQUIV = {
    ("Configurações da conta", "Implementação"): (WS, "Instalação no site"),
    ("Configurações da conta", "Conheça a Acme"): (CP, None),
    ("Configurações da conta", "Configurações da conta"): (CP, "Acesso, usuários e segurança"),
    ("Tudo sobre o seu fluxo", "Personalize o conteúdo do seu Fluxo"): (WS, "Criar e editar o fluxo"),
    ("Tudo sobre o seu fluxo", "Condicionais e Lead Scoring"): (WS, "Qualificação e condicionais"),
    ("Tudo sobre o seu fluxo", "Chamadas de conversão"): (WS, "Chamadas de conversão"),
    ("Tudo sobre o seu fluxo", "Design e Exibição do seu Fluxo"): (WS, "Design e exibição"),
    ("Tudo sobre o seu fluxo", "Fluxos Personalizados por Página"): (WS, "Fluxos por página e dispositivo"),
    ("Tudo sobre o seu fluxo", "Redirecionamento do lead"): (WS, "Redirecionamento para WhatsApp e agenda"),
    ("Tudo sobre o seu fluxo", "Como monitorar os eventos do chatbot"): (WS, "Eventos de conversão (GA4, Meta e Ads)"),
    ("Gerencie seus Leads", "Recebimento de Leads"): (LR, "Recebimento e relatórios de leads"),
    ("Gerencie seus Leads", "Analise seus leads e fluxos"): (WS, "Dashboard e Analytics"),
    ("Assistente AI", "Como configurar a assistente IA"): (WS, "Agente de IA e Live Chat"),
    ("Assistente AI", "Shopbot"): (SB, None),
    ("Integração", "Tutoriais de integrações nativas"): (INT, None),
    ("Integração", "Tutoriais de integrações não nativas"): (INT, "Webhook e conectores"),
    ("Integração", "Configurações adicionais para Integrações"): (INT, "Visão geral e solução de problemas"),
    ("Integração", "Com quais ferramentas posso integrar a Acme?"): (INT, "Visão geral e solução de problemas"),
    ("Whatsapp Suite", "Onboarding - Acme Whatsapp Suite"): (WA, "Primeiros passos"),
    ("Whatsapp Suite", "Gestão de Conversas"): (WA, "Caixa de entrada e conversas"),
    ("Whatsapp Suite", "Configurações"): (WA, "Equipe e configurações"),
    ("Whatsapp Suite", "Agente AI no WhatsApp"): (WA, "Agente de IA"),
    ("Whatsapp Suite", "Campanhas de Whatsapp"): (WA, "Campanhas e disparos"),
    ("Whatsapp Suite", "Templates e Utilidades"): (WA, "Templates"),
    ("Whatsapp Suite", "Rastrear origem e disparar eventos de conversão"): (WA, "Integrações e rastreamento de origem"),
    ("Whatsapp Suite", "Relatório"): (WA, "Relatórios"),
    ("Whatsapp Suite", "Erros e Correções"): (WA, "Erros e soluções"),
    ("Whatsapp Suite", "Conta"): (WA, None),
}

P = {}  # numero -> (categoria, subcategoria)
def put(cat, sub, *nums):
    assert sub in ARVORE[cat], (cat, sub)
    for n in nums:
        assert n not in P, n
        P[n] = (cat, sub)

# ---- WhatsApp Suite
put(WA, "Primeiros passos", 330, 423, 340, 376, 414, 415, 416, 417, 418, 419, 420, 421, 422, 347)
put(WA, "Caixa de entrada e conversas", 333, 356, 366, 368, 346, 353, 355, 354, 352, 393, 343, 401, 403)
put(WA, "Equipe e configurações", 319, 362, 400, 396, 320, 350, 323, 322, 373, 325, 324, 369, 372, 326, 410, 327)
put(WA, "Agente de IA", 389, 390, 392, 370, 428, 429)
put(WA, "Campanhas e disparos", 344, 382, 406, 412, 394)
put(WA, "Templates", 379, 381, 397, 386, 342, 328, 329)
put(WA, "Integrações e rastreamento de origem", 339, 341, 407, 398, 383, 404, 426)
put(WA, "Relatórios", 374, 334, 425)
put(WA, "Erros e soluções", 387, 391, 365, 385, 357, 359, 358, 360, 395, 427, 411)
# ---- Website Suite
put(WS, "Instalação no site", 36, 17, 37, 23, 25, 27, 56, 118, 210, 312, 41, 46)
put(WS, "Criar e editar o fluxo", 75, 29, 102, 231, 306, 124, 39, 26, 51, 13, 79, 28)
put(WS, "Qualificação e condicionais", 105, 88, 50, 117, 252, 77)
put(WS, "Chamadas de conversão", 92, 14, 47, 93, 248, 128, 232)
put(WS, "Design e exibição", 38, 64, 100, 263)
put(WS, "Fluxos por página e dispositivo", 33, 60, 84, 95)
put(WS, "Redirecionamento para WhatsApp e agenda", 19, 62, 83, 40, 129, 112, 377)
put(WS, "Eventos de conversão (GA4, Meta e Ads)", 120, 250, 122, 211, 384, 371, 409)
put(WS, "Agente de IA e Live Chat", 221, 220, 223, 251, 257, 245, 283, 284, 349, 305)
put(WS, "Leads do chat do site", 78, 42, 107)
put(INT, "Eventos de marketing (Meta e GA4)", 363, 375)
put(LR, "Recebimento e relatórios de leads", 18, 119, 30, 405, 49, 234)
put(WS, "Dashboard e Analytics", 101, 115, 104, 265)
# ---- Integrações
put(INT, "Visão geral e solução de problemas", 82, 267, 309, 308, 240, 307)
put(INT, "RD Station", 20, 66, 44)
put(INT, "CRMs", 61, 109, 57, 402, 262, 76, 111, 408, 87)
put(INT, "Automação de marketing e outras ferramentas", 81, 90, 89, 59, 91, 229, 246)
put(INT, "Webhook e conectores", 58, 24, 86, 226)
# ---- ShopBot
put(SB, "Configurar o ShopBot", 285, 286, 287, 380, 276)
put(SB, "Conectar sua loja", 277, 271, 278, 275, 273, 280, 272, 274)
# ---- Conta e planos
put(CP, "Conheça a Acme", 103, 304, 69)
put(CP, "Planos e teste grátis", 67, 241, 242, 243, 244, 48)
put(CP, "Assinatura, pagamento e cancelamento", 68, 204, 73, 313)
put(CP, "Acesso, usuários e segurança", 35, 74, 99, 236, 239)

# Ações especiais: numero -> (acao, observacao)
FUNDIR = {
    119: (18, "Texto quase idêntico ao artigo 18 (mesmo passo a passo). Manter o 18 (mais visto e atualizado em 2026-08)."),
    93: (47, "Aula em vídeo sobre chamadas inteligentes; levar o vídeo para o tutorial 47."),
    95: (84, "Aula em vídeo sobre personalização por dispositivo; levar o vídeo para o tutorial 84."),
    88: (105, "Vídeo de boas práticas de qualificação; mesmo tema do 105 (artigo mais visto da central)."),
    128: (248, "Ambos tratam de chamadas geradas por IA; o 128 descreve o lançamento de jun/2023. Manter o 248 (passo a passo atual)."),
    14: (92, "Boas práticas de chamada repetem o início do 92; juntar como seção 'Boas práticas' no 92."),
    412: (406, "Mesmo recurso (webhook de WhatsApp Flows). Manter a URL do 406 (mais visto, atualizado em 2026-10) e aproveitar o texto mais completo do 412."),
}
ARQUIVAR = {
    404: "Publicado com 'Em construção' e sem conteúdo.",
    396: "Publicado com 'Em construção' e sem conteúdo; o tema está no 400.",
    305: "Publicado com 'Em construção' e sem conteúdo.",
    276: "Publicado com 'Em construção' e sem conteúdo (Megazord).",
    429: "Não publicado e vazio.",
    426: "Não publicado e vazio.",
    347: "Não publicado e vazio; o tema Coexistence está no 376 e no 387.",
    411: "Não publicado e vazio.",
    394: "Não publicado e vazio; o tema está no 406/412.",
    427: "Não publicado; duplica o 365 (Erro 131049).",
    46: "Não publicado (3.422 views históricas). Possivelmente substituído pelo 312 (acionadores). Verificar com o time.",
    327: "Não publicado, mas com conteúdo (assinatura automática do atendente). Verificar com o time se o recurso existe; se sim, migrar.",
    307: "Não publicado; aviso de segurança do Google Sheets (out/2025). Verificar com o time se ainda vale.",
    240: "Não publicado; troubleshooting do HubSpot com conteúdo. Verificar com o time se deve entrar.",
}
FLOWS = ("Fase 3: 'WhatsApp Flows' → 'Campanhas de múltiplos passos', inclusive no título (confirmado pelo Matheus "
         "em 2026-11-13) [wiki/empresa/o-que-as-sprints-respondem.md].")
ECOM ="Integração de e-commerce: exclusiva do ShopBot (Matheus, 2026-11-13). Fica no ShopBot, fora da categoria compartilhada Integrações."
OBS = {
    273: ECOM, 272: ECOM, 280: ECOM, 274: ECOM, 271: ECOM, 277: ECOM, 275: ECOM, 278: ECOM,
    363: "Compartilhado: painel em Minha conta, vale para os três produtos (confirmado pelo Matheus em 2026-11-13).",
    375: "Compartilhado: painel em Minha conta, vale para os três produtos (confirmado pelo Matheus em 2026-11-13).",
    18: "Compartilhado: e-mails de recebimento valem para os três produtos (confirmado pelo Matheus em 2026-11-13). Fase 3: o passo a passo cita 'Gerenciar Fluxos', conferir o caminho em cada produto.",
    30: "Compartilhado (confirmado pelo Matheus em 2026-11-13).",
    405: "Compartilhado (confirmado pelo Matheus em 2026-11-13).",
    234: "Compartilhado (confirmado pelo Matheus em 2026-11-13).",
    78: "Ficou no Website: lead completo/incompleto é conceito do fluxo do chat. Verificar com o time se vale para os outros produtos.",
    42: "Ficou no Website. Verificar com o time se o diagnóstico vale para os três produtos; se sim, mover para Leads e relatórios.",
    107: "Ficou no Website (vídeo sobre a dashboard do chat). Verificar com o time.",
    349: "Live Chat sai da coleção WhatsApp: no Brain, Live Chat é parte do Website [d-2026-10-31-decisoes-antigas-do-brain, item -018].",
    428: "Estava na coleção 'Tudo sobre o seu fluxo' sem categoria; é recurso do WhatsApp Suite (follow-up) [wiki/empresa/produtos/whatsapp-suite.md].",
    409: "Estava em Configurações da conta; é envio de conversão do chat do site.",
    308: "Estava em Recebimento de Leads; é sobre erro de integração.",
    312: "Estava em Design e exibição; cliente procura 'inserir chat em botão' na instalação.",
    41: "Estava em Design e exibição; é problema de instalação (chat não aparece). Só vídeo.",
    79: "Subcategoria antiga 'Página de Captura' tinha 1 artigo.",
    28: "Subcategoria antiga 'Teste A/B' tinha 1 artigo.",
    13: "Subcategoria antiga 'Aumentar taxa de conversão' tinha 2 artigos.",
    102: "Subcategoria antiga 'Aumentar taxa de conversão' tinha 2 artigos. Só vídeo.",
    382: FLOWS, 406: FLOWS, 341: FLOWS,
    400: "Fase 3: 'agente' → 'atendente' (Sprint 92, 2026-03-27) [wiki/empresa/linha-do-tempo-do-produto.md].",
    353: "Fase 3: 'agente' → 'atendente' (Sprint 92, 2026-03-27) [wiki/empresa/linha-do-tempo-do-produto.md].",
    362: "Fase 3: 'agente' → 'atendente' (Sprint 92, 2026-03-27) [wiki/empresa/linha-do-tempo-do-produto.md].",
    410: "Estava em 2 categorias (Conta | Configurações); escolhida Equipe e configurações.",
    425: "Estava em 3 categorias (Campanhas | Gestão de Conversas | Relatório); escolhida Relatórios.",
    408: "Estava em 2 categorias (nativas | Com quais ferramentas); escolhida CRMs.",
    36: "Hub com links para os tutoriais de instalação; links apontam para help.marcaantiga.com.br (Fase 3).",
    49: "Compartilhado (confirmado pelo Matheus em 2026-11-13). Sobrepõe parcialmente o 405 (relatórios automáticos). Mantido separado: tem 2.853 views e responde a uma tarefa específica.",
    383: "Sobrepõe parcialmente o 398 e o 407 (origem das conversas no WhatsApp). Avaliar fusão na revisão.",
    323: "Sobrepõe o 419 (onboarding) e o 354. O 419 é conceitual (etapa 6 de 9), o 323 é passo a passo: manter os dois.",
    319: "Sobrepõe o 414 (onboarding, conceitual). Manter os dois.",
    320: "Sobrepõe o 415 (onboarding, conceitual). Manter os dois.",
    350: "Sobrepõe o 417 (onboarding) e o 389 (agente fora do horário). Manter os três.",
    324: "Sobrepõe o 421 (onboarding, conceitual). Manter os dois.",
    322: "Sobrepõe o 422 (onboarding, conceitual). Manter os dois.",
    342: "Sobrepõe o 420 (onboarding, conceitual). Manter os dois.",
    210: "Verificar se o 312 (acionadores) substituiu este método.",
    118: "Verificar se o 312 (acionadores) substituiu este método.",
    313: "Fase 3: conferir no Brain se o programa de indicação segue ativo (o Brain registra que não existe programa de parceiros, que é outro assunto).",
    239: "Específico de clientes AppSumo.",
    423: "Artigo só com vídeo.",
    67: "Fase 3: conferir planos e preços contra precos-e-planos (canon, 2026-11-09).",
    241: "Fase 3: Brain diz que o Free para em 15 leads acumulados, não é mensal [precos-e-planos].",
    242: "Fase 3: conferir contra precos-e-planos.", 243: "Fase 3: conferir contra precos-e-planos.",
    244: "Fase 3: conferir contra precos-e-planos.",
    48: "Fase 3: conferir regras do teste grátis no Brain (não há trial de WhatsApp, decisão de 2026-10-02).",
    285: "ShopBot está despriorizado (foco-de-produto, 2026-10-31): migrar como está, sem conteúdo novo.",
}

d = json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))
arts = {a["numero"]: a for a in d["artigos"]}
faltando = set(arts) - set(P)
sobrando = set(P) - set(arts)
assert not faltando and not sobrando, (faltando, sobrando)

linhas = []
for a in d["artigos"]:
    n = a["numero"]
    cat, sub = P[n]
    cats_ant = [c["nome"] for c in a["categorias"] if c["nome"] and c["nome"].lower() != "uncategorized"]
    sub_ant = " | ".join(cats_ant)
    col = a["colecao"]["nome"]
    obs = []
    if n in FUNDIR:
        alvo = FUNDIR[n][0]
        acao = "fundir"
        obs.append(f"Fundir em {alvo} ({arts[alvo]['titulo']}). {FUNDIR[n][1]}")
    elif n in ARQUIVAR:
        acao = "arquivar"
        obs.append(ARQUIVAR[n])
    else:
        eq = EQUIV.get((col, cats_ant[0] if cats_ant else ""))
        acao = "manter" if eq and eq[0] == cat and (eq[1] in (None, sub)) else "mover"
    if a["status"] != "published" and n not in ARQUIVAR:
        obs.append("Não publicado no Help Scout.")
    if n in OBS:
        obs.append(OBS[n])
    elif cat in COMPARTILHADAS and acao in ("manter", "mover"):
        obs.append("Categoria compartilhada pelos três produtos.")
    linhas.append({
        "numero": n,
        "url_antiga": a["url_publica"],
        "titulo": a["titulo"],
        "status_helpscout": a["status"],
        "visualizacoes": a["visualizacoes"] or 0,
        "categoria_antiga": col,
        "subcategoria_antiga": sub_ant,
        "categoria_nova": cat,
        "subcategoria_nova": sub,
        "acao": acao,
        "observacao": " ".join(obs),
    })

ordem_cat = list(ARVORE)
linhas.sort(key=lambda r: (ordem_cat.index(r["categoria_nova"]),
                           ARVORE[r["categoria_nova"]].index(r["subcategoria_nova"]),
                           -r["visualizacoes"]))
os.makedirs(SAIDA, exist_ok=True)
with open(os.path.join(SAIDA, "mapa_categorias.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0]), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)

# Contagem: artigos que vão existir no HubSpot (manter + mover)
print("Contagem final (manter+mover) | fundir | arquivar | views")
tot = {"final": 0, "fundir": 0, "arquivar": 0}
for cat, subs in ARVORE.items():
    rs = [r for r in linhas if r["categoria_nova"] == cat]
    fin = [r for r in rs if r["acao"] in ("manter", "mover")]
    print(f"\n{cat}: {len(fin)} finais | {sum(r['acao']=='fundir' for r in rs)} fundir | "
          f"{sum(r['acao']=='arquivar' for r in rs)} arquivar | {sum(r['visualizacoes'] for r in rs):,} views")
    for s in subs:
        rr = [r for r in rs if r["subcategoria_nova"] == s]
        ff = [r for r in rr if r["acao"] in ("manter", "mover")]
        print(f"   {s}: {len(ff)}  (fundir {sum(r['acao']=='fundir' for r in rr)}, arquivar {sum(r['acao']=='arquivar' for r in rr)}, views {sum(r['visualizacoes'] for r in rr):,})")
    tot["final"] += len(fin)
    tot["fundir"] += sum(r["acao"] == "fundir" for r in rs)
    tot["arquivar"] += sum(r["acao"] == "arquivar" for r in rs)
from collections import Counter
print("\nTotais:", tot, "| ações:", dict(Counter(r["acao"] for r in linhas)), "| linhas:", len(linhas))
