// Corrige os links internos das versões EN/ES da central (02/12/2026).
// Rodar no console de app.hubspot.com depois de montar window.__MAP = {númeroPT: {"en-us": "article/...", "es": "article/..."}}.
// - /article/N-... (antigo, ?hsLang=pt-br) -> https://help.exemplo.com.br/<idioma>/<path da variante>
// - 46 -> 312 e 12 -> 33 (artigos antigos apagados); 110 e 125 sem equivalente: tira o link e mantém o texto
// - category/52 e collection/217 -> categoria Website Suite no idioma
// - tira ?hsLang=pt-br dos outros links
// - link cujo texto é a própria URL antiga: troca também o texto
// window.__preco: artigo 112 sem o preço em R$, com contato por e-mail (pedido do Matheus em 02/12/2026)

window.__fix0 = function (body, L) {
  const MAP = window.__MAP; const log = { art: 0, rem: 0, cat: 0, hs: 0, miss: [] }; const B = "https://help.exemplo.com.br/";
  body = body.replace(/<a\b([^>]*?)\bhref="(?:https?:\/\/help\.acme\.com\.br)?\/(?:pt-br\/)?article\/(\d+)-[^"#?]*(?:\?[^"#]*)?(#[^"]*)?"([^>]*)>([\s\S]*?)<\/a>/g,
    (m, pre, num, hash, post, inner) => {
      if (num === "110" || num === "125") { log.rem++; return inner; }
      const k = { "46": "312", "12": "33" }[num] || num; const p = MAP[k] && MAP[k][L];
      if (!p) { log.miss.push(num); return m; }
      log.art++; return "<a" + pre + 'href="' + B + L + "/" + p + (hash || "") + '"' + post + ">" + inner + "</a>";
    });
  const CAT = { "category/52": { "en-us": "website-suite#create-and-edit-the-flow", es: "website-suite#crear-y-editar-el-flujo" },
    "collection/217": { "en-us": "website-suite#ai-agent-and-live-chat", es: "website-suite#agente-de-ia-y-live-chat" } };
  body = body.replace(/href="https?:\/\/help\.acme\.com\.br\/(category\/52|collection\/217)-[^"]*"/g, (m, c) => { log.cat++; return 'href="' + B + L + "/" + CAT[c][L] + '"'; });
  body = body.replace(/(href="[^"]*?)(?:\?hsLang=pt-br(?=["#])|\?hsLang=pt-br&(?:amp;)?|&(?:amp;)?hsLang=pt-br(?=["#&]))/g,
    (m, a) => { log.hs++; return a + (m.includes("?hsLang=pt-br&") ? "?" : ""); });
  return [body, log];
};

window.__fix = function (body, L) {
  const MAP = window.__MAP; const B = "https://help.exemplo.com.br/";
  body = body.replace(/<a\b([^>]*?)\bhref="(?:https?:\/\/help\.acme\.com\.br)?\/(?:pt-br\/)?article\/(\d+)-[^"#?]*(?:\?[^"#]*)?(#[^"]*)?"([^>]*)>(\s*https?:\/\/help\.acme\.com\.br\/article\/[^<]*?\s*)<\/a>/g,
    (m, pre, num, hash, post) => {
      const k = { "46": "312", "12": "33" }[num] || num; const p = MAP[k] && MAP[k][L]; if (!p) return m;
      const u = B + L + "/" + p + (hash || ""); return "<a" + pre + 'href="' + u + '"' + post + ">" + u + "</a>";
    });
  return window.__fix0(body, L);
};

window.__preco = function (b, L) {
  if (L === "en-us") {
    b = b.split("How much does it cost and how do I get it?").join("How do I get it?");
    b = b.replace(/<p>The feature is enabled per salesperson;[\s\S]*?<\/p>\s*<p>To purchase it,[\s\S]*?comercial\.menezes@acme\.com\.br<\/a>\.<\/p>/,
      '<p>The feature is enabled per salesperson. For pricing and to purchase it, contact our team by email: <a href="mailto:comercial@exemplo.com.br">comercial@exemplo.com.br</a>.</p>');
  } else {
    b = b.split("¿Cuánto cuesta y cómo se contrata?").join("¿Cómo se contrata?");
    b = b.replace(/<p>La funcionalidad se habilita por vendedor;[\s\S]*?<\/p>\s*<p>Para contratarla,[\s\S]*?comercial\.menezes@acme\.com\.br<\/a>\.<\/p>/,
      '<p>La funcionalidad se habilita por vendedor. Para conocer los valores y contratarla, comunícate con nuestro equipo por correo: <a href="mailto:comercial@exemplo.com.br">comercial@exemplo.com.br</a>.</p>');
  }
  return [b];
};
