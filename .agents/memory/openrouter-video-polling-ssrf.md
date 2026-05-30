---
name: External polling_url + auth header = SSRF/credential leak
description: Why a server-side poll loop over an API-returned URL must be host-allowlisted before attaching credentials
---

# Never GET an API-returned polling URL with auth headers unconfirmed

Async APIs (e.g. OpenRouter Videos: `POST /api/v1/videos` → `{polling_url}`)
return a URL the server then GETs **with the `Authorization: Bearer <key>`
header attached**. If that URL is malicious or tampered, the server is induced
to call an arbitrary host **and leaks the API key to it** (SSRF + credential
exfiltration).

**Rule:** before polling, validate the URL — require `https` and host in a fixed
allowlist (e.g. `openrouter.ai`). Abort before any request if it fails.

**Why:** a poll loop that trusts the response URL is an outbound SSRF channel
that also carries your secret in the header. Flagged in code review on this repo.

**How to apply:** any time you receive a callback/polling/webhook URL from an
external API and re-request it with credentials, gate it behind a host allowlist
helper first. Same principle as the inbound SSRF guard in `link_extractor.py`.
