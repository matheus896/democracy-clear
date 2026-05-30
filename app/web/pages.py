import json

PAGE_CSS = """
:root {
  --verde: #1a7a5e; --verde-claro: #e6f4f0; --verde-medio: #4db892;
  --amarelo: #f5c842; --amarelo-claro: #fef9e7; --azul: #2563eb; --azul-claro: #eff6ff;
  --coral: #e85c3a; --coral-claro: #fef0ec; --roxo: #6c47d4; --roxo-claro: #f3f0fb;
  --cinza-bg: #f8f7f4; --cinza-borda: #e5e2da; --texto: #1a1a18; --texto-muted: #6b6b63;
  --branco: #ffffff;
  --font-display: 'Fraunces', Georgia, serif; --font-body: 'DM Sans', system-ui, sans-serif;
  --radius: 16px; --radius-sm: 10px;
  --shadow: 0 2px 12px rgba(0,0,0,0.07); --shadow-hover: 0 6px 24px rgba(0,0,0,0.13);
  --fs-base: 16px;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: var(--font-body); font-size: var(--fs-base); color: var(--texto);
  background: var(--cinza-bg); line-height: 1.65; transition: background 0.3s, color 0.3s;
}
body.alto-contraste {
  --verde: #00e676; --verde-claro: #003311; --amarelo: #ffe033; --amarelo-claro: #2a2000;
  --azul: #4fc3f7; --azul-claro: #002244; --coral: #ff7043; --coral-claro: #2a0a00;
  --roxo: #ce93d8; --roxo-claro: #1a0033; --cinza-bg: #111111; --cinza-borda: #444;
  --texto: #ffffff; --texto-muted: #aaaaaa; --branco: #1a1a1a; background: #111; color: #fff;
}
.a11y-bar {
  background: var(--branco); border-bottom: 1px solid var(--cinza-borda); padding: 8px 24px;
  display: flex; justify-content: flex-end; gap: 10px; flex-wrap: wrap; align-items: center;
  position: sticky; top: 0; z-index: 100;
}
.a11y-bar span { font-size: 13px; color: var(--texto-muted); margin-right: 4px; }
.a11y-btn {
  background: var(--cinza-bg); border: 1.5px solid var(--cinza-borda); border-radius: 8px;
  padding: 5px 12px; font-family: var(--font-body); font-size: 13px; font-weight: 500;
  cursor: pointer; color: var(--texto); transition: all 0.2s;
}
.a11y-btn:hover { background: var(--verde-claro); border-color: var(--verde); color: var(--verde); }
.a11y-btn.ativo { background: var(--verde); color: #fff; border-color: var(--verde); }
.hero { background: var(--branco); border-bottom: 1px solid var(--cinza-borda); padding: 64px 24px 56px; text-align: center; }
.hero-badge {
  display: inline-flex; align-items: center; gap: 8px; background: var(--verde-claro);
  color: var(--verde); font-size: 13px; font-weight: 600; letter-spacing: 0.04em;
  padding: 6px 16px; border-radius: 99px; margin-bottom: 24px; text-transform: uppercase;
}
.hero h1 { font-family: var(--font-display); font-size: clamp(2.4rem, 6vw, 4rem); font-weight: 700; color: var(--texto); line-height: 1.1; margin-bottom: 16px; }
.hero h1 em { color: var(--verde); font-style: italic; }
.hero .slogan { font-family: var(--font-display); font-size: clamp(1.1rem, 2.5vw, 1.35rem); color: var(--texto-muted); font-style: italic; font-weight: 400; margin-bottom: 20px; }
.hero .descricao { max-width: 600px; margin: 0 auto 40px; font-size: 16px; color: var(--texto-muted); line-height: 1.7; }
.input-area { max-width: 760px; margin: 0 auto; background: var(--cinza-bg); border: 2px solid var(--cinza-borda); border-radius: var(--radius); overflow: hidden; transition: border-color 0.2s, box-shadow 0.2s; }
.input-area:focus-within { border-color: var(--verde); box-shadow: 0 0 0 4px rgba(26,122,94,0.12); }
.input-area textarea { width: 100%; min-height: 140px; border: none; background: transparent; padding: 20px 24px 12px; font-family: var(--font-body); font-size: 15px; color: var(--texto); resize: vertical; outline: none; line-height: 1.6; }
.input-area textarea::placeholder { color: var(--texto-muted); opacity: 0.7; }
.input-footer { display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; border-top: 1px solid var(--cinza-borda); gap: 12px; flex-wrap: wrap; }
.input-hint { font-size: 13px; color: var(--texto-muted); }
.btn-principal { background: var(--verde); color: #fff; border: none; border-radius: 10px; padding: 13px 28px; font-family: var(--font-body); font-size: 15px; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: 8px; transition: background 0.2s, transform 0.15s; }
.btn-principal:hover { background: #155e49; transform: translateY(-1px); }
.btn-principal:active { transform: translateY(0); }
.btn-principal:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
.btn-principal svg { width: 18px; height: 18px; }
section { padding: 72px 24px; }
.container { max-width: 1000px; margin: 0 auto; }
.secao-label { font-size: 12px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: var(--verde); margin-bottom: 12px; }
.secao-titulo { font-family: var(--font-display); font-size: clamp(1.6rem, 3.5vw, 2.2rem); font-weight: 700; color: var(--texto); line-height: 1.2; margin-bottom: 16px; }
.secao-subtitulo { font-size: 16px; color: var(--texto-muted); max-width: 580px; line-height: 1.7; margin-bottom: 40px; }
.sec-importa { background: var(--branco); border-top: 1px solid var(--cinza-borda); border-bottom: 1px solid var(--cinza-borda); }
.importa-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-top: 32px; }
.importa-card { background: var(--cinza-bg); border: 1.5px solid var(--cinza-borda); border-radius: var(--radius); padding: 24px; transition: box-shadow 0.2s, transform 0.2s; }
.importa-card:hover { box-shadow: var(--shadow-hover); transform: translateY(-2px); }
.importa-card .icone { width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 22px; margin-bottom: 16px; }
.ic-verde { background: var(--verde-claro); color: var(--verde); }
.ic-amarelo { background: var(--amarelo-claro); color: #b8860b; }
.ic-coral { background: var(--coral-claro); color: var(--coral); }
.ic-roxo { background: var(--roxo-claro); color: var(--roxo); }
.ic-azul { background: var(--azul-claro); color: var(--azul); }
.importa-card h3 { font-size: 15px; font-weight: 600; margin-bottom: 8px; }
.importa-card p { font-size: 14px; color: var(--texto-muted); line-height: 1.6; }
.sec-como { background: var(--verde); }
.sec-como .secao-label { color: var(--verde-medio); }
.sec-como .secao-titulo { color: #fff; }
.sec-como .secao-subtitulo { color: rgba(255,255,255,0.75); }
.fluxo { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 4px; margin-top: 32px; }
.fluxo-item { background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); border-radius: var(--radius); padding: 28px 20px; text-align: center; color: #fff; position: relative; }
.fluxo-item .num { font-family: var(--font-display); font-size: 2.5rem; font-weight: 700; color: rgba(255,255,255,0.25); line-height: 1; margin-bottom: 12px; }
.fluxo-item .emoji { font-size: 28px; margin-bottom: 12px; }
.fluxo-item h3 { font-size: 15px; font-weight: 600; margin-bottom: 6px; }
.fluxo-item p { font-size: 13px; color: rgba(255,255,255,0.7); }
.sec-a11y { background: var(--cinza-bg); }
.a11y-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-top: 32px; }
.a11y-card { background: var(--branco); border: 1.5px solid var(--cinza-borda); border-radius: var(--radius); padding: 24px 20px; display: flex; flex-direction: column; align-items: flex-start; gap: 10px; transition: box-shadow 0.2s, transform 0.2s; }
.a11y-card:hover { box-shadow: var(--shadow-hover); transform: translateY(-2px); }
.a11y-card .a11y-icone { font-size: 28px; }
.a11y-card h3 { font-size: 15px; font-weight: 600; }
.a11y-card p { font-size: 13px; color: var(--texto-muted); line-height: 1.6; }
.sec-impacto { background: var(--branco); border-top: 1px solid var(--cinza-borda); border-bottom: 1px solid var(--cinza-borda); }
.impacto-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: center; margin-top: 32px; }
@media(max-width: 640px) { .impacto-grid { grid-template-columns: 1fr; } }
.stat-box { background: var(--verde-claro); border: 2px solid var(--verde); border-radius: var(--radius); padding: 28px 24px; text-align: center; margin-bottom: 16px; }
.stat-box .stat-num { font-family: var(--font-display); font-size: 3rem; font-weight: 700; color: var(--verde); line-height: 1; margin-bottom: 6px; }
.stat-box p { font-size: 14px; color: var(--verde); font-weight: 500; }
.impacto-texto h3 { font-size: 1.2rem; font-weight: 600; margin-bottom: 12px; font-family: var(--font-display); }
.impacto-texto p { font-size: 15px; color: var(--texto-muted); margin-bottom: 12px; line-height: 1.7; }
.tag-lista { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
.tag { background: var(--verde-claro); color: var(--verde); font-size: 13px; font-weight: 600; padding: 5px 14px; border-radius: 99px; border: 1px solid rgba(26,122,94,0.2); }
.sec-resultado { background: var(--cinza-bg); display: none; }
.sec-resultado.visivel { display: block; }
.resultado-header { display: flex; align-items: center; gap: 12px; margin-bottom: 32px; flex-wrap: wrap; }
.resultado-header h2 { font-family: var(--font-display); font-size: 1.6rem; font-weight: 700; }
.resultado-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }
.card-resultado { background: var(--branco); border: 1.5px solid var(--cinza-borda); border-radius: var(--radius); padding: 24px; transition: box-shadow 0.2s; }
.card-resultado:hover { box-shadow: var(--shadow-hover); }
.card-resultado.destaque { border-color: var(--verde); }
.card-header { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.card-header .ic { font-size: 20px; }
.card-header h3 { font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--texto-muted); }
.card-resultado p, .card-resultado li { font-size: 15px; line-height: 1.7; color: var(--texto); }
.card-resultado ul { padding-left: 18px; }
.card-resultado li { margin-bottom: 6px; }
.termo-item { margin-bottom: 12px; }
.termo-item strong { font-size: 14px; font-weight: 700; display: block; margin-bottom: 3px; }
.termo-item span { font-size: 14px; color: var(--texto-muted); }
.alerta-item { background: #fff8e1; border-left: 3px solid var(--amarelo); border-radius: 0 8px 8px 0; padding: 10px 14px; margin-bottom: 10px; }
body.alto-contraste .alerta-item { background: #2a1a00; border-left-color: var(--amarelo); }
.alerta-item strong { font-size: 14px; display: block; color: #8a6000; }
body.alto-contraste .alerta-item strong { color: var(--amarelo); }
.alerta-item span { font-size: 13px; color: #6b4f00; }
body.alto-contraste .alerta-item span { color: #c8a000; }
.pergunta-item { display: flex; gap: 12px; margin-bottom: 12px; align-items: flex-start; }
.pergunta-num { background: var(--roxo-claro); color: var(--roxo); width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; flex-shrink: 0; margin-top: 2px; }
.card-resultado.card-video { background: linear-gradient(135deg, var(--verde-claro), var(--azul-claro)); border-color: var(--verde); grid-column: 1 / -1; }
body.alto-contraste .card-resultado.card-video { background: #001a10; }
.roteiro-texto { font-size: 15px; line-height: 1.8; color: var(--texto); white-space: pre-wrap; }
.video-area { margin-top: 16px; }
.btn-video { background: var(--verde); color: #fff; border: none; border-radius: 12px; padding: 12px 20px; font-family: var(--font-body); font-size: 15px; font-weight: 600; cursor: pointer; transition: filter 0.15s; }
.btn-video:hover { filter: brightness(1.08); }
.btn-video:disabled { opacity: 0.6; cursor: default; }
.video-aviso { margin: 12px 0 0; font-size: 14px; color: var(--texto); }
#video-player video { width: 100%; max-width: 640px; margin-top: 12px; border-radius: 12px; display: block; }
.btn-audio { background: var(--verde); color: #fff; border: none; border-radius: 10px; padding: 10px 20px; font-family: var(--font-body); font-size: 14px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; transition: background 0.2s; }
.btn-audio:hover { background: #155e49; }
.btn-copiar { background: var(--cinza-bg); color: var(--texto); border: 1.5px solid var(--cinza-borda); border-radius: 10px; padding: 10px 18px; font-family: var(--font-body); font-size: 14px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; transition: all 0.2s; }
.btn-copiar:hover { background: var(--verde-claro); border-color: var(--verde); color: var(--verde); }
.loading-state { text-align: center; padding: 48px 24px; display: none; }
.loading-state.visivel { display: block; }
.spinner { width: 40px; height: 40px; border: 3px solid var(--cinza-borda); border-top-color: var(--verde); border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 16px; }
@keyframes spin { to { transform: rotate(360deg); } }
.loading-state p { color: var(--texto-muted); font-size: 15px; }
.erro-state { text-align: center; padding: 48px 24px; display: none; max-width: 600px; margin: 0 auto; }
.erro-state.visivel { display: block; }
.erro-state .erro-icone { font-size: 44px; margin-bottom: 12px; }
.erro-state h3 { font-family: var(--font-display); font-size: 1.4rem; margin-bottom: 10px; }
.erro-state p { color: var(--texto-muted); margin-bottom: 20px; }
footer { background: var(--texto); color: rgba(255,255,255,0.6); text-align: center; padding: 28px 24px; font-size: 13px; }
footer strong { color: rgba(255,255,255,0.9); }
.hackathon-banner { background: linear-gradient(135deg, #1a1a18 0%, #1a3d2e 100%); color: #fff; text-align: center; padding: 14px 24px; font-size: 13px; font-weight: 500; }
.hackathon-banner span { color: var(--verde-medio); font-weight: 700; }
body.alto-contraste .hackathon-banner { background: #000; }
@media(max-width: 640px) { section { padding: 48px 16px; } .hero { padding: 48px 16px 40px; } .a11y-bar { padding: 8px 16px; } .fluxo { gap: 12px; } }
"""


