"""
Fase 4: rascunhos dos artigos novos de prioridade alta (gaps aprovados em 2026-11-13).

Regras: só fatos do Brain (fonte registrada em cada artigo); onde o Brain não cobre, marcador
[VERIFICAR COM O TIME: ...]; onde precisa de imagem, [PRINT: ...]. Mesmo padrão da Fase 2
(H2/H3 com id e índice "Neste artigo"), aplicado com scripts/fase2_titulos_indice.py.

Uso: python scripts/fase4_rascunhos.py  ->  saida/fase4/novos.json
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import fase2_titulos_indice as f2  # noqa: E402

EXP = {a["numero"]: a for a in json.load(open(os.path.join(RAIZ, "dados", "export", "artigos.json"), encoding="utf-8"))["artigos"]}


def link(n, texto):
    return f'<a href="{EXP[n]["url_publica"]}">{texto}</a>'


def verificar(t):
    return f"<p><strong>[VERIFICAR COM O TIME: {t}]</strong></p>"


def prt(t):
    return f"<p><strong>[PRINT: {t}]</strong></p>"


SUPORTE = "<p>Ficou com alguma dúvida? Fale com o nosso time de suporte pelo chat dentro da plataforma.</p>"

ARTIGOS = []

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="diferenca-entre-chatbot-do-site-live-chat-agente-de-ia-e-whatsapp-suite",
    titulo="Qual a diferença entre chatbot do site, Live Chat, Agente de IA e WhatsApp Suite?",
    categoria="Conta e planos", subcategoria="Conheça a Acme",
    meta="Entenda o que faz cada produto da Acme: Website Suite, Live Chat, IA do site, WhatsApp Suite e ShopBot, e qual deles atende a sua necessidade.",
    html=f"""<p>A Acme tem três produtos: <strong>Website Suite</strong>, <strong>WhatsApp Suite</strong> e <strong>ShopBot</strong>. Eles usam palavras parecidas (fluxo, agente, IA), mas fazem coisas diferentes e são contratados separadamente. Este artigo mostra o que cada um faz, para você saber qual está usando e qual atende a sua necessidade.</p>
