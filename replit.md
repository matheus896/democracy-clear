# Democracia Clara

Aplicativo brasileiro de educação cívica (Hackathon Desafio Eleições) que traduz textos políticos (leis, notícias, propostas) para linguagem simples e neutra usando IA. Slogan: "Democracia também é compreensão."

## Run & Operate

- `uvicorn app.main:app --host 0.0.0.0 --port 5000` — roda o app (workflow "Democracia Clara")
- `python3 -m pytest tests/ -q` — roda a suíte de testes
- Required env: `OPENROUTER_API_KEY` — chave da API OpenRouter

## Stack

- Python 3.11 + FastAPI + Uvicorn
- httpx (cliente async para OpenRouter)
- SQLite (`session/democracia.db`)
- Frontend: HTML single-page com CSS inline (fontes Fraunces + DM Sans), TTS via Web Speech API
- Testes: pytest + pytest-asyncio

## Where things live

- `app/main.py` — FastAPI app + lifespan (cria `session/`, valida chave, inicia DB)
- `app/web/routes.py` — rotas (`/`, `/traduzir`, `/poll/{id}`, `/api/resultado/{id}`, `/resultado/{id}`, `/gerar-video/{id}`, `/video-poll/{id}`)
- `app/web/pages.py` — design HTML completo (`render_page`) + CSS + JS do frontend. ATENÇÃO: bloco CSS usa chaves simples `{ }`; bloco JS é f-string e usa chaves duplas `{{ }}`.
- `app/pipeline/tradutor.py` — SYSTEM_PROMPT de neutralidade + parse JSON com retry
- `app/pipeline/link_extractor.py` — fetch de URL via httpx + strip de HTML + guarda anti-SSRF
- `app/llm/client.py` — chamada async ao OpenRouter (tradução de texto)
- `app/llm/video.py` — geração de vídeo via OpenRouter (`POST /api/v1/videos`, modelo `kwaivgi/kling-v3.0-pro`)
- `app/database.py` — CRUD SQLite da tabela `traducoes`
- `app/registry.py` — valida `OPENROUTER_API_KEY`
- `tests/` — testes de comportamento (cliente LLM, tradutor)

## Architecture decisions

- **Modelo de tradução de texto fixo: `deepseek/deepseek-v4-flash` — e somente ele** (definido em `app/llm/client.py`).
- **Geração de vídeo usa modelo dedicado `kwaivgi/kling-v3.0-pro`** (em `app/llm/video.py`), via API assíncrona `POST /api/v1/videos` → polling no `polling_url` → `unsigned_urls[0]`. Não afeta o modelo de tradução.
- Pipeline assíncrono: `POST /traduzir` cria registro + BackgroundTask; frontend faz polling em `/poll/{id}` e busca o resultado em `/api/resultado/{id}`. Links `/resultado/{id}` são compartilháveis.
- Vídeo: `POST /gerar-video/{id}` dispara BackgroundTask; frontend faz polling em `/video-poll/{id}` até a URL ficar pronta. Início é transição atômica no DB (anti-corrida); `polling_url` externo é validado por allowlist de host antes de qualquer GET com a chave (anti-SSRF/vazamento).
- Extração de link usa httpx no runtime (o proxy Firecrawl do Replit só existe em build-time, não no runtime Python).
- URLs do frontend são absolutas a partir da raiz (`/traduzir`, `/poll/...`) para que links `/resultado/{id}` compartilhados funcionem.

## Product

Usuário cola um texto político ou link → IA explica em 7 cards: resumo simples, objetivo, impacto na prática, termos difíceis, alertas de linguagem emocional, perguntas para reflexão e roteiro de vídeo de 30s. Inclui acessibilidade (fonte ajustável, alto contraste, leitura em áudio).

## User preferences

- Usar a skill `find-docs` para referências oficiais de documentação antes de implementar.
- Usar TDD (skill `tdd`) para implementação. Simplicidade primeiro.
- O modelo do OpenRouter deve ser `deepseek/deepseek-v4-flash` e somente ele.

## Gotchas

- App standalone Python (não é artifact registrado do monorepo); roda via workflow na porta 5000, não pelo sistema de artifacts.
- `asyncio_mode = auto` está em `pytest.ini` — testes async não precisam de decorator.

## Pointers

- See the `pnpm-workspace` skill for workspace structure (os artifacts api-server/mockup-sandbox são scaffolding do template, não fazem parte deste app).