def render_page(result_id: str = "") -> str:
    boot = json.dumps(result_id)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Democracia Clara — Democracia também é compreensão.</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,400;0,600;0,700;1,400&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>{PAGE_CSS}</style>
</head>
<body>

<div class="hackathon-banner">
  🏆 Hackathon Desafio: Eleições &nbsp;|&nbsp; <span>Democracia Clara</span> — Educação Política &amp; Civic Tech
</div>

<div class="a11y-bar" role="toolbar" aria-label="Ferramentas de acessibilidade">
  <span>Acessibilidade:</span>
  <button class="a11y-btn" id="btn-menor" aria-label="Diminuir fonte">A–</button>
  <button class="a11y-btn" id="btn-maior" aria-label="Aumentar fonte">A+</button>
  <button class="a11y-btn" id="btn-contraste" aria-label="Alternar alto contraste">◑ Alto contraste</button>
</div>

<header class="hero">
  <div class="hero-badge">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="12" r="10"/></svg>
    Educação Política Acessível
  </div>
  <h1>Democracia<br><em>Clara</em></h1>
  <p class="slogan">"Democracia também é compreensão."</p>
  <p class="descricao">Coloque qualquer notícia, lei ou proposta política aqui. A IA explica em linguagem simples — sem partido, sem julgamento. Só informação clara para você pensar por conta própria.</p>

  <div class="input-area" role="main">
    <textarea id="texto-input" placeholder="Cole aqui: notícia política, texto de lei, proposta eleitoral, comunicado oficial... ou um link (https://...)&#10;&#10;Exemplo: 'PEC 45/2024 propõe alteração no sistema tributário nacional...'"></textarea>
    <div class="input-footer">
      <span class="input-hint">📎 Cole texto ou um link — a IA extrai e analisa</span>
      <button class="btn-principal" id="btn-traduzir" aria-label="Traduzir para linguagem simples">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
        Traduzir para linguagem simples
      </button>
    </div>
  </div>
