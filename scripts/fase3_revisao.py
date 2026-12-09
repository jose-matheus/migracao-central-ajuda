"""
Fase 3: revisão de conteúdo defasado.

Gera saida/fase3/relatorio_defasados.csv e aplica só correções seguras de texto
(troca de nome, domínio antigo, link interno, renomeação aprovada de WhatsApp Flows).
Correções de conteúdo (preço, plano, passo a passo, print) ficam só sugeridas.

Uso:
    python scripts/fase3_revisao.py --teste 27 382 82   # antes/depois em saida/fase3/teste/ (não grava artigos.json)
    python scripts/fase3_revisao.py --aplicar           # relatório + saida/fase3/artigos.json
    python scripts/fase3_revisao.py                     # só o relatório
Requer saida/fase3/links.csv (scripts/fase3_checar_links.py).
"""
import argparse
import copy
import csv
import difflib
import html as H
import json
import os
import re
import sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOJE = date(2026, 11, 13)
LIMITE_ANTIGO = "2025-05-13"   # 18 meses antes de HOJE
MUITAS_VIEWS = 1000
HISTORICO = {69}               # "MarcaAntiga agora é Acme!": contexto histórico, não trocar

B_PRECOS = "precos-e-planos (canon, vigente, 2026-11-09)"
B_FOCO = "foco-de-produto (canon, vigente, 2026-10-31)"
B_SPRINTS = "wiki/empresa/o-que-as-sprints-respondem.md (vigente, 2026-10-01) + confirmação do Matheus em 2026-11-13"
B_ATENDENTES = "wiki/empresa/linha-do-tempo-do-produto.md: Sprint 92 (2026-03-27) 'Mudar nomenclatura de Agentes para atendentes'"
B_FUP = "wiki/empresa/produtos/follow-up-de-whatsapp.md (vigente, 2026-10-31; manual v1.0 e respostas do CTO de 2026-10-05)"
B_WA = "wiki/empresa/produtos/whatsapp-suite.md (vigente, 2026-10-05)"


