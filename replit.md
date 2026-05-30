# Democracia Clara

Aplicativo brasileiro de educação cívica (Hackathon Desafio Eleições) que traduz textos políticos (leis, notícias, propostas) para linguagem simples e neutra usando IA. Slogan: "Democracia também é compreensão."

## Run & Operate

- O app é servido pelo artifact `api-server` em `/` (porta 8080 → porta pública principal). É isso que faz o deploy funcionar.
  - Dev: `uvicorn app.main:app --app-dir /home/runner/workspace --host 0.0.0.0 --port 8080` (workflow "artifacts/api-server: Democracia Clara")
  - Prod (build): `uv sync --frozen` · Prod (run): `uv run --frozen uvicorn app.main:app --host 0.0.0.0 --port 8080`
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
- `app/web/routes.py` — rotas (`/`, `/traduzir`, `/poll/{id}`, `/api/resultado/{id}`, `/resultado/{id}`)
- `app/web/pages.py` — design HTML completo (`render_page`) + CSS + JS do frontend
- `app/pipeline/tradutor.py` — SYSTEM_PROMPT de neutralidade + parse JSON com retry
- `app/pipeline/link_extractor.py` — fetch de URL via httpx + strip de HTML
- `app/llm/client.py` — chamada async ao OpenRouter
- `app/database.py` — CRUD SQLite da tabela `traducoes`
- `app/registry.py` — valida `OPENROUTER_API_KEY`
- `tests/` — testes de comportamento (cliente LLM, tradutor)

## Architecture decisions

- **Modelo LLM fixo: `deepseek/deepseek-v4-flash` — e somente ele** (definido em `app/llm/client.py`).
- Pipeline assíncrono: `POST /traduzir` cria registro + BackgroundTask; frontend faz polling em `/poll/{id}` e busca o resultado em `/api/resultado/{id}`. Links `/resultado/{id}` são compartilháveis.
- Extração de link usa httpx no runtime (o proxy Firecrawl do Replit só existe em build-time, não no runtime Python).
- URLs do frontend são absolutas a partir da raiz (`/traduzir`, `/poll/...`) para que links `/resultado/{id}` compartilhados funcionem.

## Product

Usuário cola um texto político ou link → IA explica em 7 cards: resumo simples, objetivo, impacto na prática, termos difíceis, alertas de linguagem emocional, perguntas para reflexão e roteiro de vídeo de 30s. Inclui acessibilidade (fonte ajustável, alto contraste, leitura em áudio).

## User preferences

- Usar a skill `find-docs` para referências oficiais de documentação antes de implementar.
- Usar TDD (skill `tdd`) para implementação. Simplicidade primeiro.
- O modelo do OpenRouter deve ser `deepseek/deepseek-v4-flash` e somente ele.

## Gotchas

- O app Python é servido pelo artifact `api-server` (kind permanece `api` — `verifyAndReplaceArtifactToml` não permite trocar o kind, mas serve `/` normalmente). O dev service roda com CWD no diretório do artifact, por isso o `--app-dir /home/runner/workspace` é obrigatório para o `import app.main` funcionar.
- `pytest`/`pytest-asyncio` NÃO estão no `pyproject.toml` (instalados fora do lock); `uv sync --frozen` os remove. Isso é correto para produção; em dev, reinstale com `uv pip install pytest pytest-asyncio` se precisar rodar os testes.
- Deploy autoscale tem filesystem efêmero: `session/democracia.db` (SQLite) não persiste entre redeploys/scale, então links `/resultado/{id}` compartilhados podem expirar. OK para demo de hackathon.
- `asyncio_mode = auto` está em `pytest.ini` — testes async não precisam de decorator.

## Pointers

- See the `pnpm-workspace` skill for workspace structure (os artifacts api-server/mockup-sandbox são scaffolding do template, não fazem parte deste app).
