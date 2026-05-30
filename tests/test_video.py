import os
import tempfile

import pytest

from app import database
from app.llm import video


def test_build_video_payload_usa_modelo_kling():
    payload = video.build_video_payload("um roteiro qualquer")
    assert payload["model"] == "kwaivgi/kling-v3.0-pro"
    assert payload["prompt"] == "um roteiro qualquer"


async def test_gerar_video_retorna_url_quando_completed(monkeypatch):
    async def fake_submeter(prompt):
        return {"id": "job1", "polling_url": "https://openrouter.ai/api/v1/videos/job1", "status": "pending"}

    async def fake_consultar(url):
        return {"status": "completed", "unsigned_urls": ["https://video/abc.mp4"]}

    monkeypatch.setattr(video, "_submeter", fake_submeter)
    monkeypatch.setattr(video, "_consultar", fake_consultar)
    url = await video.gerar_video("roteiro", intervalo=0)
    assert url == "https://video/abc.mp4"


def test_polling_url_segura_aceita_openrouter():
    assert video._polling_url_segura("https://openrouter.ai/api/v1/videos/job1")


def test_polling_url_segura_rejeita_host_e_scheme():
    assert not video._polling_url_segura("http://openrouter.ai/api/v1/videos/job1")
    assert not video._polling_url_segura("https://evil.com/api/v1/videos/job1")
    assert not video._polling_url_segura("https://openrouter.ai.evil.com/x")


async def test_gerar_video_rejeita_polling_url_maliciosa(monkeypatch):
    chamou = {"consultar": False}

    async def fake_submeter(prompt):
        return {"id": "j", "polling_url": "https://evil.com/steal", "status": "pending"}

    async def fake_consultar(url):
        chamou["consultar"] = True
        return {"status": "completed", "unsigned_urls": ["x"]}

    monkeypatch.setattr(video, "_submeter", fake_submeter)
    monkeypatch.setattr(video, "_consultar", fake_consultar)
    with pytest.raises(Exception):
        await video.gerar_video("roteiro", intervalo=0)
    assert chamou["consultar"] is False


async def test_gerar_video_levanta_em_failed(monkeypatch):
    async def fake_submeter(prompt):
        return {"id": "job1", "polling_url": "https://openrouter.ai/api/v1/videos/job1", "status": "pending"}

    async def fake_consultar(url):
        return {"status": "failed", "error": "deu ruim"}

    monkeypatch.setattr(video, "_submeter", fake_submeter)
    monkeypatch.setattr(video, "_consultar", fake_consultar)
    with pytest.raises(Exception):
        await video.gerar_video("roteiro", intervalo=0)


def test_db_video_status_e_url():
    with tempfile.TemporaryDirectory() as d:
        db = os.path.join(d, "t.db")
        database.init_db(db)
        database.criar_traducao("id1", "texto", db_path=db)
        assert database.iniciar_video("id1", db_path=db) is True
        assert database.iniciar_video("id1", db_path=db) is False
        assert database.obter_traducao("id1", db_path=db)["video_status"] == "processing"
        database.atualizar_video("id1", "completed", "https://v/x.mp4", db_path=db)
        t = database.obter_traducao("id1", db_path=db)
        assert t["video_status"] == "completed"
        assert t["video_url"] == "https://v/x.mp4"
