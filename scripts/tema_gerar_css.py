"""
Gera saida/tema/estilo_marca_snippet.html: CSS da Central de Ajuda no estilo do PDF da Fase 1
(topo escuro com as ondas azul e verde, rótulos azuis em caixa alta, títulos em dois tons, cartões brancos).

As ondas usam os arquivos oficiais da marca (saida/fase1/assets), reduzidos para 260 px e embutidos em base64:
o link do Brain não carrega fora dele e as ondas aparecem desfocadas, então a versão pequena basta.

Onde colar: Configurações > Conteúdos > Central de Conhecimento > Modelo > "HTML do cabeçalho das páginas da central".
Atenção: o HubSpot interpreta chaves duplas como código; este arquivo não usa chaves duplas.
"""
import base64
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = os.path.join(RAIZ, "saida", "tema")


def uri(nome):
    # Versão de 96 px em base64 (a que está publicada no HubSpot); as ondas ficam desfocadas, então basta.
    with open(os.path.join(TEMA, nome), encoding="ascii") as f:
        return "data:image/jpeg;base64," + f.read().strip()


CSS = r"""<!-- Central de Ajuda Acme: identidade visual no estilo do PDF da Fase 1. Gerado por scripts/tema_gerar_css.py -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
  :root{
    --lds-bg:#FCFCFC; --lds-surface:#FFFFFF; --lds-line:#EDEDED; --lds-line-strong:#E5E5E5;
    --lds-ink:#090806; --lds-ink-muted:#76797E; --lds-text:#4E5A6E; --lds-slate:#697291;
    --lds-blue:#367BF7; --lds-blue-100:#EAF1FE; --lds-night:#04070F;
    --lds-fonte:"Plus Jakarta Sans",-apple-system,"Segoe UI",sans-serif;
  }
  body, body *:not(svg):not(path):not(i):not(code){font-family:var(--lds-fonte) !important}
  body{background:var(--lds-bg) !important; color:var(--lds-text)}

  /* Barra do idioma e cabeçalho */
  header.header .header__top{background:var(--lds-night) !important}
  header.header{background:var(--lds-bg) !important}
  header.header .header__button.button{background:var(--lds-ink) !important; color:#fff !important; border:0 !important;
    border-radius:999px !important; font-weight:700 !important; letter-spacing:-.01em; padding:12px 22px !important;
    transition:transform .2s ease, box-shadow .2s ease}
  header.header .header__button.button:hover{transform:translateY(-2px); box-shadow:0 12px 32px rgba(0,0,0,.14)}

  /* Topo azul e verde (opção B do protótipo, escolhida pelo Matheus em 16/11/2026): fundo-whatsapp-lp-a.jpg
     espelhado, com a película de 15% do guia de marca */
  section.hs-kb-search-input-wrapper{position:relative; isolation:isolate; overflow:hidden;
    background:var(--lds-night) !important; border-radius:40px; margin:16px auto 0 !important;
    width:calc(100% - 32px) !important; max-width:1248px; padding-top:80px !important; padding-bottom:88px !important}
  section.hs-kb-search-input-wrapper::before{content:""; position:absolute; inset:0; z-index:-1; pointer-events:none;
    background:linear-gradient(rgba(9,8,6,.15),rgba(9,8,6,.15)), url("__FUNDO_B__") center / cover no-repeat;
    transform:scaleX(-1)}
  section.hs-kb-search-input-wrapper > *{position:relative; z-index:1}

  /* Selo + título em dois tons */
  section.hs-kb-search-input-wrapper .hs-search-field__label{color:#fff !important; font-weight:700 !important;
    letter-spacing:-.04em !important; line-height:1 !important; font-size:clamp(32px,4.4vw,54px) !important; margin-bottom:28px !important}
  section.hs-kb-search-input-wrapper .hs-search-field__label::before{content:"Central de Ajuda Acme"; display:table;
    margin:0 0 20px; padding:6px 14px 6px 28px; border:1px solid rgba(255,255,255,.4); border-radius:999px;
    background:rgba(255,255,255,.18) radial-gradient(circle at 15px 50%, #fff 0 3.5px, transparent 4px);
    font-size:12px; font-weight:700; letter-spacing:0; line-height:1.4; color:#fff}
  section.hs-kb-search-input-wrapper .hs-search-field__label::after{content:"Encontre a resposta em poucos cliques."; display:block;
    color:rgba(255,255,255,.8)}

  /* Busca em pílula com botão preto */
  section.hs-kb-search-input-wrapper .hs-search-field__bar{background:transparent !important; box-shadow:none}
  /* Busca: linha flexível (rótulo em cima, caixa + lupa na mesma linha, sugestões embaixo).
     A lupa fica presa à caixa, então não desce quando a lista de sugestões abre. */
  section.hs-kb-search-input-wrapper form.hs-search-field__form{display:flex !important; flex-wrap:wrap; align-items:center}
  section.hs-kb-search-input-wrapper .hs-search-field__label{flex:0 0 100%}
  section.hs-kb-search-input-wrapper input.hs-search-field__input{flex:1 1 0; min-width:0; width:auto !important;
    border:0 !important; border-radius:999px !important;
    height:60px !important; padding:0 70px 0 26px !important; font-size:16px !important; color:var(--lds-ink) !important;
    background:#fff !important; box-shadow:0 0 60px rgba(43,134,255,.25), 0 24px 60px -20px rgba(0,0,0,.6)}
  section.hs-kb-search-input-wrapper button.hs-search-field__button{position:relative !important; right:auto !important;
    bottom:auto !important; flex:0 0 46px; margin:0 7px 0 -53px !important;
    background:var(--lds-ink) !important; border:0 !important; border-radius:999px !important; width:46px !important;
    height:46px !important; padding:0 !important}
  section.hs-kb-search-input-wrapper button.hs-search-field__button svg{fill:#fff !important}
  /* Sugestões da busca: cartão branco abaixo da caixa */
  /* O fundo branco fica só nos itens: com o campo vazio, a lista só tem um item oculto (show-for-sr) e nada aparece.
     (Antes o fundo ficava na lista inteira e virava uma barra branca abaixo da busca. O HubSpot descarta :has.) */
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions-container{flex:0 0 100%; margin-top:10px;
    background:transparent !important; border-radius:20px; overflow:hidden; box-shadow:none !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions{background:transparent !important; margin:0 !important;
    padding:0 !important; list-style:none; border:0 !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li{background:#fff !important; color:var(--lds-ink) !important;
    font-size:15px !important; font-weight:500 !important; padding:0 !important; margin:0 !important; border:0 !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li.results-for{color:var(--lds-slate) !important;
    font-weight:600 !important; padding:12px 22px 6px !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li.show-for-sr{padding:0 !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li a{display:block; background:transparent !important;
    color:var(--lds-ink) !important; padding:10px 22px !important; text-decoration:none}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li a:hover{background:var(--lds-blue-100) !important}
  /* A lista de sugestões fica no fluxo (o topo cresce enquanto ela está aberta): o topo tem overflow:hidden
     por causa das ondas, então uma lista flutuante seria cortada na borda dele. */
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions-container{overflow:visible !important; margin-top:12px !important}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions{position:static !important; width:100% !important;
    max-height:none !important; border-radius:20px !important; overflow:hidden !important; box-shadow:0 24px 60px -24px rgba(0,0,0,.6) !important}

  /* Trilha de navegação como rótulo azul em caixa alta (o "eyebrow" do PDF) */
  .hs-kb-breadcrumb-container{margin-top:24px}
  .hs-kb-breadcrumb-container, .hs-kb-breadcrumb-container a, .hs-kb-breadcrumb-container li{color:var(--lds-blue) !important;
    font-size:11px !important; font-weight:700 !important; letter-spacing:.12em !important; text-transform:uppercase}
  .hs-kb-breadcrumb-container a:hover{color:var(--lds-ink) !important}

  /* Títulos */
  h1, h2, h3, h4{color:var(--lds-ink) !important}
  .article-wrapper h1, .hs-kb-content h1{font-weight:700 !important; font-size:clamp(30px,3.4vw,42px) !important;
    line-height:1.05 !important; letter-spacing:-.035em !important}
  .hs-kb-content h2{font-weight:700 !important; font-size:26px !important; line-height:1.15 !important;
    letter-spacing:-.03em !important; margin-top:44px !important}
  .hs-kb-content h3{font-weight:700 !important; font-size:19px !important; line-height:1.2 !important; letter-spacing:-.02em !important}

  /* Texto */
  .hs-kb-content p, .hs-kb-content li{color:var(--lds-text); font-size:16px; line-height:1.7}
  .hs-kb-content b, .hs-kb-content strong{color:var(--lds-ink)}
  .hs-kb-content a{color:var(--lds-blue) !important; text-underline-offset:3px}
  .hs-kb-content img{border-radius:20px; border:1px solid var(--lds-line-strong)}
  .hs-kb-content hr{border:0; border-top:1px solid var(--lds-line); margin:32px 0}
  .hs-kb-content code{background:var(--lds-blue-100); color:var(--lds-ink); border-radius:6px; padding:1px 6px; font-size:.92em}
  .hs-kb-content blockquote{background:var(--lds-blue-100); border:0 !important; border-radius:20px; padding:14px 20px; margin:20px 0; color:var(--lds-text)}

  /* Bloco "Neste artigo" dentro do texto: cartão branco com rótulo azul */
  .neste-artigo{background:var(--lds-surface); border:1px solid var(--lds-line-strong); border-radius:28px; padding:10px 26px 14px; margin:28px 0}
  .neste-artigo > p strong{font-size:11px; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--lds-blue)}
  .neste-artigo ul{margin:0; padding-left:18px}
  .neste-artigo li{line-height:1.6}

  /* Cartões: artigos relacionados e feedback */
  .hs-kb-related-articles li, .hs-kb-feedback{
    background:var(--lds-surface); border:1px solid var(--lds-line-strong) !important; border-radius:28px !important; box-shadow:none !important}

  /* Página inicial: categorias em cartões brancos (como os cartões do PDF) */
  .hs-kb-home-list--tiles{display:grid !important; grid-template-columns:repeat(3,minmax(0,1fr)); gap:20px;
    max-width:1248px; width:calc(100% - 32px); box-sizing:border-box; margin:56px auto 72px !important; padding:0 !important}
  /* Duas linhas de três: produtos em cima, categorias compartilhadas embaixo. No celular, uma coluna. */
  @media (max-width:760px){ .hs-kb-home-list--tiles{grid-template-columns:1fr} }
  .hs-kb-home-list--tiles .hs-kb-home-list__category{width:auto !important; max-width:none !important; margin:0 !important;
    flex:none !important; padding:0 !important; border:0 !important; background:none !important; box-shadow:none !important}
  .hs-kb-home-list__category-link{display:flex !important; flex-direction:column; align-items:flex-start; gap:18px; height:100%;
    box-sizing:border-box; padding:28px !important; background:var(--lds-surface) !important; border:1px solid var(--lds-line-strong) !important;
    border-radius:28px !important; box-shadow:none !important; text-align:left !important; text-decoration:none !important;
    transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease}
  .hs-kb-home-list__category-link:hover{transform:translateY(-3px); border-color:var(--lds-blue) !important;
    box-shadow:0 18px 40px -20px rgba(54,123,247,.45) !important}
  /* Ícone da categoria: vem da biblioteca do HubSpot (Categorias > Editar > Exibição inicial), com a cor definida lá.
     O fundo do quadradinho é a mesma cor a 12%. */
  .hs-kb-home-list__category-link{min-height:0 !important}
  .hs-kb-home-list__icon{position:relative; overflow:hidden; width:52px !important; height:52px !important; margin:0 !important;
    border-radius:16px; background:transparent !important; display:flex !important; align-items:center; justify-content:center}
  .hs-kb-home-list__icon::before{content:""; position:absolute; inset:0; background:currentColor; opacity:.12}
  .hs-kb-home-list__icon-svg{position:relative; display:flex !important; align-items:center; justify-content:center;
    width:100% !important; height:100% !important; line-height:0}
  .hs-kb-home-list__icon svg{width:24px !important; height:24px !important; fill:currentColor !important; margin:0 !important}
  .hs-kb-home-list__empty-icon{width:14px !important; height:14px !important; border-radius:50%; background:currentColor !important; border:0 !important}
  /* Nos três produtos, o ícone da biblioteca dá lugar ao símbolo oficial (guia de marca do Brain), em preto */
  .hs-kb-home-list__category-link[href*="/whatsapp-suite"] .hs-kb-home-list__icon svg,
  .hs-kb-home-list__category-link[href*="/website-suite"] .hs-kb-home-list__icon svg,
  .hs-kb-home-list__category-link[href*="/shopbot"] .hs-kb-home-list__icon svg{visibility:hidden}
  .hs-kb-home-list__category-link[href*="/whatsapp-suite"] .hs-kb-home-list__icon-svg,
  .hs-kb-home-list__category-link[href*="/website-suite"] .hs-kb-home-list__icon-svg,
  .hs-kb-home-list__category-link[href*="/shopbot"] .hs-kb-home-list__icon-svg{background:center / 26px 26px no-repeat}
  .hs-kb-home-list__category-link[href*="/whatsapp-suite"] .hs-kb-home-list__icon-svg{background-image:url("__SIMB_WHATSAPP__")}
  .hs-kb-home-list__category-link[href*="/website-suite"] .hs-kb-home-list__icon-svg{background-image:url("__SIMB_ACME__")}
  .hs-kb-home-list__category-link[href*="/shopbot"] .hs-kb-home-list__icon-svg{background-image:url("__SIMB_SHOPBOT__")}
  .hs-kb-home-list__text{margin:0 !important; padding:0 !important; text-align:left !important}
  .hs-kb-home-list__text__category-title{font-size:20px !important; font-weight:700 !important; letter-spacing:-.02em !important;
    line-height:1.2 !important; color:var(--lds-ink) !important; margin:0 !important}
  .hs-kb-home-list__category-link::after{content:"Ver artigos \2192"; margin-top:8px; font-size:14px; font-weight:700; color:var(--lds-blue)}

  /* Menu lateral de categorias: discreto, sem cartão (o destaque fica com o artigo), ativo em azul */
  aside.hs-kb-sidebar ul.hs-kb-category_accordion_nav_list{list-style:none; margin:0; padding:0}
  aside.hs-kb-sidebar > div > ul.hs-kb-category_accordion_nav_list{background:transparent; border:0; padding:0}
  aside.hs-kb-sidebar .hs-kb-category_accordion_nav_list_item, aside.hs-kb-sidebar .hs-kb-anchor_toggle{background:transparent !important;
    border:0 !important; margin:0 !important; border-radius:14px}
  aside.hs-kb-sidebar a.hs-kb-category-accordion_link{display:block; border:0 !important; border-radius:14px !important;
    background:transparent !important; box-shadow:none !important; color:var(--lds-ink) !important; font-size:15px !important;
    font-weight:600 !important; padding:10px 14px !important; text-decoration:none !important}
  aside.hs-kb-sidebar ul ul a.hs-kb-category-accordion_link{color:var(--lds-slate) !important; font-size:14px !important;
    font-weight:500 !important; padding:8px 14px 8px 26px !important}
  aside.hs-kb-sidebar .hs-kb-anchor_toggle:hover, aside.hs-kb-sidebar ul ul a.hs-kb-category-accordion_link:hover{background:var(--lds-blue-100) !important}
  aside.hs-kb-sidebar a.hs-kb-category-accordion_link:hover{color:var(--lds-blue) !important}
  aside.hs-kb-sidebar .hs-kb-anchor_toggle--active{background:var(--lds-blue-100) !important}
  aside.hs-kb-sidebar .hs-kb-anchor_toggle--active > a.hs-kb-category-accordion_link{color:var(--lds-blue) !important}
  /* Opção B do protótipo do menu (18/11/2026): sem a linha do tema ao lado da seta; contorno só no teclado */
  aside.hs-kb-sidebar{border-right:0 !important; border-left:0 !important}
  aside.hs-kb-sidebar a:focus, aside.hs-kb-sidebar input:focus{outline:none !important}
  aside.hs-kb-sidebar a:focus-visible{outline:2px solid var(--lds-blue) !important; outline-offset:2px}
  aside.hs-kb-sidebar input:focus-visible + .hs-kb-anchor_toggle{outline:2px solid var(--lds-blue); outline-offset:2px}

  /* Página da categoria: cada subcategoria em um cartão branco */
  .hs-kb-category-listing, .hs-kb-subcategory-listing{border:0 !important}
  .hs-kb-subcategory-listing h2{font-size:13px !important; font-weight:700 !important; letter-spacing:.12em !important;
    text-transform:uppercase; color:var(--lds-blue) !important; margin:36px 0 12px !important}
  ul.hs-kb-category-article-list{background:var(--lds-surface); border:1px solid var(--lds-line-strong) !important;
    border-radius:28px; padding:8px 0 !important; margin:0 !important; list-style:none}
  ul.hs-kb-category-article-list li{border:0 !important; border-top:1px solid var(--lds-line) !important; margin:0 !important; padding:0 !important}
  ul.hs-kb-category-article-list li:first-child{border-top:0 !important}
  a.hs-kb-category-article-list__link{display:block; padding:14px 24px !important; color:var(--lds-ink) !important;
    font-weight:600 !important; font-size:16px !important; text-decoration:none !important}
  a.hs-kb-category-article-list__link:hover{color:var(--lds-blue) !important}

  /* Rodapé */
  footer.footer{background:var(--lds-bg) !important; border-top:1px solid var(--lds-line); color:var(--lds-slate) !important}

  /* ===== Ajustes do feedback do o time (16/11/2026) ===== */

  /* Alinhamento: logo, topo, conteúdo e rodapé partem da mesma margem (coluna de até 1248 px) */
  header.header .header__top, header.header .header__bottom{padding-left:0 !important; padding-right:0 !important}
  header.header .header__wrapper, footer .footer__bottom, .hs-kb-content-wrapper--responsive-spacing{max-width:1248px !important;
    width:calc(100% - 32px) !important; margin-left:auto !important; margin-right:auto !important;
    padding-left:0 !important; padding-right:0 !important; box-sizing:border-box}
  .hs-kb-breadcrumb-container{max-width:none !important}

  /* Fora da página inicial (artigo, categoria, busca): sem o topo grande; busca pequena no canto do cabeçalho.
     Só a página inicial tem a classe hs-knowledge-listing-page no body. */
  body:not(.hs-knowledge-listing-page) header.header{position:relative}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper{position:absolute !important; z-index:40; top:24px;
    right:calc(max(16px, (100% - 1248px) / 2) + 190px); width:340px !important; max-width:none; margin:0 !important;
    padding:0 !important; background:transparent !important; border-radius:0; overflow:visible; isolation:auto}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper::before{display:none}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper *{max-width:none}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper .hs_cos_wrapper,
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper .hs-search-field{margin:0 !important; padding:0 !important; width:100% !important}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper .hs-search-field__label{position:absolute !important;
    width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); margin:0 !important}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper input.hs-search-field__input{height:44px !important;
    padding:0 50px 0 18px !important; font-size:14px !important; border:1px solid var(--lds-line-strong) !important; box-shadow:none;
    box-sizing:border-box}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper input.hs-search-field__input:focus{border-color:var(--lds-blue) !important;
    outline:0; box-shadow:0 0 0 4px var(--lds-blue-100)}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper button.hs-search-field__button{flex:0 0 34px;
    width:34px !important; height:34px !important; margin:0 5px 0 -39px !important}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper button.hs-search-field__button svg{width:14px; height:14px}
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper .hs-search-field__suggestions-container{margin-top:8px !important}
  /* Sem borda na lista: vazia, ela tem altura zero e a borda virava uma linha embaixo da busca */
  body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper .hs-search-field__suggestions{
    box-shadow:0 14px 36px -8px rgba(9,8,6,.25) !important}
  /* Telas menores: a busca desce para uma linha própria, abaixo do cabeçalho */
  @media (max-width:900px){
    body:not(.hs-knowledge-listing-page) section.hs-kb-search-input-wrapper{position:relative !important; top:auto; right:auto;
      width:calc(100% - 32px) !important; margin:4px auto 0 !important}
  }

  /* Sugestões da busca: abrem com um leve deslize */
  @keyframes lds-surgir{from{opacity:0; transform:translateY(-6px)} to{opacity:1; transform:none}}
  section.hs-kb-search-input-wrapper .hs-search-field__suggestions li{animation:lds-surgir .2s ease-out both}

  /* Página do artigo: menu discreto à esquerda, artigo num bloco branco; à direita, espaço para o índice "Neste artigo" */
  .hs-kb-content-wrapper--sidebar{display:flex !important; flex-direction:row !important; gap:32px; align-items:flex-start}
  .hs-kb-content-wrapper--sidebar > aside.hs-kb-sidebar{order:-1; flex:0 0 232px; width:232px !important; max-width:none;
    margin:0 !important; padding:0 !important}
  .hs-kb-content-wrapper--sidebar > .hs-kb-content{flex:1 1 auto; min-width:0; width:auto !important; max-width:none;
    margin:0 !important; background:var(--lds-surface); border:1px solid var(--lds-line-strong); border-radius:28px;
    padding:48px 56px !important; box-sizing:border-box}
  @media (min-width:1200px){ .hs-kb-content-wrapper--sidebar{padding-right:264px !important} }
  @media (max-width:900px){
    .hs-kb-content-wrapper--sidebar{flex-direction:column !important}
    .hs-kb-content-wrapper--sidebar > aside.hs-kb-sidebar{order:1; flex:none; width:100% !important}
    .hs-kb-content-wrapper--sidebar > .hs-kb-content{width:100% !important; padding:28px 22px !important}
  }

  /* Página de categoria (o body não tem hs-content-id): sem o bloco branco em volta, pois as listas já são cartões,
     e sem a faixa reservada ao índice */
  body:not([class*="hs-content-id-"]) .hs-kb-content-wrapper--sidebar{padding-right:0 !important}
  body:not([class*="hs-content-id-"]) .hs-kb-content-wrapper--sidebar > .hs-kb-content{background:transparent; border:0; padding:0 !important}

  /* "Esse artigo foi útil?": linha discreta no fim do artigo, com botões menores */
  .hs-kb-feedback{background:transparent !important; border:0 !important; border-top:1px solid var(--lds-line) !important;
    border-radius:0 !important; margin:48px 0 0 !important; padding:24px 0 0 !important}
  .hs-kb-feedback hr{display:none}
  #ka-feedback-rating-input-wrapper{display:flex !important; align-items:center; flex-wrap:wrap; gap:12px 20px}
  /* O HubSpot põe borda em cima e embaixo da pergunta: eram as linhas a mais */
  #ka-feedback-rating-input-wrapper, #ka-feedback-post-submit-message{border:0 !important; padding:0 !important; margin:0 !important}
  .hs-kb-feedback button span, .ka-feedback-label-light{font-size:14px !important}
  #ka-feedback-post-submit-message span{color:var(--lds-text) !important}
  .ka-feedback-rating-question, .ka-feedback-rating-buttons{margin:0 !important; padding:0 !important}
  .ka-feedback-rating-question span{color:var(--lds-ink) !important; font-size:15px !important; font-weight:600 !important}
  .ka-feedback-rating-buttons{display:flex; gap:8px}
  button.ka-feedback-rating-button, button.ka-feedback-submit-button{background:var(--lds-surface) !important; color:var(--lds-ink) !important;
    border:1px solid var(--lds-line-strong) !important; border-radius:999px !important; padding:7px 20px !important; min-width:0 !important;
    height:auto !important; font-size:14px !important; font-weight:600 !important; line-height:1.4 !important; margin:0 !important;
    box-shadow:none !important; transition:border-color .15s, color .15s}
  button.ka-feedback-rating-button:hover, button.ka-feedback-submit-button:hover{border-color:var(--lds-blue) !important; color:var(--lds-blue) !important}

  /* ===== Segunda rodada do o time (17/11/2026) ===== */
  /* Sem a faixa do idioma: a central só tem português, o seletor não tinha opção */
  header.header .header__top{display:none !important}
  /* Logo novo (o mesmo do site, acme-logo-v2.webp) no lugar do PNG antigo, no cabeçalho e no rodapé */
  .header__logo-image, .footer__bottom--left img.hs-image-widget{object-fit:contain; object-position:-9999px 0;
    background:url("https://exemplo.com.br/img/acme-logo-v2.webp") left center / contain no-repeat}
  /* Página de categoria: menos espaço entre o título e a primeira subcategoria */
  .hs-kb-category-listing{margin-bottom:0 !important; padding-bottom:0 !important}
  .hs-kb-category-listing h1{margin-bottom:0 !important}
  .hs-kb-category-listing + .hs-kb-subcategory-listing h2{margin-top:28px !important}
  /* Vídeos incorporados com largura fixa (ex.: Loom de 640 px) causavam rolagem lateral no artigo */
  .hs-kb-content iframe{max-width:100% !important}
  .hs-kb-content iframe[src*="loom.com"], .hs-kb-content iframe[src*="youtube"], .hs-kb-content iframe[src*="vimeo"]{
    width:100% !important; height:auto !important; aspect-ratio:16/9}

  /* ===== Blocos visuais nos tutoriais (piloto no artigo 329, 17/11/2026; HTML em scripts/blocos_329.py) ===== */
  .hs-kb-content .lds-aviso{background:var(--lds-blue-100); border-radius:20px; padding:16px 20px 16px 56px; margin:24px 0;
    position:relative}
  .hs-kb-content .lds-aviso::before{content:"i"; position:absolute; left:18px; top:18px; width:26px; height:26px; border-radius:50%;
    background:var(--lds-blue); color:#fff; font-weight:800; font-style:italic; font-size:14px; line-height:26px; text-align:center}
  .hs-kb-content .lds-aviso p{margin:0 0 4px; font-size:15px; line-height:1.6}
  .hs-kb-content .lds-aviso p:last-child{margin:0}
  .hs-kb-content p.lds-contagem{display:inline-block; margin:-6px 0 16px; font-size:12px; font-weight:700; line-height:1.4;
    color:#00876A; background:#E6FAF4; border-radius:999px; padding:3px 10px}
  .hs-kb-content .lds-grade{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; margin:0 0 8px}
  @media (max-width:1100px){ .hs-kb-content .lds-grade{grid-template-columns:1fr} }
  .hs-kb-content .lds-modelo{border:1px solid var(--lds-line-strong); border-radius:20px; padding:16px; background:#fff;
    display:flex; flex-direction:column; gap:12px; min-width:0}
  .hs-kb-content .lds-modelo-topo{display:flex; align-items:flex-start; gap:8px; min-width:0}
  .hs-kb-content .lds-num{flex:0 0 26px; height:26px; border-radius:8px; background:#E6FAF4; color:#00876A;
    font-size:12px; font-weight:800; line-height:26px; text-align:center}
  .hs-kb-content code.lds-nome{background:none !important; border:0 !important; box-shadow:none !important; padding:4px 0 0 !important;
    border-radius:0; font-family:var(--lds-fonte) !important; font-size:13px !important; font-weight:700; color:var(--lds-ink);
    line-height:1.4; min-width:0}
  .hs-kb-content .lds-copiar{margin-left:auto; flex:none; width:28px; height:28px; display:grid; place-items:center; padding:0;
    background:#fff; color:var(--lds-ink); border:1px solid var(--lds-line-strong); border-radius:999px; cursor:pointer}
  .hs-kb-content .lds-copiar:hover{border-color:var(--lds-blue); color:var(--lds-blue)}
  .hs-kb-content .lds-copiar.lds-ok{border-color:#02CF9C; color:#00876A}
  .hs-kb-content p.lds-campo{margin:0; font-size:14px; line-height:1.4; color:var(--lds-ink); font-weight:600}
  .hs-kb-content p.lds-campo span{display:block; font-size:11px; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
    color:var(--lds-slate); margin-bottom:2px}
  .hs-kb-content .lds-wa{background:#EFEAE2; border-radius:16px; padding:14px 14px 12px; flex:1}
  .hs-kb-content .lds-wa-balao{background:#fff; border-radius:4px 12px 12px 12px; padding:8px 10px;
    box-shadow:0 1px .5px rgba(11,20,26,.13)}
  .hs-kb-content .lds-wa-balao p{margin:0 0 4px; font-size:14px; line-height:1.45; color:#111B21}
  .hs-kb-content .lds-wa-balao p:last-child{margin:0}
  .hs-kb-content .lds-wa-botoes{display:flex; flex-direction:column; gap:4px; margin-top:4px}
  .hs-kb-content .lds-wa-botao{display:block; background:#fff; border-radius:10px; box-shadow:0 1px .5px rgba(11,20,26,.13);
    text-align:center; padding:8px; font-size:14px; font-weight:600; color:#027EB5}
  .hs-kb-content .lds-var{display:inline-block; background:#E6FAF4; color:#00876A; border-radius:6px; padding:0 5px;
    font-size:.92em; font-weight:700; line-height:1.5}
</style>
<script>
  /* Menu lateral: clicar no nome da categoria abre e fecha as subcategorias, como a seta (antes levava à página da categoria) */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("aside.hs-kb-sidebar .hs-kb-anchor_toggle > a.hs-kb-category-accordion_link");
    if (!a) return;
    var li = a.closest("li");
    var caixa = li && li.querySelector(":scope > input[type='checkbox']");
    if (!caixa) return;
    e.preventDefault();
    caixa.click();
  }, true);

  /* Cartões de modelo (blocos visuais): botão para copiar o nome do modelo */
  document.addEventListener("DOMContentLoaded", function () {
    var icone = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/>' +
      '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>';
    document.querySelectorAll(".lds-modelo-topo").forEach(function (topo) {
      var nome = topo.querySelector(".lds-nome");
      if (!nome) return;
      var b = document.createElement("button");
      b.type = "button"; b.className = "lds-copiar"; b.title = "Copiar nome"; b.setAttribute("aria-label", "Copiar nome do modelo");
      b.innerHTML = icone;
      b.addEventListener("click", function () {
        try { navigator.clipboard.writeText(nome.textContent.trim()); } catch (e) {}
        b.classList.add("lds-ok"); b.title = "Copiado";
        setTimeout(function () { b.classList.remove("lds-ok"); b.title = "Copiar nome"; }, 1500);
      });
      topo.appendChild(b);
    });
  });
</script>
"""