<h2>Website Suite: o chat do seu site</h2>
<p>O Website Suite coloca um chat no seu site para conversar com o visitante e transformar a visita em lead. Ele reúne três recursos:</p>
<ul><li><strong>Chatbot (fluxo de perguntas):</strong> conduz o visitante por um roteiro de perguntas que você monta, qualifica e envia o lead para o seu e-mail, CRM ou WhatsApp.</li>
<li><strong>Acme AI (IA do site):</strong> responde às dúvidas do visitante no chat com base no conhecimento que você cadastra.</li>
<li><strong>Live Chat:</strong> atendimento humano em tempo real no site, feito pela sua equipe.</li></ul>
<p>O Website Suite é cobrado por faixa de acessos do site e tem os planos Starter, Pro e Full, além do plano gratuito. Saiba mais em {link(67, "Conheça nossos planos")}.</p>
{verificar("confirmar se o Live Chat continua disponível só no plano Full antes de citar o plano neste artigo")}
<h2>WhatsApp Suite: atendimento e IA no WhatsApp</h2>
<p>O WhatsApp Suite funciona no número de WhatsApp da sua empresa, pela API oficial do WhatsApp. Ele reúne:</p>
<ul><li><strong>Plataforma de atendimento:</strong> sua equipe atende as conversas do WhatsApp em uma caixa de entrada compartilhada, que também pode receber mensagens de páginas do Facebook (Messenger) e de e-mail.</li>
<li><strong>Fluxo de qualificação:</strong> o roteiro de perguntas que o agente faz ao lead.</li>
<li><strong>Agente de IA:</strong> atende, responde dúvidas e qualifica o lead no WhatsApp, inclusive fora do horário comercial, e passa a conversa para um atendente quando necessário.</li>
<li><strong>Disparos:</strong> campanhas de mensagens, campanhas de múltiplos passos e follow-up automático.</li></ul>
<p>O WhatsApp Suite é cobrado por contatos atendidos no mês. Veja {link(330, "Acme WhatsApp Suite")}.</p>
<h2>ShopBot: IA para e-commerce</h2>
<p>O ShopBot é a IA da Acme para lojas virtuais. Ele se conecta à sua plataforma de e-commerce, conhece o catálogo de produtos e responde às dúvidas do cliente sem tirar ele do site. Veja {link(285, "Como configurar o agente de IA para Shopbot")}.</p>
<h2>A IA do site é a mesma do WhatsApp?</h2>
<p>Não. São módulos diferentes, configurados separadamente:</p>
<ul><li><strong>No site</strong>, a Acme AI responde quando o visitante pergunta.</li>
<li><strong>No WhatsApp</strong>, o agente de IA conduz a conversa: faz as perguntas de qualificação, responde dúvidas e encaminha o lead.</li></ul>
<p>Por isso, configurar a IA no Website Suite não coloca uma IA no seu WhatsApp, e vice-versa. O agente de IA do WhatsApp Suite funciona apenas no WhatsApp.</p>
<h2>Os planos se somam?</h2>
<p>Cada produto tem a sua própria contratação e a sua própria forma de cobrança. Ter o Website Suite não inclui o WhatsApp Suite, e o contrário também vale. O teste grátis de 14 dias é do Website Suite; o WhatsApp Suite não tem teste grátis.</p>
<h2>Qual produto atende a minha necessidade?</h2>
<ul><li><strong>Quero captar e qualificar quem visita o meu site:</strong> Website Suite.</li>
<li><strong>Quero que uma pessoa da minha equipe converse ao vivo com quem está no site:</strong> Live Chat, do Website Suite.</li>
<li><strong>Quero atender, qualificar e acompanhar os leads que chegam pelo WhatsApp, com IA e com a minha equipe:</strong> WhatsApp Suite.</li>
<li><strong>Tenho uma loja virtual e quero uma IA que conheça os meus produtos:</strong> ShopBot.</li></ul>
<p>Na dúvida, fale com o nosso time comercial: ajudamos você a escolher.</p>
{SUPORTE}""",
    fontes=["wiki/voz-do-cliente/confusao-entre-os-modulos.md (candidato, 2026-10-02): IA do site e do WhatsApp são módulos diferentes; no chat a IA é passiva, no WhatsApp ela conduz; contratações separadas",
            "d-2026-10-31-decisoes-antigas-do-brain: Live Chat é parte do Website (-018); agente de IA roda só no WhatsApp, atendimento humano conecta Instagram e Facebook (-015)",
            "wiki/empresa/produtos/whatsapp-suite.md (vigente, 2026-10-05): módulos, API oficial, follow-up",
            "wiki/empresa/o-que-as-sprints-respondem.md: canais WhatsApp, Messenger e e-mail; Campanhas de múltiplos passos",
            "precos-e-planos (canon, 2026-11-09): Website por acessos (Starter, Pro, Full, Free); WhatsApp por contatos únicos no mês",
            "d-2026-09-30-produto-e-estrategia: teste grátis só no ShopBot e no Website",
            "foco-de-produto (canon, 2026-10-31)"],
    pendencias=["Live Chat só no plano Full: 3 itens candidatos concordam, falta confirmação oficial",
                "O artigo 330 (linkado) está defasado e precisa ser reescrito (Fase 3)",
                "ShopBot: o Brain registra teste grátis também no ShopBot; confirmar antes de citar"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="como-funciona-a-implantacao-do-whatsapp-suite",
    titulo="Como funciona a implantação do WhatsApp Suite",
    categoria="WhatsApp Suite", subcategoria="Primeiros passos",
    meta="Veja as etapas da implantação do WhatsApp Suite, o prazo de referência e o que você precisa separar para o seu agente de IA entrar no ar.",
    html=f"""<p>Depois que você contrata o WhatsApp Suite, a Acme monta o seu agente de IA com você. Este artigo mostra as etapas da implantação, o prazo de referência e o que você precisa separar para o agente entrar no ar.</p>