# --------------------------------------------------------------------------------------------
# Achados de conteúdo comparados com o Brain (revisão humana; nunca aplicados automaticamente)
# --------------------------------------------------------------------------------------------
ACHADOS_BRAIN = [
    (48, "Plano gratuito descrito como mensal ('15 leads gerados dentro de um mês', 'até o primeiro mês em que gerar mais de 15')",
     "contempla até 15 leads gerados dentro de um mês. Após essa liberação, o plano ficará ativo até o primeiro mês em que você gerar mais de 15 leads",
     "O plano Free não é mensal: vale até a conta atingir 15 leads (contador acumulado). Ao atingir, o plano para e o time oferece o plano pago; se o cliente não quiser, a reabertura no Free é manual. Não escrever '15 leads por mês'.",
     B_PRECOS + ", seção 'Plano Free — para em 15 leads' (o time Luby, 2026-10-02)", "alta"),
    (48, "Não diz que o teste grátis vale só para Website Suite (e ShopBot); WhatsApp Suite não tem teste",
     "Oferecemos 14 dias de plataforma grátis para que todos os clientes possam entender como funciona nossos serviços.",
     "Deixar claro que o teste de 14 dias é do Website Suite (e do ShopBot) e que o WhatsApp Suite não tem teste grátis.",
     "d-2026-09-30-produto-e-estrategia (decisão, vigente) item 3; whatsapp-suite.md (2026-10-02: não há trial de WhatsApp)", "média"),
    (241, "Plano gratuito descrito como mensal ('até 15 leads gerados por mês', 'ativo até o primeiro mês em que ultrapassar')",
     "que contempla até 15 leads gerados por mês . Após essa liberação, o plano gratuito ficará ativo até o primeiro mês em que você ultrapassar esse limite.",
     "Free vale até 15 leads acumulados; ao atingir, para; reabertura manual pelo time. Não escrever 'por mês'.",
     B_PRECOS + ", seção 'Plano Free'", "alta"),
    (67, "Plano gratuito descrito como mensal",
     "Caso você gere menos de 15 leads mensais , oferecemos o plano gratuito!",
     "Free vale até 15 leads acumulados (não é mensal).", B_PRECOS + ", seção 'Plano Free'", "alta"),
    (67, "Limite de fluxos do Starter diverge do Brain (artigo: 5 fluxos; Brain: 3 fluxos no plano de entrada)",
     "Limite de Fluxos 5 fluxos Ilimitados Ilimitados",
     "Verificar com o time qual é o limite divulgado do Starter. O Brain registra 'limite de 3 fluxos do plano de entrada' como regra comercial divulgada no site, e uma call de 2026-10-02 diz que o Starter limita a três fluxos.",
     B_PRECOS + " (o time Luby, 2026-10-05) + item k-20261002-mx11512870-007 (candidato)", "alta"),
    (242, "Limite de fluxos do Starter diverge do Brain (artigo: até 5; Brain: 3 no plano de entrada)",
     "Criação de até 5 fluxos (estruturas de conversas);",
     "Verificar com o time; o Brain registra 3 fluxos no plano de entrada (regra comercial divulgada).",
     B_PRECOS + " (o time Luby, 2026-10-05) + item k-20261002-mx11512870-007 (candidato)", "alta"),
    (67, "Tabela de planos não cita o Live Chat (no Brain, só no plano Full)",
     "Acme AI | A partir de 100 respostas | Gerente de contas executivo ...",
     "Verificar com o time e, se confirmado, incluir a linha 'Live Chat' só no Full.",
     "itens k-20260306-mx7550135-013, k-20260423-conv61747-001 e k-20261002-mx11512870-007 (candidatos, 3 fontes concordam)", "média"),
    (244, "Lista do plano Full não cita o Live Chat",
     "Acme AI (a partir de 100 respostas; Gerente de contas executivo; ...",
     "Verificar com o time e incluir 'Live Chat' na lista do Full.",
     "itens k-20260306-mx7550135-013 e k-20260423-conv61747-001 (candidatos)", "média"),
    (67, "Periodicidades de pagamento inconsistentes entre artigos (67 não cita trimestral; 242 a 244 citam)",
     "Possuímos planos: mensais, semestrais e anuais",
     "Alinhar com os artigos 242 a 244 depois de confirmar com o time. O canon cita semestral (~15%) e anual (~20%); a tabela de desconto inclui trimestral.",
     B_PRECOS + ", seção 'Website Suite — por faixa de acessos'", "baixa"),
    (204, "Cancelamento não cita a permanência mínima de 3 meses",
     "O cancelamento pode ser solicitado a qualquer momento entrando em contato direto com o nosso time de Customer Success!",
     "Incluir: permanência mínima de 3 meses; cancelamento sem multa a partir do 4º mês com aviso prévio de 30 dias; sem reembolso de plano anual pago. Confirmar o texto com o CS/jurídico.",
     B_PRECOS + " ('Permanência mínima de 3 meses vale também para o WhatsApp Suite', 2026-10-02) + item k-20260721-mx10173866-010 (verificado)", "alta"),
    (313, "Programa de indicação: no Brain o benefício vale só para o Website Suite; o artigo não restringe",
     "Agora você pode indicar a Acme para outras empresas e ganhar R$150 em vale-presente a cada nova assinatura",
     "Confirmar com o time se o programa segue ativo e deixar claro para quais produtos vale.",
     "itens k-20250717-mx3453283-016 (candidato) e k-20260806-mx10462761-011 (verificado: vale só para Website Suite)", "média"),
    (313, "Exemplo de preço não bate com a tabela oficial (R$ 559 é o Full 3k no mensal, não anual)",
     "Exemplo: um plano anual de R$559/mês passa a custar R$402,30/mês com o desconto aplicado.",
     "Trocar por exemplo calculado da tabela oficial ou retirar o exemplo de preço.", B_PRECOS + ", tabela Website Suite", "média"),
    (330, "Visão geral do WhatsApp Suite diz que o produto está 'em fase inicial de lançamento' e que métricas virão 'em breve'",
     "No momento, a Acme WhatsApp Suite está em fase inicial de lançamento, disponível para clientes que desejam testar a novidade em primeira mão.",
     "Reescrever o trecho: o WhatsApp Suite é o produto foco, vendido em planos Starter e Pro; analytics do agente, CSAT e SLA já existem; não há teste grátis. Conecta pela API oficial (com Coexistence).",
     B_FOCO + "; " + B_WA, "alta"),
    (82, "Número de integrações nativas diverge (artigo: 20; Brain: 24)",
     "Atualmente, possuímos integrações nativas com 20 plataformas.",
     "Verificar com o time a lista atual. O Brain registra 24 integrações nativas, e a central tem tutorial de cerca de 17.",
     B_PRECOS + " (2026-10-31) + " + B_WA + " (2026-10-02)", "média"),
    (428, "Texto sugere que o follow-up só funciona dentro da janela de 24h; no Brain ele envia fora da janela com modelo aprovado",
     "Os FUPs funcionam dentro da janela de 24h (72h se veio de anúncio). O modelo é sempre obrigatório.",
     "Esclarecer: dentro da janela sai mensagem comum ou da IA; fora dela sai só o modelo aprovado pela Meta, sem variáveis. Dentro da janela de anúncio (72h) não consome franquia.",
     B_FUP, "média"),
    (428, "Pausar o fluxo novo hoje não interrompe o follow-up: a conta volta ao follow-up antigo até a migração terminar",
     "Pausar Nada é enviado até alguém retomar",
     "Verificar com o CS se a migração já terminou; se não, incluir aviso temporário.",
     B_FUP + ", seção 'Desligar o fluxo não desliga o follow-up — por enquanto'", "média"),
    (112, "Preço da agenda (R$ 49 por vendedor/mês) não está na tabela oficial do Website Suite",
     "cada vendedor terá um custo de R$49,00 por mês.",
     "Verificar com o time. O único R$ 49 de agenda no Brain é da tabela antiga do WhatsApp Suite (até 2026-09-30). Sugestão: tirar o valor do artigo e mandar falar com o comercial.",
     B_PRECOS + ", 'WhatsApp Suite — tabela anterior', módulos adicionais", "alta"),
    (128, "Cita o plano 'Growth', nome antigo",
     "desde o plano Starter até o Growth",
     "Trocar pelos planos atuais (Starter, Pro e Full). O artigo será fundido no 248.",
     "item k-20260317-conv45294-005 (contratação antiga no 'plano Growth'); " + B_PRECOS, "média"),
    (349, "Diz que o Live Chat integra com ferramentas de ticket ou CRM; no Brain o Live Chat não sincroniza com o CRM",
     "é possível integrar o Live Chat a outras ferramentas de suporte que sua empresa já usa (como sistemas de ticket ou CRM).",
     "Verificar com o time. Se não houver integração, retirar a dica.",
     "r-2026-03-06-website-suite-live-chat-imobiliaria-com-agencia (call, 2026-03-06)", "média"),
    (398, "Recurso marcado como 'Em beta — disponível em breve para toda a base'",
     "Rastreamento de origem: Em beta — Disponível em breve para toda a base",
     "Verificar com o time se já está disponível para todos e atualizar.", "verificar com o time (o Brain não cobre)", "média"),
    (420, "Categoria de template marcada como 'em breve' (OTP)", "Mensagem de verificação OTP (em breve)",
     "Verificar com o time se já está disponível.", "verificar com o time (o Brain não cobre)", "baixa"),
    (410, "Recurso descrito como novidade ainda não disponível", "quando a novidade já estiver disponível, poderá usar imediatamente",
     "Verificar com o time se os nomes de usuário do WhatsApp já estão disponíveis.", "verificar com o time (o Brain não cobre)", "baixa"),
    (246, "Regra de teste de 14 dias para clientes free na integração com a Reportei", "Clientes free: Tem direito a 14 dias de teste.",
     "Verificar com o time se a regra ainda vale.", "verificar com o time (o Brain não cobre)", "baixa"),
]

