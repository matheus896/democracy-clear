import json

from fastapi.testclient import TestClient

from app.main import app
from app.pipeline import tradutor
from app.web import routes

VALIDO = {
    "resumo_simples": "Resumo.",
    "objetivo_do_conteudo": "Objetivo.",
    "impacto_na_pratica": "Impacto.",
    "termos_explicados": [{"termo": "PEC", "explicacao": "..."}],
    "alerta_linguagem": [{"expressao": "justo", "motivo": "..."}],
    "perguntas_reflexao": ["a?", "b?", "c?"],
    "roteiro_video_30s": "[0-5s] ...",
}

TEXTO = "A PEC 45/2024 propoe alteracao no sistema tributario nacional brasileiro."


def _fake_chat_valido():
    async def chat(prompt: str) -> dict:
        return {"choices": [{"message": {"content": json.dumps(VALIDO)}}]}

    return chat


def test_fluxo_traduzir_poll_resultado(monkeypatch):
    monkeypatch.setattr(tradutor, "chat", _fake_chat_valido())
    with TestClient(app) as client:
        resp = client.post("/traduzir", json={"texto": TEXTO})
        assert resp.status_code == 200
        id = resp.json()["id"]
        assert client.get(f"/poll/{id}").json()["status"] == "completed"
        resultado = client.get(f"/api/resultado/{id}").json()
        assert resultado["resumo_simples"] == "Resumo."
        assert resultado["roteiro_video_30s"] == "[0-5s] ..."


def test_traduzir_rejeita_texto_vazio():
    with TestClient(app) as client:
        resp = client.post("/traduzir", json={"texto": "   "})
        assert resp.status_code == 400


def test_poll_id_inexistente_retorna_404():
    with TestClient(app) as client:
        resp = client.get("/poll/nao-existe")
        assert resp.status_code == 404


def test_resultado_id_inexistente_retorna_404():
    with TestClient(app) as client:
        resp = client.get("/api/resultado/nao-existe")
        assert resp.status_code == 404


def test_texto_muito_curto_falha(monkeypatch):
    monkeypatch.setattr(tradutor, "chat", _fake_chat_valido())
    with TestClient(app) as client:
        id = client.post("/traduzir", json={"texto": "oi"}).json()["id"]
        assert client.get(f"/poll/{id}").json()["status"] == "failed"


def test_fluxo_gerar_video(monkeypatch):
    monkeypatch.setattr(tradutor, "chat", _fake_chat_valido())

    async def fake_gerar_video(prompt, *a, **k):
        return "https://video/final.mp4"

    monkeypatch.setattr(routes.video, "gerar_video", fake_gerar_video)
    with TestClient(app) as client:
        id = client.post("/traduzir", json={"texto": TEXTO}).json()["id"]
        assert client.get(f"/poll/{id}").json()["status"] == "completed"
        resp = client.post(f"/gerar-video/{id}")
        assert resp.status_code == 200
        poll = client.get(f"/video-poll/{id}").json()
        assert poll["status"] == "completed"
        assert poll["url"] == "https://video/final.mp4"


def test_gerar_video_id_inexistente_retorna_404():
    with TestClient(app) as client:
        assert client.post("/gerar-video/nao-existe").status_code == 404


def test_index_serve_pagina():
    with TestClient(app) as client:
        resp = client.get("/")
        assert resp.status_code == 200
        assert "Democracia" in resp.text