<h2>Visão geral</h2>
<p>A implantação é feita em conjunto: o nosso time configura o agente a partir das informações da sua empresa, você testa e aprova, e seguimos ajustando nas primeiras semanas de uso. O prazo de referência para o agente entrar no ar é de <strong>15 a 45 dias</strong>, e depende principalmente da rapidez com que as informações e os acessos são enviados.</p>
{verificar("confirmar com o CS os nomes oficiais e a ordem das etapas abaixo; o Brain registra a implantação em quatro etapas pela descrição do time comercial")}
<h2>Etapa 1: diagnóstico da operação</h2>
<p>Em uma reunião inicial, entendemos como a sua empresa atende hoje: de onde vêm os leads, qual é o perfil de cliente ideal, que perguntas qualificam um lead e para quem cada conversa deve ir.</p>
<h2>Etapa 2: base de conhecimento e fluxo do agente</h2>
<p>Com essas informações, montamos a base de conhecimento (o que o agente sabe sobre a sua empresa) e o fluxo do agente (o roteiro de perguntas de qualificação). Veja {link(220, "Aprenda como produzir um conteúdo de IA")} e o artigo sobre base de conhecimento do agente.</p>
<h2>Etapa 3: teste</h2>
<p>Antes de o agente atender os seus leads, você testa as respostas e o roteiro. Não é preciso conectar o número para testar: a pré-visualização mostra como o agente responde.</p>
<h2>Etapa 4: ajustes e acompanhamento</h2>
<p>Com o agente no ar, acompanhamos as primeiras conversas e ajustamos a base de conhecimento e o roteiro a partir das perguntas que ele não respondeu bem. Você também tem autonomia para fazer ajustes, como incluir um novo setor no atendimento.</p>
<h2>O que você precisa separar</h2>
<ul><li><strong>O número de WhatsApp</strong> que será usado no atendimento. Veja {link(376, "Modelo Coexistence: limitações e pontos de atenção")}.</li>
<li><strong>Acesso ao portfólio empresarial da Meta</strong> da sua empresa. Veja {link(340, "Como adicionar parceiro a um portfólio empresarial na Meta")}.</li>
<li><strong>Materiais sobre a sua empresa:</strong> perguntas frequentes, produtos e serviços, preços que podem ser informados, horários e regras de atendimento.</li>
<li><strong>Quem vai atender:</strong> os atendentes e times que receberão as conversas. Veja {link(319, "Como cadastrar atendentes na Acme WhatsApp Suite")}.</li></ul>
<h2>Enquanto a implantação acontece</h2>
<p>Aproveite para conhecer os conceitos da plataforma na trilha de primeiros passos, começando por {link(414, "Atendentes: quem pode ver e responder as conversas")}.</p>
{SUPORTE}""",
    fontes=["d-2026-11-05-reuniao-de-lideres e precos-e-planos (canon, 2026-11-09): prazo de 15 a 45 dias",
            "d-2026-10-31-decisoes-antigas-do-brain (-008): diferencial 'montamos pra você'",
            "itens k-20260225-mx7330076-011, k-20260226-mx7357902-014, k-20260924-fechamento-001 (candidatos): implantação em quatro etapas (reunião/diagnóstico, base e configuração, teste, acompanhamento) e autonomia do cliente",
            "contar_padroes processo/jornada-de-onboarding-do-cliente (6 fontes de cliente)",
            "wiki/empresa/produtos/whatsapp-suite.md: para testar não é preciso vincular número; o preview na tela do script resolve"],
    pendencias=["Nomes e ordem oficiais das etapas (descrição vem de vendedores, itens candidatos)",
                "Linkar o novo artigo 'Como montar a base de conhecimento do agente de IA' depois da importação"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="como-montar-a-base-de-conhecimento-do-agente-de-ia",
    titulo="Como montar a base de conhecimento do agente de IA",
    categoria="WhatsApp Suite", subcategoria="Agente de IA",
    meta="Saiba o que colocar na base de conhecimento do agente de IA, como começar com as dúvidas mais frequentes e como manter as respostas atualizadas.",
    html=f"""<p>A base de conhecimento é tudo o que o agente de IA sabe sobre a sua empresa. É dela que saem as respostas que ele dá aos seus leads, por isso a qualidade do atendimento depende diretamente da qualidade da base. Este artigo mostra o que colocar, como começar e como manter a base atualizada.</p>
<h2>Por que a base é tão importante</h2>
<p>O agente responde só com o conhecimento que você cadastra. Se uma informação não está na base, ele não inventa: avisa que não tem a resposta e encaminha o lead. Se a informação está desatualizada, ele repete o dado antigo, como um telefone ou um endereço que mudou.</p>
<h2>O que colocar na base</h2>
<ul><li><strong>Perguntas frequentes:</strong> as dúvidas que a sua equipe mais responde no dia a dia.</li>
<li><strong>Produtos e serviços:</strong> o que você oferece, para quem e como funciona.</li>
<li><strong>Regras de atendimento:</strong> horários, regiões atendidas, prazos e formas de pagamento.</li>
<li><strong>Dados da empresa:</strong> nome, endereço, canais de contato e outras informações institucionais que o lead pode pedir.</li></ul>
{verificar("formatos aceitos na base (texto, documentos, links do site) e onde ela fica na tela atual")}
{prt("tela da base de conhecimento do agente de IA")}
<h2>Como começar</h2>
<p>Não existe um número mínimo de perguntas. Comece pelas dúvidas mais frequentes e amplie a base aos poucos, conforme o agente atende. Uma base pequena e correta funciona melhor do que uma base grande com informação desencontrada.</p>
<h2>Evite informação conflitante</h2>
<p>Quando algo muda, atualize ou remova o conteúdo antigo. Se a base tiver duas versões da mesma informação (por exemplo, um documento antigo e um novo com preços diferentes), o agente pode responder com a versão errada.</p>
<h2>Como manter a base atualizada</h2>
<ul><li>Revise a base sempre que mudar produto, preço, horário ou canal de contato.</li>
<li>Se o seu site mudou, confira se a base acompanhou a mudança.</li>
<li>Acompanhe as conversas e anote as perguntas que o agente não respondeu bem: elas mostram o que falta na base.</li></ul>
<p>Para ver as conversas do agente, consulte {link(283, "Como verificar o histórico de mensagens da IA")}.</p>
{SUPORTE}""",
    fontes=["contar_padroes processo/agente-de-ia-com-base-de-conhecimento (5 fontes) e feedback-produto/ia-depende-da-qualidade-da-base (5 fontes)",
            "item k-20260704-conv102686-003: base inicial com as dúvidas mais frequentes, sem número mínimo, pode crescer depois",
            "item k-20260608-fwuww3l394jt-006: FAQ defasado passava número antigo; revisar perguntas não respondidas e evitar conflito",
            "item k-20251002-fwgrpgbqxoc2-002: site mudou e a base não acompanhou",
            "item k-20260831-conv161911-002: sem a informação na base, o agente não inventa e devolve o lead",
            "d-2026-10-01-nome-do-menu-fluxo-do-agente: roteiro (fluxo) e base de conhecimento configuram o mesmo agente"],
    pendencias=["Formatos aceitos e caminho da tela da base", "Confirmar se o artigo 283 (histórico da IA) vale para o agente do WhatsApp ou só para a IA do site"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="configuracoes-do-agente-de-ia-do-whatsapp",
    titulo="Configurações do agente de IA do WhatsApp",
    categoria="WhatsApp Suite", subcategoria="Agente de IA",
    meta="Conheça as configurações do agente de IA do WhatsApp Suite: base de conhecimento, fluxo do agente, identificação como IA, horário e transbordo.",
    html=f"""<p>O agente de IA do WhatsApp Suite atende os seus leads no WhatsApp, faz as perguntas de qualificação e passa a conversa para a sua equipe quando necessário. Este artigo mostra onde ficam as configurações do agente e o que cada uma controla.</p>