# Artigos do WhatsApp Suite que usam "agente(s)" para a pessoa que atende (renomeado para "atendente").
AGENTE_HUMANO = {319: "13", 320: "4", 326: "2", 333: "2", 334: "1", 339: "3", 353: "4 (inclusive no título)",
                 362: "6 (inclusive no título)", 374: "2", 400: "5 (inclusive no título)", 401: "1"}

CONTATO_PESSOA = {68: "comercial@exemplo.com.br e WhatsApp pessoal", 330: "comercial@exemplo.com.br e WhatsApp pessoal",
                  349: "comercial@ e cs@exemplo.com.br e WhatsApps pessoais"}

# --------------------------------------------------------------------------------------------
# Renomeação aprovada: WhatsApp Flows -> Campanhas de múltiplos passos (trechos exatos, revisados)
# "Flow is not active" é mensagem literal da API e não muda.
# --------------------------------------------------------------------------------------------
T382 = "Como criar campanhas de múltiplos passos no WhatsApp"
FLOWS = {
    341: {"html": [("<strong>WhatsApp → Flows</strong>", "<strong>Campanhas de múltiplos passos</strong> (antigo WhatsApp Flows)")]},
    382: {"titulo": T382,
          "html": [("<p>Os <b>WhatsApp Flows</b> são", "<p>As <b>Campanhas de múltiplos passos</b> (antigo WhatsApp Flows) são"),
                   ("<strong> WhatsApp Flows. </strong>", "<strong> Campanhas de múltiplos passos. </strong>"),
                   ("Na tela de WhatsApp Flows,", "Na tela de Campanhas de múltiplos passos,"),
                   ("lista da tela principal de WhatsApp Flows.", "lista da tela principal de Campanhas de múltiplos passos.")]},
    406: {"titulo": "Como disparar uma campanha de múltiplos passos a partir de um webhook",
          "html": [('target="_blank">WhatsApp Flows</a>', 'target="_blank">Campanhas de múltiplos passos</a> (antigo WhatsApp Flows)'),
                   ("O webhook de flows serve", "O webhook de campanhas de múltiplos passos serve"),
                   ("Conta com a funcionalidade WhatsApp Flows habilitada.", "Conta com a funcionalidade Campanhas de múltiplos passos habilitada."),
                   ("Configurar um fluxo de disparo de templates de Whatsapp", "Configurar uma campanha de múltiplos passos com templates de WhatsApp"),
                   ("Feature WhatsApp Flows desligada", "Funcionalidade Campanhas de múltiplos passos desligada")]},
    412: {"titulo": "Como receber um novo contato via webhook e incluí-lo em uma campanha de múltiplos passos",
          "html": [("O Webhook de WhatsApp Flows permite", "O webhook de Campanhas de múltiplos passos (antigo WhatsApp Flows) permite"),
                   ("inscrito em um fluxo de WhatsApp.", "inscrito em uma campanha de múltiplos passos."),
                   ("1. Crie e configure o WhatsApp Flow", "1. Crie e configure a campanha de múltiplos passos"),
                   ("Sua conta possui a funcionalidade <b>WhatsApp Flows</b> habilitada;", "Sua conta possui a funcionalidade <b>Campanhas de múltiplos passos</b> habilitada;"),
                   ("clique em <b>WhatsApp Flows</b>.", "clique em <b>Campanhas de múltiplos passos</b>."),
                   ("Como criar fluxos de disparos via Whatsapp na Acme", T382),
                   ("Inscrição no WhatsApp Flow", "Inscrição na campanha de múltiplos passos"),
                   ("WhatsApp Flows não habilitado", "Campanhas de múltiplos passos não habilitada"),
                   ("Acesse o WhatsApp Flow e confirme se ele está ativo", "Acesse a campanha de múltiplos passos e confirme se ela está ativa"),
                   ("O WhatsApp Flow foi criado;", "A campanha de múltiplos passos foi criada;"),
                   ("diretamente para um WhatsApp Flow da Acme", "diretamente para uma campanha de múltiplos passos da Acme")]},
}

