"""
Tradução da central (25/11/2026), teste em 3 artigos (58, 236 e 341) para inglês (EUA) e espanhol (América Latina).
Traduções feitas pelo Claude seguindo saida/traducao/regras.md. O HTML original é mantido: imagens, vídeos, links,
códigos e ids das âncoras ficam iguais; muda só o texto (inclusive o texto alternativo das imagens).
Saída: saida/traducao/teste/<slug>.<idioma>.json e saida/traducao/teste/comparacao.html (antes/depois).
"""
import html
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "saida", "traducao")
TESTE = os.path.join(PASTA, "teste")
os.makedirs(TESTE, exist_ok=True)
origem = {a["slug"].split("-")[0]: a for a in json.load(open(os.path.join(PASTA, "origem.json"), encoding="utf-8"))}

T = {}

# ---------- 58: webhook (os blocos de código ficam como estão) ----------
TROCAS_58 = {
    "en": [
        ("<strong>Neste artigo</strong>", "<strong>In this article</strong>"),
        (">Assista ao vídeo<", ">Watch the video<"),
        (">Exemplos de post utilizados no video<", ">POST examples used in the video<"),
        ("<p>Assista o video e saiba como criar e configurar uma integração via webhook:</p>",
         "<p>Watch the video (in Portuguese) to learn how to create and set up a webhook integration:</p>"),
        ("<strong>Quando os campos são mapeados:</strong>", "<strong>When the fields are mapped:</strong>"),
        ("<b>Quando os campos não são mapeados:</b>", "<b>When the fields are not mapped:</b>"),
        ("<p>Caso tenha dúvidas envie uma mensagem no chat dentro da plataforma.</p>",
         "<p>If you have any questions, send us a message in the chat inside the platform.</p>"),
        ("<p>Grande abraço!</p>", "<p>Best regards!</p>"),
    ],
    "es": [
        ("<strong>Neste artigo</strong>", "<strong>En este artículo</strong>"),
        (">Assista ao vídeo<", ">Mira el video<"),
        (">Exemplos de post utilizados no video<", ">Ejemplos de POST usados en el video<"),
        ("<p>Assista o video e saiba como criar e configurar uma integração via webhook:</p>",
         "<p>Mira el video (en portugués) y aprende a crear y configurar una integración vía webhook:</p>"),
        ("<strong>Quando os campos são mapeados:</strong>", "<strong>Cuando los campos están mapeados:</strong>"),
        ("<b>Quando os campos não são mapeados:</b>", "<b>Cuando los campos no están mapeados:</b>"),
        ("<p>Caso tenha dúvidas envie uma mensagem no chat dentro da plataforma.</p>",
         "<p>Si tienes dudas, envíanos un mensaje por el chat dentro de la plataforma.</p>"),
        ("<p>Grande abraço!</p>", "<p>¡Un saludo!</p>"),
    ],
}
for lg, trocas in TROCAS_58.items():
    corpo = origem["58"]["corpo"]
    for a, b in trocas:
        assert corpo.count(a) >= 1, (lg, a)
        corpo = corpo.replace(a, b)
    T[("58", lg)] = {
        "titulo": {"en": "How to set up a webhook integration and JSON Web Tokens (JWT)",
                   "es": "Cómo configurar una integración vía webhook y JSON Web Tokens (JWT)"}[lg],
        "meta": {"en": "Watch the video to learn how to create and set up a webhook integration in Acme.",
                 "es": "Mira el video y aprende a crear y configurar una integración vía webhook en Acme."}[lg],
        "corpo": corpo,
    }