<h2>Onde ficam as configurações</h2>
<p>A configuração do agente fica em duas áreas do menu:</p>
<ul><li><strong>Agentes de IA:</strong> onde fica a base de conhecimento, ou seja, o que o agente sabe sobre a sua empresa.</li>
<li><strong>Gerenciar Fluxos:</strong> onde fica o fluxo do agente, o roteiro de perguntas que ele faz ao lead.</li></ul>
<p>Contas novas do WhatsApp Suite já começam com um fluxo e um agente criados, prontos para você ajustar e vincular ao seu número.</p>
{prt("menu lateral com as áreas Agentes de IA e Gerenciar Fluxos")}
{verificar("nomes atuais dos itens do menu e das telas, depois do menu novo de set/2026")}
<h2>Base de conhecimento</h2>
<p>É o conteúdo que o agente usa para responder. Veja como montar no artigo sobre base de conhecimento do agente de IA.</p>
<h2>Fluxo do agente</h2>
<p>É o roteiro de perguntas de qualificação. Você pode ter mais de um roteiro no mesmo número e escolher qual usar de acordo com a mensagem inicial do lead. Veja {link(392, "Como personalizar o fluxo de conversa de acordo com a mensagem inicial")}.</p>
<h2>Identificação do agente como IA</h2>
<p>Você escolhe se o agente se apresenta como inteligência artificial. A configuração é sua: a Acme não define isso pela sua empresa.</p>
{verificar("onde fica essa opção na tela e como ela aparece para o lead")}
<h2>Horário de funcionamento</h2>
<p>O agente pode funcionar de acordo com o horário comercial da caixa de entrada, por exemplo, atendendo só fora do horário da equipe. Veja {link(389, "Como ativar ou desativar o agente de acordo com o horário comercial")}.</p>
<h2>Passagem para um atendente</h2>
<p>Quando o lead precisa falar com uma pessoa, o agente transfere a conversa para a sua equipe. Veja {link(390, "Como criar uma mensagem de transbordo para evitar perguntas repetidas da IA")}.</p>
<h2>Follow-up</h2>
<p>Se o lead para de responder, o follow-up envia mensagens automáticas em sequência. Veja {link(428, "Follow-up no WhatsApp: como configurar, ativar e acompanhar")}.</p>
<h2>O que o agente pode enviar</h2>
<p>Além de texto, o agente consegue enviar imagens, desde que o link da imagem seja público. O agente não envia vídeos.</p>
<h2>Testar antes de usar</h2>
<p>Você não precisa conectar o número para testar o agente: use a pré-visualização para ver como ele responde antes de colocá-lo no ar.</p>
{prt("pré-visualização do agente")}
{SUPORTE}""",
    fontes=["changelog 2026-08-03: telas próprias de Agente de IA e Scripts; 2026-09-03: conta WhatsApp nasce com fluxo e Agente prontos para vincular",
            "d-2026-10-01-nome-do-menu-fluxo-do-agente: 'Agentes de IA' (base de conhecimento) e 'Gerenciar Fluxos' (fluxo do agente, roteiro de perguntas)",
            "wiki/empresa/produtos/whatsapp-suite.md: identificação como IA é configurável e decisão do cliente (o time Luby, 2026-09-17); preview na tela do script; para testar não é preciso vincular número",
            "changelog 2026-03-26 (múltiplos scripts por número com seleção pela mensagem inicial) e 2026-04-13 (horário da caixa decide qual script)",
            "wiki/produto/melhorias.md: o agente envia imagem se o link for público, mas não vídeo (CTO, 2026-11-05)",
            "wiki/empresa/produtos/follow-up-de-whatsapp.md"],
    pendencias=["Nomes atuais do menu depois do menu novo (set/2026)", "Onde fica a opção de identificação como IA", "Prints de todas as telas"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="como-conectar-seu-numero-api-oficial-ou-coexistence",
    titulo="Como conectar seu número: API oficial ou Coexistence",
    categoria="WhatsApp Suite", subcategoria="Primeiros passos",
    meta="Entenda a diferença entre conectar o número pela API oficial ou pelo Coexistence e veja o passo a passo para conectar o WhatsApp à Acme.",
    html=f"""<p>O WhatsApp Suite funciona no número de WhatsApp da sua empresa, conectado pela <strong>API oficial do WhatsApp</strong>. Existem duas formas de fazer essa conexão, e a escolha muda a forma como a sua equipe usa o celular. Este artigo explica as duas e mostra como conectar.</p>