RE_LINK_CENTRAL = re.compile(r'href="(https?://help\.(?:acme|marcaantiga)\.com\.br/article/(\d+)[^"]*)"', re.I)


def texto(h):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def trecho(h, padrao, n=90):
    t = texto(h)
    m = re.search(padrao, t, re.I)
    return t[max(0, m.start() - n // 2): m.end() + n // 2] if m else ""


def em_texto(html_, fn):
    """Aplica fn só nos nós de texto (fora das tags)."""
    partes = re.split(r"(<[^>]+>)", html_)
    return "".join(p if p.startswith("<") else fn(p) for p in partes)


def carregar():
    d2 = json.load(open(os.path.join(RAIZ, "saida", "fase2", "artigos.json"), encoding="utf-8"))
    exp = {a["numero"]: a for a in json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))["artigos"]}
    mapa = {int(r["numero"]): r for r in csv.DictReader(open(os.path.join(RAIZ, "saida", "fase1", "mapa_categorias.csv"), encoding="utf-8-sig"))}
    links = list(csv.DictReader(open(os.path.join(RAIZ, "saida", "fase3", "links.csv"), encoding="utf-8-sig")))
    return d2, exp, mapa, links


def destino_link(num, exp, mapa):
    """URL canônica para um link interno, ou (None, motivo)."""
    if num not in exp:
        return None, "artigo não existe mais no Help Scout"
    m = mapa.get(num)
    if m and m["acao"] == "fundir":
        alvo = int(re.search(r"Fundir em (\d+)", m["observacao"]).group(1))
        return exp[alvo]["url_publica"], f"artigo {num} será fundido no {alvo}"
    if m and m["acao"] == "arquivar":
        return None, f"artigo {num} vai para arquivo ({exp[num]['status']})"
    return exp[num]["url_publica"], ""