</header>

<div class="loading-state container" id="loading" style="max-width:760px; margin:0 auto;" role="status" aria-live="polite">
  <div class="spinner"></div>
  <p>Analisando o conteúdo com IA... isso pode levar até 1 minuto.</p>
</div>

<div class="erro-state container" id="erro" role="alert">
  <div class="erro-icone">😕</div>
  <h3>Não foi possível analisar</h3>
  <p id="erro-msg">Algo deu errado ao processar o conteúdo. Tente novamente.</p>
  <button class="btn-principal" id="btn-tentar" style="margin:0 auto;">Tentar novamente</button>
</div>

<section class="sec-resultado" id="resultado">
  <div class="container">
    <div class="resultado-header">
      <span style="font-size:28px;">✅</span>
      <h2>Análise pronta</h2>
      <button class="btn-audio" id="btn-ouvir" aria-label="Ouvir resumo em voz alta">🔊 Ouvir resumo</button>
      <button class="btn-copiar" id="btn-copiar" aria-label="Copiar link para compartilhar">🔗 Copiar link</button>
    </div>
    <div class="resultado-grid" id="cards-resultado"></div>
  </div>
</section>

<section class="sec-importa" aria-labelledby="titulo-importa">
  <div class="container">
    <p class="secao-label">O problema</p>
    <h2 class="secao-titulo" id="titulo-importa">Por que isso importa?</h2>
    <p class="secao-subtitulo">A desinformação não nasce só de fake news. Ela também nasce da dificuldade de entender o que está escrito.</p>
    <div class="importa-grid">
      <div class="importa-card"><div class="icone ic-coral">📰</div><h3>Linguagem inacessível</h3><p>Leis, propostas e comunicados oficiais usam termos técnicos que a maioria das pessoas não conhece.</p></div>
      <div class="importa-card"><div class="icone ic-amarelo">🎭</div><h3>Viés emocional</h3><p>Muitas notícias políticas usam palavras que provocam reações antes de informar. Isso dificulta o pensamento crítico.</p></div>
      <div class="importa-card"><div class="icone ic-roxo">🤔</div><h3>Falta de contexto</h3><p>Sem contexto, é difícil entender o impacto real de uma lei ou proposta na sua vida.</p></div>
      <div class="importa-card"><div class="icone ic-verde">🌱</div><h3>Nossa proposta</h3><p>Traduzir informação pública para linguagem acessível — sem tomar partido, sem simplificar demais.</p></div>
    </div>
  </div>
