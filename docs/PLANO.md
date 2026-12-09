# Plano de execução no Claude Code

Cada fase tem um prompt pronto para colar no Claude Code. Rode uma fase por vez e revise o
resultado antes de passar para a próxima.

---

## Preparação (uma vez só)

1. Crie a pasta do projeto e coloque nela:
   - `CLAUDE.md` (este kit)
   - `PLANO.md` (este arquivo)
   - `scripts/exportar_helpscout.py` (o script que já usamos)
2. Conecte o Brain ao Claude Code. No terminal, dentro da pasta:
   ```
   claude mcp add --transport http brain <URL-DO-MCP-DO-BRAIN>
   ```
   (peça a URL do MCP do Brain ao time que mantém o brain.exemplo.com.br; se o Brain usar
   outro tipo de conexão, o time vai te passar o comando certo). Confira com `/mcp` dentro do
   Claude Code se o `brain` aparece conectado.
3. Defina a chave do Help Scout no terminal antes de abrir o Claude Code:
   ```
   $env:HELPSCOUT_API_KEY = "sua-chave"
   ```
4. Abra o Claude Code na pasta: `claude`

### Prompt 0: export completo em JSON

```
Leia o CLAUDE.md e o PLANO.md. Adapte scripts/exportar_helpscout.py para também salvar
dados/export/artigos.json com, para cada artigo: id, número, título, slug, URL pública,
coleção, todas as categorias (não só a primeira), HTML completo, status, data de criação,
data da última publicação, visualizações (viewCount) e popularidade. Rode para o site
help.exemplo.com.br e me mostre um resumo: total de artigos, artigos por coleção,
os 20 mais vistos e os 20 com publicação mais antiga.
```

---

## Fase 1: reorganização de pastas e subpastas

```
Fase 1 do PLANO.md. Com base em dados/export/artigos.json e na estrutura de produtos e
funcionalidades que estiver no Brain, proponha uma nova árvore de categorias e subcategorias
para a central (o HubSpot aceita 2 níveis: categoria e subcategoria).

Critérios:
- organizar pela forma como o cliente procura (produto > tarefa), não pela estrutura antiga;
- separar claramente Acme Website, WhatsApp Suite, Shopbot/IA, Integrações e Conta/Planos,
  conforme os produtos que o Brain descreve;
- nenhuma subcategoria com 1 artigo só, sem motivo; nenhuma com mais de ~20;
- apontar artigos duplicados ou sobrepostos e sugerir fusão;
- apontar artigos em mais de uma categoria e escolher a melhor.

Entregue em saida/fase1/:
- arvore_proposta.md (árvore com contagem e justificativa curta de cada categoria);
- mapa_categorias.csv (url_antiga, titulo, categoria_antiga, subcategoria_antiga,
  categoria_nova, subcategoria_nova, acao [manter/mover/fundir/arquivar], observacao).
Pare e me mostre a árvore antes de qualquer outra coisa.
```

**Revisão humana:** ajuste a árvore e o CSV até ficar como você quer. É a decisão mais
importante do projeto, porque todo o resto depende dela.

---

## Fase 2: tópicos clicáveis nos artigos

Antes de rodar, confira no editor de temas do HubSpot, na seção **Article**, se existe opção
nativa de sumário (índice) do artigo. Se existir, a fase 2 se resume a garantir títulos H2/H3
bem estruturados.

```
Fase 2 do PLANO.md. Para cada artigo, padronize a estrutura de títulos e crie um índice
clicável no topo:
- títulos de seção em <h2> e subtítulos em <h3>, cada um com id único em kebab-case,
  sem acento (ex.: id="como-configurar");
- passos que hoje estão como <p><b>1. ...</b></p> viram <h3> quando forem seções de verdade;
- logo após o primeiro parágrafo, inserir um bloco "Neste artigo" com uma lista de links
  âncora (<a href="#id">) para os H2 (e H3, se o artigo for longo);
- artigos com menos de 3 seções não ganham índice;
- não mexer em imagens, vídeos, tabelas e no texto.

Teste em 3 artigos (um curto, um longo, um com tabela) e me mostre o antes e depois do HTML.
Só depois de eu aprovar, aplique em todos e salve em saida/fase2/artigos.json, com um
relatório saida/fase2/relatorio.csv (url, titulo, qtd_secoes, indice_criado, observacao).
```

**Teste no HubSpot:** importe 1 artigo da fase 2 e confira se os links do índice rolam até a
seção. Se o HubSpot remover os `id`, avise o Claude Code para usar outra estratégia.

---

## Fase 3: revisão de conteúdo defasado

