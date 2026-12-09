"""
Converte tabelas HTML em parágrafos e listas, porque o HubSpot descarta <table> na importação.
Nenhum texto se perde: só muda a forma de apresentar.

Regras:
- tabela vazia                         -> removida
- 1 linha e 1 célula (caixa de dica)   -> o conteúdo da célula, em parágrafo
- 1 linha e várias células (diagrama)  -> um parágrafo com as etapas ligadas por "→" (setas "▶" da tabela somem)
- matriz de planos (células "X")       -> uma lista por coluna (ex.: Starter, Pro, Full) com o que cada uma tem
- cabeçalho + 2 colunas                -> lista: "<b>coluna 1</b>: coluna 2"
- cabeçalho + 3 ou mais colunas        -> lista: "<b>coluna 1</b>" com sublista "cabeçalho: valor"
"""
import html as H
import re

RE_TABELA = re.compile(r"<table\b.*?</table>", re.S | re.I)


def _linhas(tabela):
    out = []
    for tr in re.findall(r"<tr\b.*?</tr>", tabela, re.S | re.I):
        out.append([c for c in re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", tr, re.S | re.I)])
    return out


def _txt(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _inline(cel):
    """Conteúdo da célula em uma linha: blocos viram quebra, mantém negrito, link e código."""
    c = re.sub(r"</?(p|div|span)\b[^>]*>", " ", cel, flags=re.I)
    c = re.sub(r"(\s*<br\s*/?>\s*)+", "<br>", c, flags=re.I)
    c = re.sub(r"^(\s|<br>)+|(\s|<br>)+$", "", c)
    return re.sub(r"\s+", " ", c).strip()


def _sem_negrito(c):
    m = re.fullmatch(r"<(b|strong)>(.*)</\1>", c.strip(), re.S | re.I)
    return m.group(2).strip() if m else c


def _bloco(cel):
    """Célula única (caixa de dica): mantém os parágrafos internos; se não houver, cria um."""
    c = cel.strip()
    return c if re.search(r"<(p|ul|ol|h[1-6])\b", c, re.I) else f"<p>{_inline(c)}</p>"


def converter_tabela(tabela):
    linhas = [l for l in _linhas(tabela) if any(_txt(c) for c in l)]
    if not linhas:
        return "", "vazia (removida)"
    if len(linhas) == 1 and len(linhas[0]) == 1:
        return _bloco(linhas[0][0]), "caixa de destaque -> parágrafo"
    if len(linhas) == 1:
        etapas = [_inline(c) for c in linhas[0] if _txt(c) not in ("▶", "►", "→", "➜", "")]
        return "<p>" + " → ".join(etapas) + "</p>", "diagrama de etapas -> parágrafo com setas"

    cab = [_sem_negrito(_inline(c)) for c in linhas[0]]
    corpo = linhas[1:]
    valores = [_txt(c).upper() for l in corpo for c in l[1:]]
    if len(cab) >= 3 and valores and sum(v in ("X", "", "✓", "✔") for v in valores) / len(valores) >= 0.5:
        partes = []
        for j in range(1, len(cab)):
            itens = []
            for l in corpo:
                if j >= len(l):
                    continue
                v = _txt(l[j])
                nome = _sem_negrito(_inline(l[0]))
                if not v:
                    continue
                itens.append(f"<li>{nome}</li>" if v.upper() in ("X", "✓", "✔") else f"<li>{nome}: {_inline(l[j])}</li>")
            partes.append(f"<p><strong>{cab[j]}</strong></p><ul>{''.join(itens)}</ul>")
        return "".join(partes), "matriz de planos -> uma lista por coluna"

    itens = []
    for l in corpo:
        l = l + [""] * (len(cab) - len(l))
        primeira = _sem_negrito(_inline(l[0]))
        if len(cab) == 2:
            itens.append(f"<li><strong>{primeira}</strong>: {_inline(l[1])}</li>")
        else:
            sub = "".join(f"<li>{cab[j]}: {_inline(l[j])}</li>" for j in range(1, len(cab)) if _txt(l[j]))
            itens.append(f"<li><strong>{primeira}</strong><ul>{sub}</ul></li>")
    return "<ul>" + "".join(itens) + "</ul>", f"tabela {len(cab)} colunas -> lista"


def converter(html):
    """Devolve (html_sem_tabelas, lista de descrições das conversões)."""
    feitas = []

    def r(m):
        novo, desc = converter_tabela(m.group(0))
        feitas.append(desc)
        return novo
    return RE_TABELA.sub(r, html), feitas
