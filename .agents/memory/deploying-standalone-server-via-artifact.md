---
name: Deploying a standalone server via an existing artifact
description: How to make a non-artifact app (e.g. standalone Python/FastAPI) publishable in a pnpm-workspace repo with router="application".
---

In a pnpm-workspace repo whose `.replit` has `[deployment] router = "application"`, the `deployment.run` field is ignored and ONLY registered artifacts deploy. A standalone app run via a manual workflow will publish with "Could not find run command" because nothing serves its public path.

**Fix:** repurpose an existing artifact's `artifact.toml` (via `verifyAndReplaceArtifactToml`, never edit the toml directly) so its `[[services]]` serves the app's path on the artifact's public port. The artifact mapped to the main public port (80) is the one whose `localPort` is bridged to 80 in `.replit` ports.

**Gotchas:**
- `verifyAndReplaceArtifactToml` CANNOT change the artifact `kind` — keep the existing kind (e.g. `api`); it still serves `/` fine.
- Artifact **dev AND prod** services run with CWD = the artifact directory, not the repo root. A run command like `uvicorn app.main:app` then fails with `ModuleNotFoundError: No module named 'app'`. Fix by pointing the loader at the repo root explicitly — for uvicorn, `--app-dir /home/runner/workspace` (or set `PYTHONPATH`). Apply to BOTH `[services.development].run` and `[services.production.run].args`.

**Why:** Local shell verification runs from the repo root and passes, masking the artifact-CWD problem; the failure only appears once the artifact workflow / deploy runs the command. Verify the prod command from a non-root CWD (e.g. `cd /tmp && ...`) to catch it.

**How to apply:** `/tmp/logs/*` files only refresh when `refresh_all_logs` is called — don't trust `tail` on them after a restart; call `refresh_all_logs` to get current state.