<h2>As duas formas de conexão</h2>
<h3>Coexistence</h3>
<p>Você conecta o número à Acme e <strong>continua usando o aplicativo WhatsApp Business no celular</strong>, no mesmo número. É a forma escolhida pela maioria dos clientes.</p>
<h3>API oficial (Plataforma)</h3>
<p>O número passa a funcionar só pela plataforma: <strong>você perde o acesso a esse número no aplicativo do celular</strong>, e todo o atendimento acontece na Acme.</p>
<p>Nas duas formas a conexão é feita pela API oficial do WhatsApp, seguindo as regras da Meta.</p>
<h2>Qual escolher</h2>
<ul><li><strong>Coexistence:</strong> para quem quer manter o app do WhatsApp Business no celular enquanto atende pela Acme.</li>
<li><strong>API oficial:</strong> para quem quer concentrar todo o atendimento na plataforma.</li></ul>
<p>Antes de escolher o Coexistence, leia {link(376, "Modelo Coexistence: limitações e pontos de atenção")}.</p>
{verificar("se a forma de conexão influencia o plano contratado (o Brain registra planos 'Plataforma' e 'Coexistência')")}
<h2>Antes de começar</h2>
<p>Você vai precisar de acesso de administrador ao portfólio empresarial da sua empresa na Meta. Veja {link(340, "Como adicionar parceiro a um portfólio empresarial na Meta e atribuir ativos de negócios")}.</p>
<h2>Como conectar</h2>
<p>Desde junho de 2026, é possível conectar o número como Coexistence direto na tela de configuração da conta de WhatsApp.</p>
{verificar("passo a passo atual na tela de configuração")}
{prt("tela de configuração da conta de WhatsApp com a opção de conexão")}
<p>Se preferir, assista ao vídeo do passo a passo em {link(423, "Como conectar seu número de WhatsApp à plataforma da Acme")}.</p>
<h2>Depois de conectar</h2>
<ul><li>Envie uma mensagem de teste para o número e veja se ela chega na caixa de entrada.</li>
<li>Cadastre os atendentes que vão responder. Veja {link(319, "Como cadastrar atendentes na Acme WhatsApp Suite")}.</li>
<li>Se o número desconectar no modo Coexistence, veja {link(387, "Como reconectar um número após desconexão no modo coexistence")}.</li></ul>
{SUPORTE}""",
    fontes=["wiki/empresa/produtos/whatsapp-suite.md: API oficial + Coexistence (d-2026-09-16); com API pura perde acesso ao celular, quase todos entram no Coexistence (fila do CMO, 2026-10-05); hoje só API oficial (CTO, 2026-10-05)",
            "changelog 2026-06-16: conectar conta de WhatsApp como Coexistence direto na tela de configuração",
            "precos-e-planos: conexões Plataforma e Coexistência",
            "contar_padroes processo/coexistencia-do-app-com-api-oficial (4 fontes de cliente)"],
    pendencias=["Passo a passo e prints da tela de configuração", "Relação entre forma de conexão e plano"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="como-funciona-a-cobranca-do-whatsapp-suite",
    titulo="Como funciona a cobrança do WhatsApp Suite: contatos, franquia e limite",
    categoria="Conta e planos", subcategoria="Planos e teste grátis",
    meta="Entenda como o WhatsApp Suite é cobrado: contatos únicos no mês, franquia de mensagens por contato e o que acontece ao passar do limite do plano.",
    html=f"""<p>O WhatsApp Suite é cobrado pela quantidade de contatos atendidos no mês. Este artigo explica como os contatos são contados, como funciona a franquia de mensagens e o que acontece quando a conta passa do limite do plano.</p>
{verificar("o CEO está refazendo os planos do WhatsApp Suite (registro de 2026-11-05). Revisar este artigo quando a tabela nova sair, antes de publicar")}
<h2>Contatos únicos no mês</h2>
<p>O plano é definido por uma faixa de <strong>contatos únicos no mês</strong>: cada pessoa com quem a sua conta conversa no mês conta uma vez, não importa quantas conversas ela tenha.</p>
<h2>Franquia de mensagens</h2>
<p>Cada plano inclui uma franquia de mensagens enviadas: <strong>8 mensagens por contato</strong> da faixa contratada. O saldo da franquia <strong>não acumula</strong>: ele zera a cada ciclo.</p>
<ul><li>As mensagens do follow-up consomem a franquia. Mensagens enviadas dentro da janela de 72 horas de um anúncio não consomem.</li>
<li>Envios que falham por limite de mensagens de marketing da Meta não consomem o plano.</li></ul>
<h2>O custo da Meta já está incluído</h2>
<p>A Meta cobra pelas mensagens enviadas no WhatsApp. Na Acme, esse custo já está incluído no plano: você não paga a Meta diretamente.</p>
<h2>O que acontece quando a conta passa do limite</h2>
<p>Quando a conta passa da faixa de contatos contratada:</p>
<ul><li><strong>O envio de mensagens é bloqueado:</strong> a conta continua recebendo mensagens, mas nem o agente de IA nem os atendentes conseguem responder.</li>
<li><strong>Os contatos excedentes são cobrados</strong> no mesmo ciclo, por contato.</li></ul>
<p>Para evitar o bloqueio, acompanhe o consumo e fale com o nosso time antes de atingir o limite para mudar de faixa.</p>
<h2>Como acompanhar o consumo</h2>
{verificar("onde fica a tela de acompanhamento de consumo e quais alertas o cliente recebe")}
{prt("tela de acompanhamento de consumo do plano")}
<h2>Planos</h2>
<p>O WhatsApp Suite tem os planos <strong>Starter</strong> e <strong>Pro</strong>, em faixas de contatos. Os planos têm permanência mínima de 3 meses. Para conhecer valores e escolher a faixa, fale com o nosso time comercial.</p>
<p>Para mudar de plano, veja {link(68, "Como alterar o plano?")}.</p>
{SUPORTE}""",
    fontes=["precos-e-planos (canon, 2026-11-09): contatos únicos no mês; 8 mensagens por contato; saldo zera a cada ciclo; Acme paga a mensagem da Meta, sem repasse; estouro bloqueia só o envio (conta segue recebendo); excedente cobrado no mesmo ciclo por contato; falha por limite de marketing da Meta não consome o plano; Starter e Pro; permanência mínima de 3 meses; a tabela vai mudar",
            "d-2026-11-05-reuniao-de-lideres e d-2026-11-05-segunda-rodada-de-lideres",
            "wiki/empresa/produtos/follow-up-de-whatsapp.md: follow-up consome franquia; dentro das 72 horas da janela de anúncio não consome",
            "linha do tempo do produto: Sprint 105 (2026-09-25) tela de acompanhamento de consumo e bloqueio de envios"],
    pendencias=["Revisar quando a tabela nova de planos sair (bloqueante para publicar)", "Tela de consumo e alertas",
                "Subcategoria 'Planos e teste grátis' hoje fala só do Website: considerar renomear para 'Planos'"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="o-que-acontece-quando-o-site-passa-do-limite-de-acessos",
    titulo="O que acontece quando o site passa do limite de acessos do plano",
    categoria="Conta e planos", subcategoria="Planos e teste grátis",
    meta="Entenda como funciona a faixa de acessos dos planos do Website Suite e o que acontece com o chat quando o site passa do limite contratado.",
    html=f"""<p>Os planos do Website Suite são contratados por faixa de acessos do site. Este artigo explica como a faixa funciona e o que acontece com o chat quando o site passa do limite contratado.</p>