</section>

<section class="sec-como" aria-labelledby="titulo-como">
  <div class="container">
    <p class="secao-label">O fluxo</p>
    <h2 class="secao-titulo" id="titulo-como">Como funciona?</h2>
    <p class="secao-subtitulo">Simples assim. Em menos de 1 minuto você passa de confusão para clareza.</p>
    <div class="fluxo">
      <div class="fluxo-item"><div class="num">01</div><div class="emoji">📋</div><h3>Cole o conteúdo</h3><p>Notícia, lei, proposta ou comunicado. Qualquer texto político.</p></div>
      <div class="fluxo-item"><div class="num">02</div><div class="emoji">🤖</div><h3>IA simplifica</h3><p>Sem partido. Sem julgamento. Só clareza e contexto.</p></div>
      <div class="fluxo-item"><div class="num">03</div><div class="emoji">💡</div><h3>Você entende</h3><p>Termos explicados, impacto prático e alertas de linguagem emocional.</p></div>
      <div class="fluxo-item"><div class="num">04</div><div class="emoji">🗣️</div><h3>Debate melhor</h3><p>Perguntas para reflexão e um roteiro de vídeo de 30 segundos.</p></div>
    </div>
  </div>
</section>

<section class="sec-a11y" aria-labelledby="titulo-a11y">
  <div class="container">
    <p class="secao-label">Inclusão</p>
    <h2 class="secao-titulo" id="titulo-a11y">Acessibilidade democrática</h2>
    <p class="secao-subtitulo">Democracia só funciona quando todos podem participar. Por isso, o Democracia Clara foi projetado para ser acessível a todos.</p>
    <div class="a11y-grid">
      <div class="a11y-card"><div class="a11y-icone">📝</div><h3>Linguagem simples</h3><p>Textos técnicos e jurídicos traduzidos para português claro e objetivo, sem perder o conteúdo.</p></div>
      <div class="a11y-card"><div class="a11y-icone">🔊</div><h3>Leitura em áudio</h3><p>Ouça o resumo em voz alta. Ideal para pessoas com dificuldade de leitura ou baixa visão.</p></div>
      <div class="a11y-card"><div class="a11y-icone">🔤</div><h3>Fonte ajustável</h3><p>Aumente ou diminua o tamanho do texto com um clique, sem perder a formatação.</p></div>
      <div class="a11y-card"><div class="a11y-icone">◑</div><h3>Alto contraste</h3><p>Modo especial para pessoas com baixa visão ou sensibilidade à luz.</p></div>
      <div class="a11y-card"><div class="a11y-icone">🎬</div><h3>Roteiro de vídeo</h3><p>Um roteiro pronto para um vídeo de 30 segundos explicando o conteúdo nas redes sociais.</p></div>
      <div class="a11y-card"><div class="a11y-icone">📱</div><h3>Mobile first</h3><p>Funciona perfeitamente no celular, onde a maioria das pessoas consome informação política hoje.</p></div>
    </div>
  </div>