def corrigir(art, exp, mapa):
    """Correções seguras. Devolve (html, titulo, lista de (problema, antes, depois, severidade, fonte))."""
    h, titulo, feitas = art["html"], art["titulo"], []
    n = art["numero"]

    # 1. Links para a central (domínio antigo, slug antigo ou artigo fundido)
    def troca_link(m):
        url, num = m.group(1), int(m.group(2))
        novo, motivo = destino_link(num, exp, mapa)
        if novo and novo != url:
            prob = ("Link para a central antiga (help.marcaantiga.com.br)" if "marcaantiga" in url
                    else ("Link para artigo que será fundido" if motivo else "Link interno com endereço antigo (slug mudou)"))
            feitas.append((prob, url, novo, "média" if "marcaantiga" in url or motivo else "baixa",
                           "não se aplica (link interno)"))
            return f'href="{novo}"'
        return m.group(0)
    h = RE_LINK_CENTRAL.sub(troca_link, h)

    # 2. Domínios antigos da MarcaAntiga em links (app. e site)
    def troca_dom(m):
        url = m.group(1)
        novo = re.sub(r"//(app\.)?marcaantiga\.com\.br", lambda x: "//" + (x.group(1) or "") + "exemplo.com.br", url)
        feitas.append(("Link com domínio antigo da MarcaAntiga", url, novo, "média", "CLAUDE.md: MarcaAntiga → Acme"))
        return f'href="{novo}"'
    h = re.sub(r'href="(https?://(?:app\.)?marcaantiga\.com\.br[^"]*)"', troca_dom, h)

    # 3. "MarcaAntiga" no texto (exceto contexto histórico e endereços de e-mail de exemplo)
    if n not in HISTORICO:
        def troca_txt(t):
            def r(m):
                if m.group(0).startswith("@"):
                    return m.group(0)
                feitas.append(("Nome antigo 'MarcaAntiga' no texto", m.group(0), m.group(0).replace("MarcaAntiga", "Acme").replace("marcaantiga", "acme"),
                               "média", "CLAUDE.md: MarcaAntiga → Acme"))
                return m.group(0).replace("MarcaAntiga", "Acme").replace("marcaantiga", "acme")
            return re.sub(r"@?(?:https?://)?(?:app\.)?\b[Nn]eurologic(?:\.com\.br)?", r, t)
        h = em_texto(h, troca_txt)

    # 4. Renomeação aprovada: WhatsApp Flows -> Campanhas de múltiplos passos
    if n in FLOWS:
        for antes, depois in FLOWS[n]["html"]:
            if antes not in h:
                raise SystemExit(f"[{n}] trecho não encontrado para renomear: {antes}")
            h = h.replace(antes, depois)
            limpa = lambda s: texto(re.sub(r"^[^<>]*>", "", s))  # tira pedaço de tag no começo do trecho
            feitas.append(("Nome antigo 'WhatsApp Flows'", limpa(antes), limpa(depois), "média", B_SPRINTS))
        if "titulo" in FLOWS[n]:
            feitas.append(("Nome antigo 'WhatsApp Flows' no título", titulo, FLOWS[n]["titulo"], "média", B_SPRINTS))
            titulo = FLOWS[n]["titulo"]
    return h, titulo, feitas


