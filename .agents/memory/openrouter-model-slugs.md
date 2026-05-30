---
name: OpenRouter model slugs
description: Why OpenRouter returns 404 and how to validate a model id before shipping
---

# OpenRouter invalid/unavailable model → HTTP 404

A `POST /api/v1/chat/completions` to OpenRouter returns **404** with body
`{"error":{"message":"No endpoints found for <model>", ...}}` when the model
slug is wrong, deprecated, or has no available provider — it is NOT an endpoint
URL problem.

**Why:** A bad model slug looks like a 404 on the endpoint, which is misleading;
the real cause is the `model` field. Cost us a failed pipeline before we noticed.

**How to apply:** Before wiring a new OpenRouter model, verify the exact slug
against the live API (a quick `httpx.post` with a trivial prompt). A 200 echoes
the resolved dated slug + provider in the response `model`/`provider` fields.
