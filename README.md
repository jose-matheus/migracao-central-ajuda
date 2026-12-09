# Migração da Central de Ajuda (Help Scout → HubSpot)

Pipeline em **Python** que migrou e reestruturou a central de ajuda de uma empresa de SaaS:
216 artigos saíram do Help Scout Docs e entraram na Central de Conhecimento do HubSpot,
com nova árvore de categorias, revisão de conteúdo, artigos novos, versões em inglês e
espanhol e redirecionamento das URLs antigas.

> Projeto real, feito no trabalho. Este repositório tem só o código e a documentação:
> o conteúdo exportado, os arquivos gerados e as chaves de API ficam fora. Nome da empresa (aqui "Acme"), domínios (`exemplo.com.br`), ids e nomes de pessoas foram trocados por valores de exemplo.

## Problema

- Artigos organizados pela estrutura antiga do produto, não pela forma como o cliente procura ajuda.
- Nomes de funcionalidades desatualizados, imagens com links temporários quebrados, tabelas que o
  HubSpot não importa e contatos pessoais de funcionários dentro dos artigos.
- As URLs antigas precisavam continuar funcionando (SEO e links já enviados a clientes).

## Como funciona

O trabalho foi dividido em fases. Cada fase gera arquivos em `saida/` que são revisados antes da
fase seguinte. A fonte de verdade (`dados/export/artigos.json`) nunca é alterada.

```
Help Scout API ──► exportar_helpscout.py ──► dados/export/artigos.json (somente leitura)
                                                   │
   Fase 1  fase1_mapa_categorias.py   nova árvore de categorias (2 níveis) e mapa antigo → novo
   Fase 2  fase2_titulos_indice.py    títulos H2/H3 padronizados com id e índice "Neste artigo"
   Fase 3  fase3_revisao.py           correção de nomes defasados, trechos a verificar
           fase3_checar_links.py      status HTTP de links e imagens externas
   Fase 4  fase4_gaps.py              artigos que faltam (a partir de categorias de atendimento)
           fase4_rascunhos.py         rascunhos dos artigos novos
   Fase 5  fase5_montar_csv.py        CSV no formato exato do importador do HubSpot + checklist
                                                   │
                                                   ▼
                                  HubSpot (importado sempre como rascunho)
```

Scripts de apoio, criados conforme os problemas apareceram:

| Script | O que resolve |
|---|---|
| `tabelas_em_listas.py` | o HubSpot descarta `<table>` na importação: converte tabelas em listas |
| `alt_levantar.py`, `alt_gerar.py` | acessibilidade: imagens sem texto alternativo |
| `imagens_341.py`, `prints_*.py` | imagens que o importador não copiou ou com links temporários |
| `contatos_artigos.py`, `contato_comercial.py` | tira contatos pessoais e padroniza o contato comercial |
| `topicos_todos.py` | garante índice lateral em todos os artigos |
| `redirecionamentos_dominio.py` | redirecionamentos depois da troca de domínio |
| `comparar_help_antigo.py` | compara o texto da central antiga com a nova, para achar perdas |
| `tema_gerar_css.py`, `prototipo_*.py`, `blocos_329.py` | tema visual da central e blocos de tutorial |
| `traducao_*.py` | versões em inglês e espanhol: segmentação do HTML, montagem e carga das variantes |

## Decisões técnicas

- **HTML preservado:** só o trecho defasado é trocado; imagens, vídeos, links e tabelas originais ficam.
- **Teste antes do lote:** toda mudança em massa roda primeiro em 3 artigos com antes/depois.
- **Slug pela URL antiga:** a coluna URL leva a URL do Help Scout, e o HubSpot monta o slug a partir
  dela; assim os redirecionamentos batem.
- **Importação idempotente:** os CSVs de correção usam "substituir", então reimportar não duplica artigo.
- **Tradução por segmentos:** o HTML é quebrado em blocos de texto e as tags são remontadas depois,
  para a tradução não quebrar a marcação.
- **Chave fora do código:** a chave do Help Scout vem de `HELPSCOUT_API_KEY` e nunca é impressa.

## Formato de saída (importador do HubSpot)

`URL,TITLE,CATEGORY,SUBCATEGORY,ARTICLE_BODY,KEYWORDS,META_DESCRIPTION,SUBTITLE` — UTF-8, todos os
campos entre aspas, no máximo 400 artigos por arquivo, META_DESCRIPTION com até 155 caracteres.

## Como rodar

Requisitos: Python 3.11+ e `requests`.

```bash
pip install -r requirements.txt
export HELPSCOUT_API_KEY=...            # PowerShell: $env:HELPSCOUT_API_KEY = "..."
python scripts/exportar_helpscout.py    # lista os sites da conta
python scripts/exportar_helpscout.py <site>   # exporta para dados/export/
python scripts/fase1_mapa_categorias.py # e assim por diante, fase a fase
```

O passo a passo completo, com o que foi pedido em cada fase, está em [`docs/PLANO.md`](docs/PLANO.md).

## Escopo

- 216 artigos exportados, reorganizados por produto e tarefa e preparados para importação.
- Levantamento de assuntos sem artigo e rascunhos dos artigos novos.
- Preparação das versões em inglês e espanhol.
- Redirecionamento das URLs antigas para as novas.
