"""Gera saida/prints_novos/previa_lote2.html (imagens embutidas) para aprovar a segunda leva antes de subir."""
import base64
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(RAIZ, "saida", "prints_novos")


def b64(nome):
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(P, nome), "rb").read()).decode()


def fig(nome, legenda):
    return f'<figure><img src="{b64(nome)}" alt="{legenda}"><figcaption>{legenda}</figcaption></figure>'


MENU = ('<p class="texto"><del>vá até a aba Agentes AI (no menu superior) e clique no botão + Criar novo agente</del><br>'
        '<ins>clique em Agentes de IA, no menu lateral, e depois no botão + Criar novo</ins></p>')
RETIRADA = '<div class="retirada">Imagem quebrada retirada: a tela mostra a lista de plataformas, que só aparece num agente sem loja integrada. Para fotografar, seria preciso criar um agente.</div>'

ARTIGOS = [
    ("272, 274, 275, 277, 278 · Tray, VTEX, Loja Integrada, Wbuy, Bagy", "1 imagem quebrada em cada → mesmo print do piloto (273)",
     MENU + fig("agentes-criar-novo.png", "Passo 1 (mesmo print já publicado no 273)")),
    ("271 · WooCommerce", "2 imagens quebradas → 2 prints",
     MENU + fig("agentes-criar-novo.png", "Passo 1") + fig("agente-etapa1-ecommerce.png", "Passo 2: identificador, Para e-commerce, mensagem padrão, Salvar e Avançar")),
    ("280 · Shopify", "2 imagens quebradas → 1 print e 1 retirada",
     MENU + fig("agentes-criar-novo.png", "Passo 1") + RETIRADA),
    ("285 · Como configurar o agente de IA para Shopbot", "6 imagens quebradas → 5 prints e 1 retirada",
     '<p class="texto"><del>Acesse a aba “Agentes AI” no menu superior e clique em “+ Criar novo Agente”.</del><br>'
     '<ins>Acesse “Agentes de IA” no menu lateral e clique em “+ Criar novo”.</ins></p>'
     + fig("agentes-criar-novo.png", "Etapa 1: criar agente") + fig("agente-etapa1-ecommerce.png", "Etapa 1: configurar")
     + RETIRADA + fig("agente-etapa-conteudo.png", "Etapa 3: Adicionar conteúdo")
     + fig("agente-etapa-testar.png", "Etapa 4: Testar Agente") + fig("agente-etapa-fluxo.png", "Etapa 5: Adicione em um fluxo")),
    ("248 · Chamadas com AI", "2 imagens quebradas → 2 prints (fluxo de teste 191301)",
     fig("fluxo-ver-melhores-chamadas.png", "Qualifique seus Leads > Ver melhores chamadas")
     + '<p class="texto"><del>No vídeo abaixo, mostra como funciona essa configuração:</del><br><ins>Veja abaixo a janela de chamadas geradas por IA:</ins></p>'
     + fig("fluxo-chamadas-geradas-ia.png", "Janela Chamadas geradas por IA")),
    ("251 · Condicionais de Intenção Acme IA", "3 imagens quebradas → 3 prints (fluxo de teste 191301)",
     fig("fluxo-bloco-agente-ia.png", "Bloco de IA no fluxo") + fig("fluxo-condicional-intencao.png", "Condicional criada pela intenção")
     + fig("fluxo-analise-intencao.png", "Intenções disponíveis") + '<p class="nota">Texto mantido.</p>'),
]

css = """:root{--bg:#FCFCFC;--line:#E5E5E5;--ink:#090806;--text:#4E5A6E;--muted:#76797E;--blue:#367BF7;--blue-100:#EAF1FE;--red:#E5322D;--green:#00876A;--green-100:#E6FAF4}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:"Plus Jakarta Sans",-apple-system,"Segoe UI",sans-serif;line-height:1.6}
main{max-width:980px;margin:0 auto;padding:48px 16px 80px}.selo{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--blue)}
h1{margin:8px 0 12px;font-size:clamp(28px,4vw,40px);letter-spacing:-.03em;line-height:1.1;color:var(--ink)}h1 span{color:var(--muted)}
.intro{max-width:66ch;margin:0 0 32px}section{background:#fff;border:1px solid var(--line);border-radius:28px;padding:28px;margin-bottom:24px}
h2{margin:0 0 2px;font-size:20px;letter-spacing:-.02em;color:var(--ink)}.meta{font-size:14px;color:var(--muted);margin:0 0 16px}
.texto{font-size:15px}del{color:var(--red)}ins{color:var(--green);text-decoration:none;background:var(--green-100);border-radius:4px;padding:0 3px}
figure{margin:16px 0}img{display:block;max-width:100%;height:auto;border:1px solid var(--line);border-radius:14px}figcaption{font-size:13px;color:var(--muted);margin-top:6px}
.retirada{border:2px dashed #E3B4B2;border-radius:14px;padding:14px 16px;color:var(--red);font-size:14px;margin:16px 0}
.nota,.fora{font-size:14px;background:var(--blue-100);border-radius:14px;padding:12px 16px}"""

html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prints novos: lote 2</title><link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body><main>
<span class="selo">Prévia · nada foi publicado</span>
<h1>Prints novos em mais 10 artigos. <span>Antes e depois.</span></h1>
<p class="intro">Prints de 19/11/2026 na conta "Acme CS". Telas do agente: formulário de criação aberto e fechado sem salvar,
e as etapas do agente de teste "Teste Shopbot" só navegadas. Telas de fluxo: fluxo de teste 191301; o bloco de IA e a condicional
foram adicionados só para o print e descartados (o fluxo não foi salvo; conferi depois que ficou igual).</p>
{''.join(f'<section><h2>{t}</h2><p class="meta">{m}</p>{c}</section>' for t, m, c in ARTIGOS)}
<section><h2>Ficam de fora</h2><p class="fora"><b>239 (logotipo, Appsumo):</b> a opção "Minha Agência" não aparece no menu desta conta;
pode ter saído da plataforma ou existir só em contas Appsumo. Verificar com o time antes de mexer.<br>
<b>262 (Followise/Dealerspace):</b> as 2 imagens são telas do app da Followise, que não temos como acessar.</p></section>
</main></body></html>"""
open(os.path.join(P, "previa_lote2.html"), "w", encoding="utf-8").write(html)
print("ok", len(html))
