"""
Exporta os artigos do Help Scout Docs.

Saídas (em dados/export/):
    artigos.json          -> export completo (fonte de verdade do projeto; NÃO editar)
    hubspot_import_1.csv  -> CSV no formato de importação do HubSpot (só publicados, máx. 400/arquivo)
    redirecionamentos.csv -> URL antiga do Help Scout + slug + coleção + título
    imagens.csv           -> todas as imagens usadas nos artigos
    resumo.txt            -> contagem por coleção/categoria e avisos

A chave é lida da variável de ambiente HELPSCOUT_API_KEY ou, se ausente, dos
arquivos .env / chaves.env na raiz do projeto. A chave nunca é impressa.

Uso (na raiz do projeto):
    python scripts/exportar_helpscout.py                      # lista os sites
    python scripts/exportar_helpscout.py help.exemplo.com.br # exporta o site
"""

import csv
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import requests

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_SAIDA = os.path.join(RAIZ, "dados", "export")

API = "https://docsapi.helpscout.net/v1"

# Status buscados na API. O JSON guarda todos (com o campo "status");
# o CSV do HubSpot recebe só os publicados.
STATUS_API = "all"
STATUS_CSV = "published"

MAX_POR_ARQUIVO = 400

COLUNAS = {
    "url": "URL",
    "titulo": "TITLE",
    "categoria": "CATEGORY",
    "subcategoria": "SUBCATEGORY",
    "corpo": "ARTICLE_BODY",
    "keywords": "KEYWORDS",
    "meta": "META_DESCRIPTION",
    "subtitulo": "SUBTITLE",
}


def carregar_chave():
    chave = os.environ.get("HELPSCOUT_API_KEY", "").strip()
    if chave:
        return chave
    for nome in (".env", "chaves.env"):
        caminho = os.path.join(RAIZ, nome)
        if not os.path.exists(caminho):
            continue
        with open(caminho, encoding="utf-8-sig") as f:
            for linha in f:
                m = re.match(r"\s*(?:export\s+)?HELPSCOUT_API_KEY\s*=\s*(.*)$", linha)
                if m:
                    return m.group(1).strip().strip('"').strip("'")
    return ""


API_KEY = carregar_chave()
session = requests.Session()
session.auth = (API_KEY, "X")  # Docs API: chave como usuário, "X" como senha


def meta_descricao(h):
    import html as _html
    t = _html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= 155 else t[:152].rsplit(" ", 1)[0] + "..."


def get(path, **params):
    """GET com tratamento simples de rate limit (HTTP 429)."""
    for _ in range(6):
        r = session.get(f"{API}{path}", params=params, timeout=60)
        if r.status_code == 429:
            espera = int(r.headers.get("Retry-After", 10))
            print(f"  limite da API atingido, aguardando {espera}s...")
            time.sleep(espera)
            continue
        if r.status_code == 401:
            sys.exit("Chave inválida (401). Confira HELPSCOUT_API_KEY.")
        r.raise_for_status()
        return r.json()
    sys.exit(f"Falhou após várias tentativas: {path}")


def paginado(path, chave, **params):
    pagina = 1
    while True:
        dados = get(path, page=pagina, **params)[chave]
        yield from dados["items"]
        if pagina >= dados.get("pages", 1):
            break
        pagina += 1


def achar_site(sites, alvo):
    alvo = alvo.lower().replace("https://", "").replace("http://", "").strip("/")
    for s in sites:
        dominios = {
            (s.get("cname") or "").lower(),
            f"{(s.get('subDomain') or '').lower()}.helpscoutdocs.com",
            (s.get("subDomain") or "").lower(),
        }
        if alvo in dominios or alvo == s.get("id"):
            return s
    return None