def simbolo_preto(nome, cores):
    """Símbolo oficial (saida/fase1/assets) com as cores da marca trocadas por preto #090806, em data URI."""
    with open(os.path.join(RAIZ, "saida", "fase1", "assets", nome), encoding="utf-8") as f:
        svg = f.read()
    for c in cores:  # cada cor vem com aspas, ex.: '"#02CF9C"'
        svg = svg.replace(c, '"#090806"')
    svg = re.sub(r"<!--.*?-->|<\?xml.*?\?>|<defs>.*?</defs>", "", svg, flags=re.S)
    svg = re.sub(r"<(title|desc)>.*?</\1>", "", svg, flags=re.S)
    svg = re.sub(r">\s+<", "><", svg).strip()
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def jpg(caminho):
    with open(os.path.join(RAIZ, caminho), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")


# Fundo da opção B: versão de 480 px (6 KB) de fundo-whatsapp-lp-a.jpg; é um degradê, então ampliada não perde qualidade visível.
saida = (CSS.replace("__FUNDO_B__", jpg(os.path.join("saida", "tema", "fundo-whatsapp-lp-a-480.jpg")))
         .replace("__SIMB_WHATSAPP__", simbolo_preto("whatsapp-simbolo.svg", ['"#02CF9C"']))
         .replace("__SIMB_ACME__", simbolo_preto("acme-simbolo.svg",
                  ['"url(#linearGradient-1)"', '"url(#linearGradient-2)"', '"url(#linearGradient-3)"', '"url(#linearGradient-4)"']))
         .replace("__SIMB_SHOPBOT__", simbolo_preto("shopbot-simbolo.svg", ['"#007FFF"'])))
assert "__SIMB" not in saida
assert "{{" not in saida and "{%" not in saida
open(os.path.join(TEMA, "estilo_marca_snippet.html"), "w", encoding="utf-8").write(saida)
print(f"ok: {len(saida)} caracteres")