<h2>Como a faixa de acessos funciona</h2>
<p>Ao contratar o Website Suite, você escolhe o plano (Starter, Pro ou Full) e a faixa de acessos mensais do seu site. As faixas começam em 1.000 acessos por mês.</p>
{verificar("como os acessos são contados (por exemplo, acessos únicos nas páginas onde o chat está instalado) antes de publicar")}
<h2>O que acontece ao passar do limite</h2>
<p>Quando o site passa da faixa de acessos contratada, <strong>o chat é bloqueado</strong> e deixa de aparecer para os visitantes. Se o chat sumiu do seu site, confira se a conta atingiu o limite de acessos.</p>
{verificar("avisos que o cliente recebe antes e no momento do bloqueio, e quando o chat volta (na virada do mês ou só com a troca de faixa)")}
<h2>Como acompanhar os acessos</h2>
{verificar("onde o cliente vê quantos acessos o site já teve no mês")}
{prt("tela com o consumo de acessos do plano")}
<h2>Como trocar de faixa ou de plano</h2>
<p>Se o seu site está crescendo, fale com o nosso time para mudar de faixa antes de atingir o limite. Veja {link(68, "Como alterar o plano?")} e {link(67, "Conheça nossos planos")}.</p>
<h2>O chat sumiu, mas o limite não foi atingido?</h2>
<p>Veja {link(41, "O que fazer quando meu assistente não está sendo exibido no site?")}.</p>
{SUPORTE}""",
    fontes=["d-2026-10-14-sete-decisoes-de-preco-e-cobranca: 'O produto Acme Website Suite é bloqueado'",
            "precos-e-planos (canon, 2026-11-09): estourar a faixa de acessos bloqueia o chat; não dizer que só notifica; Starter, Pro, Full; faixas a partir de 1k",
            "wiki/estrategia/historico-de-precificacao.md (candidato): faixa de acessos únicos mensais, só nas páginas com o chat"],
    pendencias=["Como os acessos são contados (só item candidato)", "Avisos e retorno do chat após o bloqueio", "Tela de consumo de acessos"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="o-que-fazer-quando-o-responsavel-pela-conta-sai-da-empresa",
    titulo="O que fazer quando o responsável pela conta sai da empresa",
    categoria="Conta e planos", subcategoria="Acesso, usuários e segurança",
    meta="Saiba como manter o acesso à Acme quando a pessoa ou a agência responsável pela conta sai, e o que conferir ao assumir a conta.",
    html=f"""<p>Quando sai da empresa a pessoa ou a agência que cuidava da Acme, é comum o novo responsável ficar sem login, sem saber o que estava configurado ou até sem saber que a ferramenta está contratada. Este artigo mostra como evitar isso e o que fazer ao assumir uma conta.</p>