</section>

<section class="sec-impacto" aria-labelledby="titulo-impacto">
  <div class="container">
    <p class="secao-label">Impacto</p>
    <h2 class="secao-titulo" id="titulo-impacto">Impacto social</h2>
    <p class="secao-subtitulo">Quem o Democracia Clara ajuda?</p>
    <div class="impacto-grid">
      <div>
        <div class="stat-box"><div class="stat-num">67%</div><p>dos brasileiros têm dificuldade de compreender documentos oficiais *</p></div>
        <div class="stat-box"><div class="stat-num">1 em 3</div><p>adultos nunca leu integralmente uma proposta de lei ou programa eleitoral *</p></div>
        <p style="font-size:12px; color:var(--texto-muted); margin-top:8px;">* Dados ilustrativos para fins de demonstração</p>
      </div>
      <div class="impacto-texto">
        <h3>Democracia começa no entendimento</h3>
        <p>O projeto nasceu para ajudar pessoas com pouca familiaridade com política ou tecnologia a acessarem informação pública de forma mais clara.</p>
        <p>Professores, estudantes, jornalistas, lideranças comunitárias, eleitorado geral — qualquer pessoa que precisa entender o que está sendo proposto e decidido em seu nome.</p>
        <div class="tag-lista">
          <span class="tag">Educação política</span><span class="tag">Civic tech</span><span class="tag">Transparência</span><span class="tag">Inovação democrática</span><span class="tag">Inclusão digital</span>
        </div>
      </div>
    </div>
  </div>