# ---------- 236: idioma da plataforma ----------
IMG = "https://help.exemplo.com.br/hubfs/Knowledge%20Base%20Import/"
T[("236", "en")] = {
    "titulo": "How to change the platform language",
    "meta": "Learn how to change the language of your Acme account in My Account > Company Information.",
    "corpo": f"""<div class="neste-artigo">
 <p><strong>In this article</strong></p>
 <ul>
  <li><a href="#visao-geral">Overview</a></li>
  <li><a href="#passo-a-passo">Step by step</a></li>
 </ul>
</div>
<br>
<h2 id="visao-geral">Overview</h2>
<p>Hi! Want to change the language of your tool? </p>
<p>Here's how to do it, step by step! 😊</p>
<br>
<h2 id="passo-a-passo">Step by step</h2>
<p>To change the platform language, follow the steps below:</p>
<br>
<ol>
 <li>In the bottom-left corner of the screen, click the Acme icon and select "Minha Conta" (My Account):</li>
</ol>
<p><img src="{IMG}menu-minha-conta.png" alt="User menu in the bottom-left corner with the Minha Conta (My Account) option" style="max-width: 100%; "></p>
<ol start="2">
 <li>Then select "Informações da Empresa" (Company Information), choose the language you want in the "Idioma" (Language) field, and click "Salvar Alterações" (Save Changes).</li>
</ol>
<p><img src="{IMG}empresa-idioma.png" alt="Informações da Empresa (Company Information) tab with the Idioma (Language) field and the Salvar alterações (Save Changes) button" style="max-width: 100%; "></p>
<blockquote>
 <p>Available languages: Portuguese (Brazil), Portuguese (Portugal), English, and Spanish (scripts and chat prompts only).&nbsp;</p>
</blockquote>
<br>
<p>If you have any questions, contact our support team! </p>
<p>Best regards!</p>""",
}
T[("236", "es")] = {
    "titulo": "Cómo cambiar el idioma de la plataforma",
    "meta": "Aprende a cambiar el idioma de tu cuenta de Acme en Mi Cuenta > Información de la Empresa.",
    "corpo": f"""<div class="neste-artigo">
 <p><strong>En este artículo</strong></p>
 <ul>
  <li><a href="#visao-geral">Descripción general</a></li>
  <li><a href="#passo-a-passo">Paso a paso</a></li>
 </ul>
</div>
<br>
<h2 id="visao-geral">Descripción general</h2>
<p>¡Hola! ¿Quieres cambiar el idioma de tu herramienta? </p>
<p>¡Te muestro el paso a paso para hacerlo! 😊</p>
<br>
<h2 id="passo-a-passo">Paso a paso</h2>
<p>Para cambiar el idioma de la plataforma, sigue estos pasos:</p>
<br>
<ol>
 <li>En la esquina inferior izquierda de la pantalla, haz clic en el ícono de Acme y selecciona la opción "Minha Conta" (Mi Cuenta):</li>
</ol>
<p><img src="{IMG}menu-minha-conta.png" alt="Menú del usuario en la esquina inferior izquierda con la opción Minha Conta (Mi Cuenta)" style="max-width: 100%; "></p>
<ol start="2">
 <li>Luego, selecciona la opción "Informações da Empresa" (Información de la Empresa), elige el idioma que quieras en el campo "Idioma" y haz clic en "Salvar Alterações" (Guardar Cambios).</li>
</ol>
<p><img src="{IMG}empresa-idioma.png" alt="Pestaña Informações da Empresa (Información de la Empresa) con el campo Idioma y el botón Salvar alterações (Guardar Cambios)" style="max-width: 100%; "></p>
<blockquote>
 <p>Idiomas disponibles: portugués (Brasil), portugués (Portugal), inglés y español (solo para scripts y mensajes del chat).&nbsp;</p>
</blockquote>
<br>
<p>Si tienes alguna duda, ¡comunícate con nuestro equipo de soporte! </p>
<p>¡Saludos!</p>""",
}

# ---------- 341: disparo automático para novo lead do RD Station ----------
RD = IMG + "rd-341-"
VIDEO = """<div class="video video-youtube">
 <iframe src="https://www.youtube.com/embed/SKN3teUoxaw?si=S6oIyeja1sEKdZ7o" width="560" height="315" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>
</div>"""


def img(n, alt, estilo="max-width: 100%; "):
    alt_attr = f' alt="{alt}"' if alt is not None else ""
    return f'<p><img src="{n}"{alt_attr} style="{estilo}"></p>'