def main():
    if not API_KEY:
        sys.exit("HELPSCOUT_API_KEY não encontrada (variável de ambiente, .env ou chaves.env).")

    sites = list(paginado("/sites", "sites"))
    if len(sys.argv) < 2:
        print("Sites encontrados no Help Scout Docs:\n")
        for s in sites:
            print(f"  - {s.get('title')}: {s.get('cname') or s.get('subDomain')}  (id {s['id']})")
        return

    site = achar_site(sites, sys.argv[1])
    if not site:
        sys.exit(f"Site '{sys.argv[1]}' não encontrado. Rode sem argumentos para ver a lista.")

    os.makedirs(PASTA_SAIDA, exist_ok=True)
    print(f"Exportando: {site.get('title')} -> {PASTA_SAIDA}\n")

    artigos, linhas, redirects, imagens, avisos = [], [], [], [], []
    resumo = {}

    colecoes = sorted(paginado("/collections", "collections", siteId=site["id"]),
                      key=lambda c: c.get("order", 0))

    for col in colecoes:
        if col.get("visibility") == "private":
            avisos.append(f"Coleção privada: {col['name']}")

        cats = {c["id"]: c for c in paginado(f"/collections/{col['id']}/categories", "categories")}
        itens = list(paginado(f"/collections/{col['id']}/articles", "articles", status=STATUS_API))
        print(f"[{col['name']}] {len(itens)} artigos")

        for item in itens:
            art = get(f"/articles/{item['id']}")["article"]
            html = art.get("text") or ""

            categorias = []
            for cid in art.get("categories", []) or []:
                c = cats.get(cid)
                categorias.append({
                    "id": cid,
                    "nome": c["name"] if c else None,
                    "slug": c.get("slug") if c else None,
                    "ordem": c.get("order") if c else None,
                })
            nomes_validos = [c["nome"] for c in categorias
                             if c["nome"] and c["nome"].lower() != "uncategorized"]

            artigos.append({
                "id": art["id"],
                "numero": art.get("number"),
                "titulo": art.get("name"),
                "slug": art.get("slug"),
                "url_publica": art.get("publicUrl"),
                "colecao": {"id": col["id"], "nome": col["name"], "slug": col.get("slug"),
                            "visibilidade": col.get("visibility")},
                "categorias": categorias,
                "status": art.get("status"),
                "tem_rascunho": art.get("hasDraft"),
                "criado_em": art.get("createdAt"),
                "atualizado_em": art.get("updatedAt"),
                "ultima_publicacao": art.get("lastPublishedAt"),
                "visualizacoes": art.get("viewCount"),
                "popularidade": art.get("popularity"),
                "relacionados": art.get("related") or [],
                "html": html,
            })

            if art.get("status") != STATUS_CSV:
                continue

            subcat = nomes_validos[0] if nomes_validos else ""
            if len(nomes_validos) > 1:
                avisos.append(f"'{art['name']}' em várias categorias {nomes_validos}")
            if "<table" in html.lower():
                avisos.append(f"Tem tabela: {art['name']} - {art.get('publicUrl')}")
            for src in re.findall(r'<img[^>]+src="([^"]+)"', html, flags=re.I):
                imagens.append([art["name"], art.get("publicUrl", ""), src])

            linhas.append({
                COLUNAS["url"]: art.get("publicUrl", ""),
                COLUNAS["titulo"]: art["name"],
                COLUNAS["categoria"]: col["name"],
                COLUNAS["subcategoria"]: subcat,
                COLUNAS["corpo"]: html,
                COLUNAS["keywords"]: "",
                COLUNAS["meta"]: meta_descricao(html),
                COLUNAS["subtitulo"]: "",
            })
            redirects.append([art.get("publicUrl", ""), art.get("slug", ""), col["name"], art["name"]])
            resumo.setdefault(col["name"], {}).setdefault(subcat or "(sem categoria)", 0)
            resumo[col["name"]][subcat or "(sem categoria)"] += 1

    with open(os.path.join(PASTA_SAIDA, "artigos.json"), "w", encoding="utf-8") as f:
        json.dump({
            "site": {"id": site["id"], "titulo": site.get("title"),
                     "dominio": site.get("cname") or site.get("subDomain")},
            "exportado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "total": len(artigos),
            "artigos": artigos,
        }, f, ensure_ascii=False, indent=2)

    for i in range(0, len(linhas), MAX_POR_ARQUIVO):
        arq = os.path.join(PASTA_SAIDA, f"hubspot_import_{i // MAX_POR_ARQUIVO + 1}.csv")
        with open(arq, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(COLUNAS.values()), quoting=csv.QUOTE_ALL)
            w.writeheader()
            w.writerows(linhas[i:i + MAX_POR_ARQUIVO])

    with open(os.path.join(PASTA_SAIDA, "redirecionamentos.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["url_antiga", "slug", "colecao", "titulo"])
        w.writerows(redirects)

    with open(os.path.join(PASTA_SAIDA, "imagens.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["artigo", "url_artigo", "url_imagem"])
        w.writerows(imagens)

    with open(os.path.join(PASTA_SAIDA, "resumo.txt"), "w", encoding="utf-8") as f:
        f.write(f"Site: {site.get('title')}\nTotal no JSON (todos os status): {len(artigos)}\n")
        f.write(f"Publicados no CSV: {len(linhas)}\nTotal de imagens: {len(imagens)}\n\n")
        for c, cs in resumo.items():
            f.write(f"{c}: {sum(cs.values())}\n")
            for cat, n in cs.items():
                f.write(f"    {cat}: {n}\n")
        if avisos:
            f.write("\nAVISOS:\n" + "\n".join(f"- {a}" for a in avisos) + "\n")

    print(f"\nPronto: {len(artigos)} artigos no JSON, {len(linhas)} publicados no CSV, "
          f"{len(imagens)} imagens, {len(avisos)} avisos.")


if __name__ == "__main__":
    main()
