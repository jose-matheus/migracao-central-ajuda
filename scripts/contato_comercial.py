"""
Coloca o contato da Comercial (pedido do Matheus em 23/11/2026) nos artigos de upsell: mudança de plano, passar do limite
e contratação de adicionais. Artigos: 112 (agendamento Google Calendar), 246 (Reportei), 68 (alterar o plano) e os
novos de cobrança do WhatsApp Suite e de limite de acessos do Website Suite.
Saída: saida/final/hubspot_import_comercial.csv (publicado + substituir).
"""
import csv
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
# Texto ajustado pelo Matheus em 23/11/2026: "nosso responsável", WhatsApp como link com uma mensagem já escrita,
# diferente para cada artigo. A do 112 é a mesma do link antigo do Help Scout.
from urllib.parse import quote


def contato(mensagem, maiuscula=False):
    texto = ('fale com o nosso responsável: <a href="https://wa.me/5500000000000?text=' + quote(mensagem, safe="") + '" '
             'target="_blank" rel="noopener noreferrer">WhatsApp</a> ou, se preferir, envie um e-mail para '
             '<a href="mailto:comercial@exemplo.com.br">comercial@exemplo.com.br</a>.')
    return "F" + texto[1:] if maiuscula else texto


MSG = {
    "112": "Olá, estou com dúvida sobre a funcionalidade de agendamento de reunião da Acme. Poderia me ajudar?",
    "246": "Olá, tenho interesse no Super Dashboard Acme x Reportei. Poderia me ajudar?",
    "68": "Olá, quero alterar o meu plano da Acme. Poderia me ajudar?",
    "cobranca": "Olá, quero mudar a faixa de contatos do meu plano do WhatsApp Suite. Poderia me ajudar?",
    "acessos": "Olá, quero mudar a faixa de acessos do meu plano do Website Suite. Poderia me ajudar?",
}

TROCAS = {
    "112-": [(r'<p>Para contratar, basta falar com um de nossos vendedores clicando <a [^>]*api\.whatsapp\.com[^>]*>.*?</a>\.?</p>',
              f"<p>Para contratar, {contato(MSG['112'])}</p>")],
    "246-": [(r"E se tiver interesse em contratar, basta entrar em contato com nosso time de vendas\.",
              f"E se tiver interesse em contratar, {contato(MSG['246'])}")],
    "68-": [(r"<p>Fale com o nosso time pelo chat dentro da plataforma\.</p>", f"<p>{contato(MSG['68'], True)}</p>")],
    "novo-como-funciona-a-cobranca-do-whatsapp-suite": [
        (r"Para evitar o bloqueio, acompanhe o consumo e fale com o nosso time antes de atingir o limite para mudar de faixa\.",
         f"Para evitar o bloqueio, acompanhe o consumo e mude de faixa antes de atingir o limite. Para mudar de faixa, {contato(MSG['cobranca'])}")],
    "novo-o-que-acontece-quando-o-site-passa-do-limite-de-acessos": [
        (r"Se o seu site está crescendo, fale com o nosso time para mudar de faixa antes de atingir o limite\.",
         f"Se o seu site está crescendo, mude de faixa antes de atingir o limite. Para isso, {contato(MSG['acessos'])}")],
}

ultimo = {}
for nome in ["hubspot_import.csv", "hubspot_import_correcoes.csv", "hubspot_import_topicos.csv",
             "hubspot_import_marcas.csv", "hubspot_import_contatos.csv"]:
    for r in csv.DictReader(open(os.path.join(FINAL, nome), encoding="utf-8")):
        ultimo[r["URL"].split("/article/")[1]] = r

linhas = []
for prefixo, trocas in TROCAS.items():
    slug = next(k for k in ultimo if k.startswith(prefixo))
    r = dict(ultimo[slug])
    b = r["ARTICLE_BODY"]
    for padrao, novo in trocas:
        b, n = re.subn(padrao, lambda m: novo, b, flags=re.S)
        assert n == 1, (slug, n)
    assert "000000000" not in b and "pessoa@" not in b, slug
    r["ARTICLE_BODY"] = b
    linhas.append(r)
    print(slug, "ok")

destino = os.path.join(FINAL, "hubspot_import_comercial.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)
print("ok:", destino)