</section>

<footer>
  <strong>Democracia Clara</strong> — Feito com 💚 para o Hackathon Desafio Eleições &nbsp;|&nbsp;
  Protótipo funcional com integração de IA &nbsp;|&nbsp; Democracia também é compreensão.
</footer>

<script>
const BOOT_ID = {boot};

let tamanhoFonte = 16;
document.getElementById('btn-maior').addEventListener('click', () => {{
  tamanhoFonte = Math.min(tamanhoFonte + 2, 24);
  document.documentElement.style.setProperty('--fs-base', tamanhoFonte + 'px');
}});
document.getElementById('btn-menor').addEventListener('click', () => {{
  tamanhoFonte = Math.max(tamanhoFonte - 2, 12);
  document.documentElement.style.setProperty('--fs-base', tamanhoFonte + 'px');
}});
const btnContraste = document.getElementById('btn-contraste');
btnContraste.addEventListener('click', () => {{
  document.body.classList.toggle('alto-contraste');
  btnContraste.classList.toggle('ativo');
}});

document.getElementById('btn-ouvir').addEventListener('click', () => {{
  const resumo = document.getElementById('texto-resumo');
  if (resumo && window.speechSynthesis) {{
    const utt = new SpeechSynthesisUtterance(resumo.textContent);
    utt.lang = 'pt-BR';
    utt.rate = 0.95;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utt);
  }} else {{
    alert('Seu navegador não suporta leitura em voz alta.');
  }}
}});

