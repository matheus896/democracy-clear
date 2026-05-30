# Registro de Desenvolvimento — Democracia Clara

Documento de contexto, decisões, correções e regras do projeto. Serve como
memória técnica para próximas iterações.

---

## 1. Contexto do projeto

Aplicativo brasileiro de educação cívica (Hackathon Desafio Eleições) que traduz
textos políticos (leis, notícias, propostas) para linguagem **simples e neutra**
usando IA. Slogan: *"Democracia também é compreensão."*

Usuário cola um texto político **ou** um link → a IA explica em **7 cards**:
resumo simples, objetivo, impacto na prática, termos difíceis, alertas de
linguagem emocional, perguntas para reflexão e roteiro de vídeo de 30s.
Inclui acessibilidade (fonte ajustável, alto contraste, leitura em áudio via TTS).

**Stack:** Python 3.11 + FastAPI + Uvicorn · httpx (async) · SQLite
(`session/democracia.db`) · frontend HTML single-page (Fraunces + DM Sans).

---

## 2. O que foi feito nesta rodada

### 2.1 Correção do bug principal (modelo LLM)
- O modelo configurado era inválido (`google/gemini-flash-1.5`) e a OpenRouter
  respondia **404 "No endpoints found"**.
- Trocado pelo modelo correto exigido: **`deepseek/deepseek-v4-flash` — e somente
  ele** (fixo em `app/llm/client.py`). Verificado 200 OK na API real; o pipeline
  completo retorna os 7 cards.

### 2.2 Segurança — proteção contra SSRF no extrator de links
- `app/pipeline/link_extractor.py` buscava URLs arbitrárias com redirects
  ligados, sem bloquear endereços internos (risco de SSRF: acesso a
  `127.0.0.1`, rede privada, metadata `169.254.169.254`).
- Adicionados `_url_segura(url)` e `_ip_publico(host)`:
  - aceita apenas esquema `http`/`https`;
  - resolve o host via `socket.getaddrinfo` e **rejeita** IPs
    `is_private`/`is_loopback`/`is_link_local`/`is_reserved`/`is_multicast`/`is_unspecified`;
  - `follow_redirects=False` + validação de **cada salto** de redirect (até 4),
    retornando `""` em qualquer destino inseguro.

### 2.3 Frontend — tratamento de erro no polling
- `app/web/pages.py` (`aguardar()`): agora trata `404`/`not_found` no polling
  (antes ficava em "carregando" para sempre). Mostra mensagem amigável.

### 2.4 Testes (TDD, vermelho → verde)
- `tests/test_llm_client.py` (cliente LLM / `build_payload`).
- `tests/test_tradutor.py` (prompt + parse JSON + retry).
- `tests/test_link_extractor.py` (bloqueio SSRF).
- `tests/test_routes.py` (fluxo completo `/traduzir` → `/poll` → `/api/resultado`,
  texto vazio → 400, id inexistente → 404, texto curto → failed).
- **Total: 19 testes passando** (`python3 -m pytest tests/ -q`).

---

## 3. Skills de referência utilizadas

| Skill | Uso |
|-------|-----|
| `find-docs` | Documentação oficial da OpenRouter (validação do `response_format: json_object` e dos slugs de modelo) **antes** de implementar. |
| `tdd` | Método red-green-refactor em toda a implementação. |
| `code_review` (architect) | Revisão após a feature — apontou o SSRF (severo) e as 2 melhorias, todos corrigidos. |
| `pnpm-workspace` | Entender a estrutura do monorepo (este app é standalone, não é artifact registrado). |

---

## 4. Decisões de arquitetura

- **Modelo de tradução de texto: `deepseek/deepseek-v4-flash` e somente ele.**
- **Pipeline assíncrono:** `POST /traduzir` cria registro + `BackgroundTask`;
  o frontend faz polling em `/poll/{id}` e busca o resultado em
  `/api/resultado/{id}`. Links `/resultado/{id}` são compartilháveis.
- **Extração de link via httpx no runtime** — o proxy Firecrawl do Replit só
  existe em build-time (code_execution), não no runtime Python.