```
Fase 3 do PLANO.md. Revise saida/fase2/artigos.json comparando cada artigo com o Brain.
Procure:
- nomes antigos (MarcaAntiga, nomes antigos de planos, funcionalidades renomeadas);
- planos, preços, limites e números diferentes do Brain (use os documentos oficiais de
  preços e números do Brain; nunca use números de memória);
- funcionalidades descritas que não existem mais ou mudaram de lugar no menu;
- links quebrados ou que apontam para a central antiga (help.exemplo.com.br/article/...),
  que devem virar links para o novo caminho do artigo;
- imagens em lh7-rt.googleusercontent.com (links temporários);
- artigos não atualizados há mais de 18 meses com muitas visualizações (prioridade alta).

Entregue saida/fase3/relatorio_defasados.csv com: url, titulo, problema, trecho_atual,
correcao_sugerida, fonte_no_brain, severidade (alta/média/baixa), tipo_correcao
(automatica/manual).

Aplique automaticamente só correções seguras de texto (troca de nome, link interno) e salve
em saida/fase3/artigos.json. Correções de conteúdo (passo a passo, prints de tela, preços)
ficam só sugeridas no relatório para revisão humana. Mostre um resumo por severidade.
```

**Revisão humana:** prints de tela desatualizados o Claude Code não consegue validar. Use o
relatório para priorizar quem refaz os prints.

---

## Fase 4: gaps de artigos

Se possível, coloque em `dados/suporte/` um export dos atendimentos do suporte por categoria
(Produto → Situação → Descrição → Plataforma → Feature → Etapa), com a contagem por tema.
É o melhor indicador de gap real.

```
Fase 4 do PLANO.md. Identifique artigos que faltam na central:
1. liste as funcionalidades, integrações e fluxos que o Brain descreve e cruze com os artigos
   existentes: o que não tem artigo nenhum, ou só tem cobertura parcial;
2. se existir dados/suporte/, cruze os temas mais frequentes dos atendimentos com os artigos:
   tema frequente sem artigo é prioridade alta;
3. considere as dúvidas mais básicas de quem está começando (onboarding) em cada produto.

Entregue saida/fase4/gaps.csv com: titulo_sugerido, categoria, subcategoria, motivo,
evidencia (documento do Brain ou volume de atendimentos), prioridade, roteiro_em_topicos.
Não escreva os artigos ainda. Mostre os 15 gaps de maior prioridade.
```

Depois de aprovar a lista, peça os rascunhos em lote:

```
Escreva os artigos dos gaps de prioridade alta aprovados, usando só informação do Brain,
no mesmo padrão da fase 2 (H2/H3 com id e índice "Neste artigo"). Onde precisar de print de
tela, deixe o marcador [PRINT: descrição do que mostrar]. Salve em saida/fase4/novos.json.
```

---

## Fase 5: montagem e importação no HubSpot

```
Fase 5 do PLANO.md. Monte saida/final/hubspot_import.csv no formato do CLAUDE.md juntando:
saida/fase3/artigos.json com as categorias novas de saida/fase1/mapa_categorias.csv
(respeitando as ações fundir/arquivar) e os artigos novos de saida/fase4/novos.json
(para os novos, deixe URL vazia ou use https://help.exemplo.com.br/article/novo-<slug>).
Gere META_DESCRIPTION com até 155 caracteres a partir do primeiro parágrafo.
Valide: cabeçalho exato, nenhum CATEGORY vazio, nenhum título duplicado, total de linhas.
Gere também saida/final/checklist_revisao.md com os artigos que têm tabela, imagens do Google,
marcadores [PRINT] e correções manuais pendentes.
```

**Importação (manual, no HubSpot):**
1. Apague os 216 rascunhos atuais (ou use a opção "Substituir o conteúdo existente").
2. Configurar ▾ > Importar > Carregamento de arquivo CSV > Help Scout > o CSV final > como Rascunho.
3. Revise pelo checklist e publique.
4. Depois de conectar o domínio help.exemplo.com.br, crie o redirect `/article/*` → `/pt-br/article/*`.

---

## Opcional: atualizar direto pela API do HubSpot

A API de Knowledge Base do HubSpot está em beta e cria artigos só como rascunho; categorias são
somente leitura pela API (precisam existir antes). Para usar, crie um aplicativo privado no
HubSpot com os escopos `cms.knowledge_base.articles.read` e `cms.knowledge_base.articles.write`
(sem `publish`) e defina `$env:HUBSPOT_TOKEN`. Para 216 artigos, o caminho por CSV é mais
simples e já foi testado; a API vale para ajustes pontuais depois.