def detectar(art, exp, mapa, links_por_art):
    """Problemas que ficam para revisão humana."""
    n, h, out = art["numero"], art["html"], []
    # Imagens temporárias do Google Docs
    lh7 = re.findall(r'<img[^>]+src="(https://lh7-rt\.googleusercontent\.com[^"]+)"', h)
    if lh7:
        quebradas = sum(1 for u in lh7 if links_por_art.get(u, "").startswith("4"))
        out.append(("Imagem temporária do Google Docs (lh7-rt.googleusercontent.com)" + (f": {quebradas} de {len(lh7)} já quebrada(s) (404)" if quebradas else ""),
                    lh7[0][:90], "Subir a imagem de novo (HubSpot ou Help Scout) ou refazer o print.", "não se aplica", "alta" if quebradas else "média"))
    # Links internos que não têm destino
    for m in RE_LINK_CENTRAL.finditer(h):
        novo, motivo = destino_link(int(m.group(2)), exp, mapa)
        if novo is None:
            out.append((f"Link para artigo que não vai existir ({motivo})", m.group(1), "Apontar para outro artigo ou retirar o link.", "não se aplica", "alta"))
    for u in re.findall(r'href="(https?://help\.acme\.com\.br/(?:category|collection)/[^"]+)"', h):
        out.append(("Link para categoria/coleção da central antiga (a estrutura mudou na Fase 1)", u, "Apontar para a categoria nova depois da importação.", "não se aplica", "média"))
    # Links externos quebrados e localhost
    for u in re.findall(r'href="([^"]+)"', h):
        u2 = u.replace("&amp;", "&")
        st = links_por_art.get(u2, "")
        if "localhost" in u2:
            out.append(("Link para localhost (endereço de desenvolvimento, não funciona para o cliente)", u2, "Trocar por um exemplo genérico (ex.: https://www.seusite.com.br) ou retirar.", "não se aplica", "alta"))
        elif st and not st.startswith(("2", "3")) and "help.exemplo.com.br" not in u2 and "inválido" not in st:
            out.append((f"Link externo quebrado ({st})", u2, "Atualizar para a página atual ou retirar.", "não se aplica", "média"))
    # E-mail de exemplo com domínio antigo
    if re.search(r"@marcaantiga\.com\.br", h) and n not in HISTORICO:
        out.append(("Exemplo de código com e-mail @marcaantiga.com.br (nome de pessoa)", trecho(h, r"\S*@marcaantiga\.com\.br"),
                    "Trocar por e-mail genérico de exemplo (ex.: nome@empresa.com.br).", "CLAUDE.md: MarcaAntiga → Acme", "baixa"))
    # Contato de pessoa
    if n in CONTATO_PESSOA:
        out.append(("Contato pessoal de colaborador no artigo (" + CONTATO_PESSOA[n] + ")", trecho(h, r"[\w.]+@acme\.com\.br"),
                    "Trocar por canal fixo da equipe (suporte, comercial ou formulário), que não muda quando a pessoa sai.", "não se aplica", "média"))
    # Agente -> atendente
    if n in AGENTE_HUMANO:
        out.append((f"Usa 'agente' para a pessoa que atende ({AGENTE_HUMANO[n]} ocorrência(s)); o produto renomeou para 'atendente'",
                    trecho(h, r"\bagentes?\b"), "Trocar 'agente' por 'atendente' quando for a pessoa (não o Agente de IA). Conferir nomes de menus e perfis na plataforma.",
                    B_ATENDENTES, "média"))
    # Menu de Campanhas de múltiplos passos
    if n in (341, 382, 412):
        out.append(("Caminho de menu de WhatsApp Flows: o recurso ganhou menu novo em set/2026", trecho(h, r"Campanhas de múltiplos passos"),
                    "Conferir na plataforma o caminho atual do menu e o nome do botão ('+ Criar Fluxo').", B_SPRINTS, "média"))
    # Antigo e muito visto
    ult = (art["ultima_publicacao"] or "")[:10]
    if ult and ult < LIMITE_ANTIGO:
        sev = "alta" if (art["visualizacoes"] or 0) >= MUITAS_VIEWS else "média"
        out.append((f"Sem republicação há mais de 18 meses (última em {ult}, {art['visualizacoes']} views)", "",
                    "Revisar telas e passo a passo com o time; refazer prints se a interface mudou.", "não se aplica", sev))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teste", nargs="+", type=int)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args()
    d2, exp, mapa, links = carregar()
    links_por_art = {l["url"]: l["status"] for l in links}
    arts = {x["numero"]: x for x in d2["artigos"]}

    if a.teste:
        pasta = os.path.join(RAIZ, "saida", "fase3", "teste")
        os.makedirs(pasta, exist_ok=True)
        for n in a.teste:
            art = arts[n]
            h, t, feitas = corrigir(art, exp, mapa)
            open(os.path.join(pasta, f"{n}_antes.html"), "w", encoding="utf-8").write(art["html"])
            open(os.path.join(pasta, f"{n}_depois.html"), "w", encoding="utf-8").write(h)
            quebra = lambda s: re.sub(r"(<(?:p|h[1-6]|div|ul|ol|li|table|tr)[\s>])", r"\n\1", s).splitlines()
            diff = list(difflib.unified_diff(quebra(art["html"]), quebra(h), "antes", "depois", lineterm="", n=0))
            open(os.path.join(pasta, f"{n}_diff.txt"), "w", encoding="utf-8").write("\n".join(diff))
            print(f"\n### {n} {art['titulo']}" + (f"\n    título novo: {t}" if t != art["titulo"] else ""))
            for p, antes, depois, sev, fonte in feitas:
                print(f"  - {p}\n      antes:  {antes[:110]}\n      depois: {depois[:110]}")
        return

    linhas, novos = [], []
    for n, art in arts.items():
        h, t, feitas = corrigir(art, exp, mapa)
        for p, antes, depois, sev, fonte in feitas:
            linhas.append([n, art["url_publica"], art["titulo"], p, antes, depois, fonte, sev, "automatica",
                           "aplicada" if a.aplicar else "pendente"])
        for p, antes, sug, fonte, sev in detectar(art, exp, mapa, links_por_art):
            linhas.append([n, art["url_publica"], art["titulo"], p, antes, sug, fonte, sev, "manual", "pendente"])
        if a.aplicar:
            c = copy.deepcopy(art)
            c["html"], c["titulo"] = h, t
            novos.append(c)
    for n, p, antes, sug, fonte, sev in ACHADOS_BRAIN:
        art = arts[n]
        if antes and texto(antes)[:40] not in texto(art["html"]) and "|" not in antes and "..." not in antes:
            print(f"aviso: trecho do achado não encontrado no artigo {n}: {antes[:60]}")
        linhas.append([n, art["url_publica"], art["titulo"], p, antes, sug, fonte, sev, "manual", "pendente"])

    vistos, unicas = set(), []
    for r in linhas:  # mesma ocorrência repetida no artigo vira uma linha só
        k = (r[0], r[3], r[4])
        if k not in vistos:
            vistos.add(k)
            unicas.append(r)
    linhas = unicas
    ordem = {"alta": 0, "média": 1, "baixa": 2}
    linhas.sort(key=lambda r: (ordem[r[7]], r[8] != "manual", r[0]))
    os.makedirs(os.path.join(RAIZ, "saida", "fase3"), exist_ok=True)
    with open(os.path.join(RAIZ, "saida", "fase3", "relatorio_defasados.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["numero", "url", "titulo", "problema", "trecho_atual", "correcao_sugerida", "fonte_no_brain",
                    "severidade", "tipo_correcao", "status_correcao"])
        w.writerows(linhas)
    if a.aplicar:
        json.dump({"origem": "saida/fase2/artigos.json + correções automáticas da Fase 3", "total": len(novos), "artigos": novos},
                  open(os.path.join(RAIZ, "saida", "fase3", "artigos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    from collections import Counter
    c = Counter((r[7], r[8]) for r in linhas)
    print(f"{len(linhas)} linhas no relatório; artigos com algum achado: {len({r[0] for r in linhas})}")
    for sev in ("alta", "média", "baixa"):
        print(f"  {sev}: {c[(sev, 'manual')]} manuais, {c[(sev, 'automatica')]} automáticas")


if __name__ == "__main__":
    main()