- **URLs do frontend são root-relative** (`/traduzir`, `/poll/...`) para que
  links `/resultado/{id}` compartilhados funcionem.

---

## 5. Correções, padrões e regras (a seguir sempre)

### Padrões
- **TDD obrigatório:** todo comportamento novo nasce de um teste que falha
  primeiro. Simplicidade primeiro.
- **`find-docs` antes de integrar** qualquer API externa — não confiar em
  memória de API; validar slug/parâmetros contra a doc oficial e/ou a API real.
- **Validação de entrada nas rotas:** texto vazio → 400; id inexistente → 404;
  falha de geração → status `failed` (nunca travar o frontend carregando).
- **Sanitização no frontend:** usar `esc()` para qualquer conteúdo vindo da IA
  (previne injeção de HTML).

### Regras de segurança
- **Qualquer fetch de URL fornecida pelo usuário DEVE passar por `_url_segura`**
  (anti-SSRF): só http/https, sem IP interno/privado/metadata, e cada salto de
  redirect revalidado. Nunca usar `follow_redirects=True` sem validar os saltos.

### Regras de modelo (OpenRouter)
- Um **404 "No endpoints found for &lt;model&gt;"** significa **slug de modelo
  inválido/indisponível**, não erro de endpoint. Verificar o slug na API real
  (um POST trivial → 200 ecoa o slug datado e o provider).
- O modelo de **tradução de texto** é fixo: `deepseek/deepseek-v4-flash`.
  Modelos para **outras capacidades** (ex.: geração de vídeo) são dedicados a
  essa capacidade e ficam isolados — não substituem o modelo de tradução.

---

## 6. Como rodar e validar

- App: `uvicorn app.main:app --host 0.0.0.0 --port 5000` (workflow "Democracia Clara").
- Testes: `python3 -m pytest tests/ -q` → esperado `19 passed`.
- Env obrigatório: `OPENROUTER_API_KEY`.

---

## 7. Feature: geração de vídeo a partir do roteiro (IMPLEMENTADO)

No card **"Roteiro de vídeo – 30 segundos"** há agora um botão **"Gerar vídeo
do roteiro"** que cria um vídeo usando o modelo **`kwaivgi/kling-v3.0-pro`** via
OpenRouter (dedicado a vídeo; **não** substitui o modelo de tradução
`deepseek/deepseek-v4-flash`).

**API da OpenRouter (diferente do chat completions, confirmada via find-docs):**
`POST /api/v1/videos` (`{model, prompt}`) → `{id, polling_url, status}`; faz
polling no `polling_url` até `status == "completed"` lendo `unsigned_urls[0]`
(ou `failed` com `error`).

**Implementação:**
- `app/llm/video.py` — `build_video_payload`, `_submeter`, `_consultar`,
  `gerar_video` (orquestra submit + polling). O `prompt` é o `roteiro_video_30s`.
- `app/database.py` — colunas `video_status` / `video_url` (com migração
  `ALTER TABLE` para bancos existentes) + `iniciar_video` / `atualizar_video`.
- `app/web/routes.py` — `POST /gerar-video/{id}` (dispara `BackgroundTask`) e
  `GET /video-poll/{id}` (status + url).
- `app/web/pages.py` — botão, polling no front e `<video>` player.
- Testes: `tests/test_video.py` + casos em `tests/test_routes.py`
  (**28 testes no total, todos verdes**).

**Correções aplicadas após code review (architect):**
- **SSRF + vazamento de credencial:** o `polling_url` vem de resposta externa e
  é chamado com o header `Authorization`. Adicionado `_polling_url_segura()` —
  só prossegue se `https` e host == `openrouter.ai`; caso contrário aborta antes
  de qualquer GET (evita mandar a chave para host arbitrário).
- **Corrida ao iniciar vídeo:** `iniciar_video` virou transição **atômica**
  (`UPDATE ... WHERE id=? AND video_status != 'processing'`, retorna `rowcount>0`).
  A rota só agenda a BackgroundTask se a transição ocorreu — evita disparar dois
  jobs caros simultâneos. Permite "Gerar novamente" quando já `completed`.