<h2>Antes que alguém saia: evite a conta sem dono</h2>
<ul><li>Tenha sempre mais de uma pessoa da empresa com acesso à conta. Veja {link(99, "Como habilitar novos acessos")}.</li>
<li>Se uma agência opera a Acme para você, garanta que a conta esteja em nome da sua empresa e que alguém da equipe interna tenha acesso.</li>
<li>No WhatsApp Suite, mantenha o portfólio empresarial da Meta em nome da sua empresa, e não de um fornecedor. Veja {link(340, "Como adicionar parceiro a um portfólio empresarial na Meta")}.</li></ul>
<h2>O responsável já saiu e ninguém tem acesso</h2>
<p>Fale com o nosso time de suporte informando o nome da empresa e quem vai assumir a conta.</p>
{verificar("processo oficial de transferência de titularidade e quais dados ou comprovações o suporte pede")}
<h2>O que conferir ao assumir a conta</h2>
<ul><li><strong>Usuários e permissões:</strong> remova quem saiu e confira os perfis de quem ficou. No WhatsApp Suite, veja {link(362, "Perfil Administrador e Agente")}.</li>
<li><strong>Senha e segurança:</strong> veja {link(35, "Como alterar minha senha ou e-mail de acesso")} e {link(74, "Como habilitar a autenticação de dois fatores")}.</li>
<li><strong>Para onde vão os leads:</strong> confira os e-mails de recebimento. Veja {link(18, "Como alterar ou adicionar novos e-mails para recebimento dos leads")}.</li>
<li><strong>Integrações:</strong> veja se o CRM e as demais integrações continuam ativas. Veja {link(82, "Com quais plataformas consigo integrar a Acme?")}.</li>
<li><strong>Cobrança:</strong> confira os dados de pagamento e quem recebe as faturas. Veja {link(73, "Como acessar as informações de pagamento da minha conta?")}.</li></ul>
{SUPORTE}""",
    fontes=["wiki/voz-do-cliente/conta-orfa-por-troca-de-responsavel.md (candidato): sucessor sem login, sem conhecer a plataforma ou sem saber que está contratada; agência como ponto de falha",
            "contar_padroes risco/conta-orfa-por-troca-de-responsavel (9 fontes de cliente no Website, 3 verificadas)",
            "item k-20260612-mx9490621-021 (verificado): conta de negócios e acessos criados pelo fornecedor anterior"],
    pendencias=["Processo oficial de transferência de titularidade (o Brain não cobre)"],
))

# ------------------------------------------------------------------------------------------------
ARTIGOS.append(dict(
    slug="integracoes-eventos-e-relatorios-do-website-suite",
    titulo="Integrações, eventos e relatórios do Website Suite",
    categoria="Website Suite", subcategoria="Instalação no site",
    meta="Depois de instalar o chat, conecte o Website Suite ao seu CRM, envie conversões para Meta e GA4 e configure o recebimento e os relatórios de leads.",
    html=f"""<p>Depois de instalar o chat no seu site, o próximo passo é decidir para onde vão os leads e como medir os resultados. Integrações, eventos de marketing e relatórios funcionam do mesmo jeito em todos os produtos da Acme, por isso ficam em categorias compartilhadas da central. Este artigo reúne os links para você.</p>
