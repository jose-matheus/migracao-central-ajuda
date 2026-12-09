"""
Tira dos artigos 330, 349 e 68 os e-mails e WhatsApps pessoais de pessoas do time (comercial e CS) e, no 406, o token
real de webhook do exemplo de curl. No lugar dos contatos entra o canal genérico que os artigos novos já usam (chat
dentro da plataforma) e, para quem ainda não é cliente, o site exemplo.com.br.
Saída: saida/final/hubspot_import_contatos.csv (publicado + substituir).
"""
import csv
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = os.path.join(RAIZ, "saida", "final")
SITE = '<a href="https://exemplo.com.br" target="_blank" rel="noopener noreferrer">exemplo.com.br</a>'

TROCAS = {
    "330": [(r'<p>Para solicitar a ativação, entre em contato com nosso <strong>time comercial</strong>:</p>'
             r'<p>E-mail: .*?</p><p>WhatsApp: .*?</p>',
             '<p>Para solicitar a ativação, fale com o nosso time pelo chat dentro da plataforma.</p>')],
    "349": [(r'<p>Fale diretamente com a Comercial\. Ela vai te orientar em todo o processo de ativação!</p>'
             r'<p>E-mail: .*?</p><p>WhatsApp: .*?</p>',
             '<p>Fale com o nosso time pelo chat dentro da plataforma: ele orienta você em todo o processo de ativação.</p>'),
            (r'<p>Para solicitar a ativação, entre em contato com o nosso time comercial:</p>'
             r'<p>E-mail: .*?</p><p>WhatsApp: .*?</p>',
             f'<p>Para solicitar a ativação, fale com o nosso time comercial pelo site {SITE}.</p>')],
    "68": [(r'<p>Você pode fazer contato por esses canais:</p><ul><li>E-mail: .*?</li><li>WhatsApp: .*?</li></ul><br>'
            r'<p>O clique <a href="https://api\.whatsapp\.com/send/\?phone=.*?</p>',
            '<p>Fale com o nosso time pelo chat dentro da plataforma.</p>')],
    "406": [(r'Exemplo real de chamada ao fluxo 13 em atendimento\.acme\.com\.br:',
             'Exemplo de chamada (troque {flow_id} e {token} pelos dados do seu fluxo):'),
            (r'https://atendimento\.acme\.com\.br/webhooks/whatsapp_flows/0/[A-Za-z0-9_-]{20,}',
             'https://atendimento.exemplo.com.br/webhooks/whatsapp_flows/{flow_id}/{token}')],
}

ultimo = {}
for nome in ["hubspot_import.csv", "hubspot_import_correcoes.csv", "hubspot_import_topicos.csv", "hubspot_import_marcas.csv"]:
    for r in csv.DictReader(open(os.path.join(FINAL, nome), encoding="utf-8")):
        ultimo[r["URL"].split("/article/")[1].split("-")[0]] = r

linhas = []
for num, trocas in TROCAS.items():
    r = dict(ultimo[num])
    b = r["ARTICLE_BODY"]
    for padrao, novo in trocas:
        b, n = re.subn(padrao, lambda m: novo, b, flags=re.S)
        assert n == 1, (num, padrao[:40], n)
    # nada de contato pessoal nem token sobrando
    assert not re.search(r"[\w.+-]+@acme\.com\.br|wa\.me/\d|phone=55\d|whatsapp_flows/\d+/[A-Za-z0-9_-]{20,}", b), num
    r["ARTICLE_BODY"] = b
    linhas.append(r)
    print(num, "ok")

destino = os.path.join(FINAL, "hubspot_import_contatos.csv")
with open(destino, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(linhas)
print("ok:", destino)
