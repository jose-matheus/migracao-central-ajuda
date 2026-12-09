"""Funções comuns da tradução da central (usadas por traducao_segmentar.py e traducao_montar.py)."""
import re

NOME = re.compile(r"<\s*/?\s*([a-zA-Z0-9]+)")
VAZIAS = ("img", "br", "wbr", "input")


def aplicar_tags(t, tags):
    """Troca os marcadores (<xN>, </xN>, <xN/>) pelas tags originais do trecho.
    tags[i] é a tag do marcador i+1; um fechamento ligado a uma abertura vem como ["FECHA", tag] e
    é casado com a abertura pela mesma pilha usada ao marcar."""
    pares, pilha = {}, []
    for i, x in enumerate(tags, 1):
        if isinstance(x, (list, tuple)):
            pares[pilha.pop()] = x[1]
        elif not (x.rstrip().endswith("/>") or re.match(r"<\s*/", x)
                  or (NOME.match(x) and NOME.match(x).group(1).lower() in VAZIAS)):
            pilha.append(i)
    t = re.sub(r"</x(\d+)>", lambda m: pares[int(m.group(1))], t)
    return re.sub(r"<x(\d+)/?>", lambda m: tags[int(m.group(1)) - 1], t)