def corpo_341(t):
    """t: dicionário com os textos do idioma; o esqueleto do HTML é o do original."""
    imgs = [img(RD + "01.png", "int12.png"), img(RD + "02.png", "int13.png"), img(RD + "03.png", "int14.png"),
            img(RD + "04.png", "int15.png"), img(RD + "05.png", "int16.png"), img(RD + "06.png", "int17.png"),
            img(RD + "07.png", "int18.png"), img(RD + "08.png", "int19.png"),
            img(IMG + "file-tHvrPlcDCx-2.png", None), img(RD + "09.png", "int21.png", "width: 740px; "),
            img(RD + "10.png", "int22.png")]
    s = t["rd"]
    return f"""<p>{t['intro']}</p>
{VIDEO}
<h2 id="etapa-1-configurar-o-fluxo-de-disparo-na-acme">{t['h_e1']}</h2>
<ol>
{''.join(f' <li>{x}</li>' + chr(10) for x in t['e1'])}</ol>
<h3 id="primeira-mensagem">{t['h_prim']}</h3>
<ol start="8">
 <li>{t['p8']}</li>
 <li>{t['p9']}
  <ul>
{''.join(f'   <li>{x}</li>' + chr(10) for x in t['quando'])}  </ul></li>
</ol>
<h3 id="criando-o-follow-up">{t['h_fu']}</h3>
<ol start="10">
{''.join(f' <li>{x}</li>' + chr(10) for x in t['fu'])}</ol>
<blockquote>
 <p>💡 <strong>{t['dica_t']}</strong> {t['dica']}</p>
</blockquote>
<h3 id="salvar-e-copiar-a-url">{t['h_salvar']}</h3>
<ol start="14">
 <li>{t['p14']}</li>
 <li>{t['p15']}</li>
</ol>
<h2 id="etapa-2-rd-station-marketing">{t['h_e2']}</h2>
<p>1. {s[0]}</p>
<p>2. {s[1]}</p>
<p>3. {s[2]}</p>
<p>4. {s[3]}</p>
{imgs[0]}
<br>
<p>5. {s[4]}</p>
<p>6. {s[5]}</p>
{imgs[1]}
<br>
<p>7. {s[6]}</p>
{imgs[2]}
<br>
<p>8. {s[7]}</p>
{imgs[3]}
<br>
<p>9. {s[8]}</p>
{imgs[4]}
<br>
<p>10. {s[9]}</p>
<p>11. {s[10]}</p>
{imgs[5]}
<br>
<p>12. {s[11]}</p>
<p>13. {s[12]}</p>
{imgs[6]}
<br>
<p>14. {s[13]}</p>
{imgs[7]}
<br>
<p>15. {s[14]}</p>
{imgs[8]}
<br>
<p>16. {s[15]}</p>
{imgs[9]}
<br>
<p>17. {s[16]}</p>
{imgs[10]}
<p>{t['fim1']}</p>
<p>{t['fim2']}</p>"""