<h2>Integrações com CRM e outras ferramentas</h2>
<ul><li>{link(82, "Com quais plataformas consigo integrar a Acme?")}</li>
<li>{link(20, "Como integrar a Acme ao RD Station Marketing")}</li>
<li>{link(76, "Como integrar a Acme ao HubSpot")}</li>
<li>{link(58, "Como configurar uma integração via webhook e JSON Web Tokens (JWT)")}</li>
<li>{link(24, "Como integrar suas plataformas com a Acme utilizando o Zapier")}</li></ul>
<h2>Eventos de marketing (Meta e GA4)</h2>
<ul><li>{link(363, "Como configurar o gerenciamento de disparo de eventos de marketing: Meta Ads")}</li>
<li>{link(375, "Como configurar o gerenciamento de disparo de eventos de marketing: GA4")}</li></ul>
<p>Os eventos enviados por blocos dentro do fluxo do chat ficam na subcategoria Eventos de conversão do Website Suite. Veja, por exemplo, {link(250, "Como configurar o bloco de envio de eventos GA/Meta Ads em seu fluxo")}.</p>
<h2>Recebimento e relatórios de leads</h2>
<ul><li>{link(18, "Como alterar ou adicionar novos e-mails para recebimento dos leads")}</li>
<li>{link(405, "Como configurar o envio automático de relatórios")}</li>
<li>{link(234, "Como exportar o relatório de leads")}</li></ul>
<h2>Conta e planos</h2>
<ul><li>{link(67, "Conheça nossos planos")}</li>
<li>{link(73, "Como acessar as informações de pagamento da minha conta?")}</li></ul>
{SUPORTE}""",
    fontes=["Fase 1 aprovada em 2026-11-13: categorias compartilhadas e artigos-índice por produto (decisão do Matheus: a tela de integrações com CRM é a mesma nos três produtos)"],
    pendencias=["Quando o HubSpot gerar as URLs das categorias compartilhadas, acrescentar links para as categorias"],
))


def main():
    novos = []
    for a in ARTIGOS:
        assert len(a["meta"]) <= 155, (a["slug"], len(a["meta"]))
        html, info = f2.processar(a["html"].replace("\n", ""), len(f2.texto(a["html"])))
        novos.append({
            "url": f"https://help.exemplo.com.br/article/novo-{a['slug']}",
            "titulo": a["titulo"], "slug": a["slug"],
            "categoria_nova": a["categoria"], "subcategoria_nova": a["subcategoria"],
            "meta_description": a["meta"], "html": html, "status": "rascunho-novo",
            "fontes_brain": a["fontes"], "pendencias": a["pendencias"],
            "qtd_print": html.count("[PRINT:"), "qtd_verificar": html.count("[VERIFICAR COM O TIME:"),
            "indice_criado": info["indice_criado"],
        })
    os.makedirs(os.path.join(RAIZ, "saida", "fase4"), exist_ok=True)
    json.dump({"origem": "gaps de prioridade alta aprovados em 2026-11-13", "total": len(novos), "artigos": novos},
              open(os.path.join(RAIZ, "saida", "fase4", "novos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # Pré-visualização simples para leitura (sem o tema visual, que fica para o fim)
    import html as H
    partes = ['<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
              '<title>Rascunhos da Fase 4</title><style>body{font-family:system-ui,sans-serif;max-width:760px;margin:0 auto;padding:24px 16px;'
              'line-height:1.6;color:#1a1a1a;background:#fcfcfc}article{border-top:2px solid #ddd;margin-top:48px;padding-top:8px}'
              '.meta{font-size:13px;color:#666}.neste-artigo{background:#f2f5fb;border-radius:12px;padding:4px 16px;margin:16px 0}'
              'strong{font-weight:700}</style></head><body><h1>Rascunhos da Fase 4</h1>']
    for n in novos:
        partes.append(f'<article><p class="meta">{H.escape(n["categoria_nova"])} › {H.escape(n["subcategoria_nova"])}<br>'
                      f'Meta description: {H.escape(n["meta_description"])}</p><h1>{H.escape(n["titulo"])}</h1>{n["html"]}'
                      f'<p class="meta"><b>Fontes no Brain:</b><br>' + "<br>".join(H.escape(x) for x in n["fontes_brain"]) +
                      '<br><b>Pendências:</b><br>' + "<br>".join(H.escape(x) for x in n["pendencias"]) + '</p></article>')
    partes.append("</body></html>")
    open(os.path.join(RAIZ, "saida", "fase4", "novos_previa.html"), "w", encoding="utf-8").write("".join(partes))
    for n in novos:
        palavras = len(f2.texto(n["html"]).split())
        print(f"- {n['titulo']} | {n['categoria_nova']} > {n['subcategoria_nova']} | {palavras} palavras | "
              f"índice: {'sim' if n['indice_criado'] else 'não'} | PRINT {n['qtd_print']} | VERIFICAR {n['qtd_verificar']}")


if __name__ == "__main__":
    main()