const btnCopiar = document.getElementById('btn-copiar');
btnCopiar.addEventListener('click', async () => {{
  try {{
    await navigator.clipboard.writeText(window.location.href);
    const orig = btnCopiar.textContent;
    btnCopiar.textContent = '✅ Link copiado!';
    setTimeout(() => {{ btnCopiar.textContent = orig; }}, 2000);
  }} catch (e) {{
    alert('Copie o link da barra de endereço: ' + window.location.href);
  }}
}});

function esc(s) {{
  return String(s == null ? '' : s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}}

function renderizarResultado(dados) {{
  const container = document.getElementById('cards-resultado');
  let html = '';
  html += '<div class="card-resultado destaque" style="grid-column: 1 / -1;"><div class="card-header"><span class="ic">📋</span><h3>Resumo simples</h3></div><p id="texto-resumo">' + esc(dados.resumo_simples) + '</p></div>';
  html += '<div class="card-resultado"><div class="card-header"><span class="ic">🎯</span><h3>Objetivo do conteúdo</h3></div><p>' + esc(dados.objetivo_do_conteudo) + '</p></div>';
  html += '<div class="card-resultado"><div class="card-header"><span class="ic">⚡</span><h3>O que muda na prática</h3></div><p>' + esc(dados.impacto_na_pratica) + '</p></div>';
  const termos = (dados.termos_explicados || []).map(t => '<div class="termo-item"><strong>📌 ' + esc(t.termo) + '</strong><span>' + esc(t.explicacao) + '</span></div>').join('');
  html += '<div class="card-resultado"><div class="card-header"><span class="ic">📖</span><h3>Termos difíceis</h3></div>' + (termos || '<p>Nenhum termo técnico identificado.</p>') + '</div>';
  const alertas = (dados.alerta_linguagem || []).map(a => '<div class="alerta-item"><strong>⚠️ ' + esc(a.expressao) + '</strong><span>' + esc(a.motivo) + '</span></div>').join('');
  html += '<div class="card-resultado"><div class="card-header"><span class="ic">🔍</span><h3>Linguagem emocional</h3></div>' + (alertas || '<p>Nenhuma linguagem tendenciosa identificada.</p>') + '</div>';
  const perguntas = (dados.perguntas_reflexao || []).map((p, i) => '<div class="pergunta-item"><div class="pergunta-num">' + (i+1) + '</div><p>' + esc(p) + '</p></div>').join('');
  html += '<div class="card-resultado"><div class="card-header"><span class="ic">💬</span><h3>Perguntas para reflexão</h3></div>' + perguntas + '</div>';
  if (dados.roteiro_video_30s) {{
    html += '<div class="card-resultado card-video" style="grid-column: 1 / -1;"><div class="card-header"><span class="ic">🎬</span><h3>Roteiro de vídeo – 30 segundos</h3></div><p class="roteiro-texto">' + esc(dados.roteiro_video_30s) + '</p>'
      + '<div class="video-area"><button id="btn-gerar-video" class="btn-video" type="button">🎥 Gerar vídeo do roteiro</button>'
      + '<p class="video-aviso" id="video-status"></p><div id="video-player"></div></div></div>';
  }}
  container.innerHTML = html;
  const bv = document.getElementById('btn-gerar-video');
  if (bv) bv.addEventListener('click', gerarVideo);
}}

function mostrar(el) {{ ['loading','erro','resultado'].forEach(id => {{ document.getElementById(id).classList.remove('visivel'); }}); if (el) document.getElementById(el).classList.add('visivel'); }}

function mostrarErro(msg) {{
  document.getElementById('erro-msg').textContent = msg || 'Algo deu errado. Tente novamente.';
  mostrar('erro');
  document.getElementById('erro').scrollIntoView({{ behavior: 'smooth', block: 'center' }});
}}

let currentId = null;
let videoTimer = null;
function gerarVideo() {{
  if (!currentId) return;
  const btn = document.getElementById('btn-gerar-video');
  const statusEl = document.getElementById('video-status');
  if (btn) btn.disabled = true;
  if (statusEl) statusEl.textContent = '⏳ Gerando o vídeo… isso pode levar alguns minutos.';
  fetch('/gerar-video/' + currentId, {{ method: 'POST' }})
    .then(r => {{
      if (!r.ok) throw new Error('falha');
      acompanharVideo(currentId);
    }})
    .catch(() => {{
      if (statusEl) statusEl.textContent = '❌ Não foi possível iniciar a geração do vídeo.';
      if (btn) btn.disabled = false;
    }});
}}

function acompanharVideo(id) {{
  if (videoTimer) clearInterval(videoTimer);
  videoTimer = setInterval(async () => {{
    try {{
      const r = await fetch('/video-poll/' + id);
      const data = await r.json();
      const statusEl = document.getElementById('video-status');
      const btn = document.getElementById('btn-gerar-video');
      if (data.status === 'completed' && data.url) {{
        clearInterval(videoTimer);
        if (statusEl) statusEl.textContent = '✅ Vídeo pronto!';
        const player = document.getElementById('video-player');
        if (player) player.innerHTML = '<video controls src="' + esc(data.url) + '"></video>';
        if (btn) {{ btn.disabled = false; btn.textContent = '🔁 Gerar novamente'; }}
      }} else if (data.status === 'failed') {{
        clearInterval(videoTimer);
        if (statusEl) statusEl.textContent = '❌ A geração do vídeo falhou. Tente novamente.';
        if (btn) btn.disabled = false;
      }}
    }} catch (e) {{ /* keep polling */ }}
  }}, 4000);
}}

let pollTimer = null;
function aguardar(id) {{
  if (pollTimer) clearInterval(pollTimer);
  pollTimer = setInterval(async () => {{
    try {{
      const r = await fetch('/poll/' + id);
      if (r.status === 404) {{ clearInterval(pollTimer); mostrarErro('Análise não encontrada. O link pode estar incorreto ou expirado.'); return; }}
      const data = await r.json();
      if (data.status === 'completed') {{ clearInterval(pollTimer); carregarResultado(id); }}
      else if (data.status === 'failed' || data.status === 'not_found') {{ clearInterval(pollTimer); mostrarErro('A IA não conseguiu gerar uma análise válida. Tente reformular ou enviar outro texto.'); }}
    }} catch (e) {{ /* keep polling */ }}
  }}, 2000);
}}

async function carregarResultado(id) {{
  try {{
    currentId = id;
    const r = await fetch('/api/resultado/' + id);
    if (!r.ok) {{ mostrarErro('Resultado não encontrado.'); return; }}
    const dados = await r.json();
    renderizarResultado(dados);
    history.replaceState(null, '', '/resultado/' + id);
    mostrar('resultado');
    document.getElementById('resultado').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }} catch (e) {{ mostrarErro('Erro ao carregar o resultado.'); }}
}}

const btnTraduzir = document.getElementById('btn-traduzir');
async function traduzir() {{
  const texto = document.getElementById('texto-input').value.trim();
  if (!texto) {{ alert('Por favor, cole um texto ou link para analisar.'); return; }}
  btnTraduzir.disabled = true;
  mostrar('loading');
  document.getElementById('loading').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  try {{
    const r = await fetch('/traduzir', {{
      method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ texto }})
    }});
    const data = await r.json();
    if (!r.ok || data.erro) {{ mostrarErro(data.erro || 'Não foi possível iniciar a análise.'); btnTraduzir.disabled = false; return; }}
    aguardar(data.id);
  }} catch (e) {{ mostrarErro('Erro de conexão. Verifique sua internet e tente novamente.'); }}
  btnTraduzir.disabled = false;
}}
btnTraduzir.addEventListener('click', traduzir);
document.getElementById('btn-tentar').addEventListener('click', () => {{
  mostrar(null);
  document.querySelector('.input-area').scrollIntoView({{ behavior: 'smooth', block: 'center' }});
  document.getElementById('texto-input').focus();
}});

if (BOOT_ID) {{ mostrar('loading'); aguardar(BOOT_ID); }}
</script>
</body>
</html>"""