AUT = '<a href="https://app.rdstation.com.br/automacao-de-marketing-beta" target="_blank">'
T341 = {
    "en": {
        "titulo": "How to set up an automatic WhatsApp message for new RD Station leads",
        "meta": "Video and step-by-step guide to automatically send WhatsApp messages and follow-ups to new RD Station Marketing leads.",
        "intro": "Below is a video tutorial (in Portuguese) on how to set up the automatic message:",
        "h_e1": "Step 1: Set up the sending flow in Acme",
        "e1": [
            "Log in to your Acme account and go to <strong>Campanhas de múltiplos passos</strong> (Multi-step campaigns, formerly WhatsApp Flows).",
            "Click to create a new flow.",
            "Give the flow a name. You can use any name, for example: <em>Contact after RD conversion</em>.",
            "Fill in the description, for example: <em>Message sent after the conversion in RD Station</em>.",
            "Select the WhatsApp <strong>caixa de entrada</strong> (inbox) that will send the messages.",
            "Under <strong>Webhook</strong>, select <strong>RD Station</strong>.",
            "If you want, turn on <strong>Respeitar horário comercial</strong> (Respect business hours). This way, messages are only sent during the business hours set in your inbox.",
        ],
        "h_prim": "First message",
        "p8": "Click <strong>Adicionar etapa</strong> (Add step) and select the <strong>template</strong> that will be sent.",
        "p9": "Choose when the message will be sent:",
        "quando": [
            "<strong>Imediatamente</strong> (Immediately) after the webhook is received (recommended for the first message);",
            "after a number of <strong>dias</strong> (days) (e.g., 2 days after the webhook);",
            "after a number of <strong>horas</strong> (hours) (e.g., 4 hours);",
            "or on a <strong>specific day and time</strong>.",
        ],
        "h_fu": "Creating the follow-up",
        "fu": [
            "To send a follow-up, click <strong>Adicionar etapa</strong> (Add step) again. You can create as many steps as you want.",
            "Choose the follow-up template. It can be the same as the first message or a different one.",
            "Set it to send a few days after the previous message, for example 2 or 3 days.",
            "Repeat the process to build the sequence. Messages keep being sent until the lead replies.",
        ],
        "dica_t": "Tip:",
        "dica": "use a different template in each follow-up step so the lead doesn't get the same message twice.",
        "h_salvar": "Save and copy the URL",
        "p14": "Click <strong>Salvar</strong> (Save).",
        "p15": "Once the flow is saved, Acme generates the <strong>webhook URL</strong>. Copy this URL, because you'll use it in Step 2, inside RD Station.",
        "h_e2": "Step 2: RD Station Marketing",
        "rd": [
            "Log in to your RD Station Marketing account;",
            "Click the&nbsp;<strong>Relacionar</strong> menu;",
            f"Click the&nbsp;{AUT}Automação de marketing</a> (Marketing automation) submenu;",
            "Click the&nbsp;<strong>Criar fluxo</strong> (Create flow) button;",
            "Enter a name for the flow you're creating;",
            "Click the&nbsp;<strong>Continuar</strong> (Continue) button;",
            "Click the&nbsp;<strong>+ Selecionar uma entrada</strong> (+ Select an entry) option;",
            "The&nbsp;<strong>Entrada de leads</strong> (Lead entry) tab will open. Set the entry condition (leads that already meet or don't yet meet the flow criteria);",
            "Select the flow entry criteria;",
            "Set the details of the selected criteria and close the&nbsp;<strong>Entrada de leads</strong> (Lead entry) tab;",
            "Click the&nbsp;<strong>Ações</strong> (Actions) button in the top-right corner of the flow;",
            "The&nbsp;<strong>Ações</strong> (Actions) tab will open. Scroll down to the&nbsp;<strong>Integrações</strong> (Integrations) option;",
            "Click the&nbsp;<strong>Enviar leads para integração</strong> (Send leads to integration) option and drag it to the blue box in the flow;",
            "The action added to the flow will appear in blue. Click&nbsp;<strong>Insira uma URL</strong> (Enter a URL). The&nbsp;<strong>Enviar leads para integração</strong> (Send leads to integration) tab will open;",
            "Copy the URL generated by the webhook you created in Acme for this integration;",
            "Paste the copied URL in the&nbsp;<strong>Enviar leads para integração</strong> (Send leads to integration) tab of the flow you're creating in RD Station Marketing;",
            "To finish, click the&nbsp;<strong>Salvar e ativar</strong> (Save and activate) button in the top-right corner of the flow.",
        ],
        "fim1": "Still have questions? Contact our support team.",
        "fim2": "Best regards 👋",
    },
    "es": {
        "titulo": "Cómo configurar el envío automático de mensajes de WhatsApp para nuevos leads de RD Station",
        "meta": "Video y paso a paso para enviar mensajes automáticos de WhatsApp y follow-ups a los nuevos leads de RD Station Marketing.",
        "intro": "A continuación, un video tutorial (en portugués) sobre cómo configurar el envío automático de mensajes:",
        "h_e1": "Paso 1: Configurar el flujo de envío en Acme",
        "e1": [
            "Ingresa a tu cuenta de Acme y ve a <strong>Campanhas de múltiplos passos</strong> (Campañas de múltiples pasos, antes WhatsApp Flows).",
            "Haz clic para crear un nuevo flujo.",
            "Ponle un nombre al flujo. El nombre es libre, por ejemplo: <em>Contacto tras conversión en RD</em>.",
            "Completa la descripción, por ejemplo: <em>Mensaje enviado después de la conversión en RD Station</em>.",
            "Selecciona la <strong>caixa de entrada</strong> (bandeja de entrada) de WhatsApp que enviará los mensajes.",
            "En <strong>Webhook</strong>, selecciona <strong>RD Station</strong>.",
            "Si quieres, activa <strong>Respeitar horário comercial</strong> (Respetar horario comercial). Así, los mensajes solo se envían en el horario comercial configurado en tu bandeja de entrada.",
        ],
        "h_prim": "Primer mensaje",
        "p8": "Haz clic en <strong>Adicionar etapa</strong> (Agregar paso) y selecciona la <strong>plantilla</strong> (template) que se enviará.",
        "p9": "Define cuándo se enviará el mensaje:",
        "quando": [
            "<strong>Imediatamente</strong> (Inmediatamente) después de recibir el webhook (lo recomendado para el primer mensaje);",
            "después de una cantidad de <strong>dias</strong> (días) (ej.: 2 días después del webhook);",
            "después de una cantidad de <strong>horas</strong> (ej.: 4 horas);",
            "o en un <strong>día y horario específicos</strong>.",
        ],
        "h_fu": "Cómo crear el follow-up",
        "fu": [
            "Para hacer un follow-up, haz clic de nuevo en <strong>Adicionar etapa</strong> (Agregar paso). Puedes crear todos los pasos que quieras.",
            "Elige la plantilla del follow-up. Puede ser la misma del primer mensaje u otra.",
            "Configura el envío para algunos días después del envío anterior, por ejemplo 2 o 3 días.",
            "Repite el proceso para armar la secuencia. Los mensajes se siguen enviando hasta que el lead responda.",
        ],
        "dica_t": "Consejo:",
        "dica": "usa plantillas diferentes en cada paso del follow-up para no repetirle el mismo mensaje al lead.",
        "h_salvar": "Guardar y copiar la URL",
        "p14": "Haz clic en <strong>Salvar</strong> (Guardar).",
        "p15": "Con el flujo guardado, Acme genera la <strong>URL del webhook</strong>. Copia esa URL, porque la usarás en el Paso 2, dentro de RD Station.",
        "h_e2": "Paso 2: RD Station Marketing",
        "rd": [
            "Ingresa a tu cuenta de RD Station Marketing;",
            "Haz clic en el menú&nbsp;<strong>Relacionar</strong>;",
            f"Haz clic en el submenú&nbsp;{AUT}Automação de marketing</a> (Automatización de marketing);",
            "Haz clic en el botón&nbsp;<strong>Criar fluxo</strong> (Crear flujo);",
            "Ingresa un nombre para el flujo que estás creando;",
            "Haz clic en el botón&nbsp;<strong>Continuar</strong>;",
            "Haz clic en la opción&nbsp;<strong>+ Selecionar uma entrada</strong> (+ Seleccionar una entrada);",
            "Se abrirá la pestaña&nbsp;<strong>Entrada de leads</strong>. Define la condición de entrada (leads que ya cumplen o que todavía no cumplen los criterios del flujo);",
            "Selecciona los criterios de entrada al flujo;",
            "Define los detalles de los criterios seleccionados y cierra la pestaña&nbsp;<strong>Entrada de leads</strong>;",
            "Haz clic en el botón&nbsp;<strong>Ações</strong> (Acciones), en la esquina superior derecha del flujo;",
            "Se abrirá la pestaña&nbsp;<strong>Ações</strong> (Acciones). Desplázate hacia abajo hasta encontrar la opción&nbsp;<strong>Integrações</strong> (Integraciones);",
            "Haz clic en la opción&nbsp;<strong>Enviar leads para integração</strong> (Enviar leads a la integración) y arrástrala al cuadro azul del flujo;",
            "La acción agregada al flujo aparecerá en azul. Haz clic en&nbsp;<strong>Insira uma URL</strong> (Ingresa una URL). Se abrirá la pestaña&nbsp;<strong>Enviar leads para integração</strong> (Enviar leads a la integración);",
            "Copia la URL generada en el webhook que creaste en Acme para esta integración;",
            "Pega la URL copiada en la pestaña&nbsp;<strong>Enviar leads para integração</strong> (Enviar leads a la integración) del flujo que estás creando en RD Station Marketing;",
            "Para terminar, haz clic en el botón&nbsp;<strong>Salvar e ativar</strong> (Guardar y activar), en la esquina superior derecha del flujo.",
        ],
        "fim1": "¿Te quedó alguna duda? Comunícate con nuestro equipo de soporte.",
        "fim2": "Saludos 👋",
    },
}
for lg, t in T341.items():
    T[("341", lg)] = {"titulo": t["titulo"], "meta": t["meta"], "corpo": corpo_341(t)}


# ---------- conferências automáticas ----------
def estrutura(h):
    """O que não pode mudar: imagens, iframes, links, ids e quantidade de tags de bloco."""
    return {
        "img": re.findall(r'<img[^>]*src="([^"]+)"', h),
        "iframe": re.findall(r'<iframe[^>]*src="([^"]+)"', h),
        "href": re.findall(r'href="([^"]+)"', h),
        "id": re.findall(r'\sid="([^"]+)"', h),
        "pre": re.findall(r"<pre>.*?</pre>", h, re.S),
        "tags": {t: len(re.findall(rf"<{t}\b", h)) for t in ("p", "li", "ol", "ul", "h2", "h3", "blockquote", "strong", "b", "em")},
    }


problemas = []
for (num, lg), t in T.items():
    a, b = estrutura(origem[num]["corpo"]), estrutura(t["corpo"])
    for k in a:
        if a[k] != b[k]:
            problemas.append((num, lg, k, a[k], b[k]))
    if len(t["meta"]) > 155:
        problemas.append((num, lg, "meta com mais de 155", len(t["meta"])))
    json.dump({"url_pt": origem[num]["url"], "idioma": lg, **t},
              open(os.path.join(TESTE, f"{origem[num]['slug']}.{lg}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("problemas de estrutura:", problemas or "nenhum")

# ---------- página de comparação ----------
CSS = """body{font-family:system-ui,sans-serif;margin:0;background:#FCFCFC;color:#090806}
h1{font-size:22px;padding:16px 24px;margin:0;border-bottom:1px solid #E5E5E5}
.art{padding:16px 24px;border-bottom:1px solid #E5E5E5}.grade{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.col{background:#fff;border:1px solid #E5E5E5;border-radius:12px;padding:16px;min-width:0;font-size:14px;line-height:1.5}
.col h2{font-size:18px}.lg{font-size:12px;font-weight:700;color:#367BF7;text-transform:uppercase}
.meta{font-size:12px;color:#76797E;border-left:3px solid #E5E5E5;padding-left:8px}img,iframe{max-width:100%!important;height:auto}
pre{white-space:pre-wrap;font-size:11px;max-height:200px;overflow:auto;background:#f4f4f4}
@media(max-width:900px){.grade{grid-template-columns:1fr}}"""
partes = [f"<!doctype html><meta charset='utf-8'><title>Teste de tradução</title><style>{CSS}</style><h1>Teste de tradução: 3 artigos (português, inglês, espanhol)</h1>"]
for num in ("236", "341", "58"):
    o = origem[num]
    cols = [("Português (no ar)", o["titulo"], o["meta"], o["corpo"])]
    cols += [(n, T[(num, lg)]["titulo"], T[(num, lg)]["meta"], T[(num, lg)]["corpo"]) for lg, n in (("en", "Inglês (EUA)"), ("es", "Espanhol (América Latina)"))]
    partes.append(f"<div class='art'><div class='grade'>" + "".join(
        f"<div class='col'><div class='lg'>{n}</div><h2>{html.escape(ti)}</h2><p class='meta'>Meta: {html.escape(me)}</p>{co}</div>"
        for n, ti, me, co in cols) + "</div></div>")
open(os.path.join(TESTE, "comparacao.html"), "w", encoding="utf-8").write("".join(partes))
print("ok:", len(T), "traduções")
