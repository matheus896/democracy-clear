import json

import pytest

from app.pipeline import tradutor

VALIDO = {
    "resumo_simples": "Resumo.",
    "objetivo_do_conteudo": "Objetivo.",
    "impacto_na_pratica": "Impacto.",
    "termos_explicados": [{"termo": "PEC", "explicacao": "..."}],
    "alerta_linguagem": [{"expressao": "justo", "motivo": "..."}],
    "perguntas_reflexao": ["a?", "b?", "c?"],
    "roteiro_video_30s": "[0-5s] ...",
}


def _resposta(conteudo: str) -> dict:
    return {"choices": [{"message": {"content": conteudo}}]}


def _fake_chat(*conteudos):
    fila = list(conteudos)

    async def chat(prompt: str) -> dict:
        return _resposta(fila.pop(0))

    return chat


async def test_traduz_json_puro(monkeypatch):
    monkeypatch.setattr(tradutor, "chat", _fake_chat(json.dumps(VALIDO)))
    resultado = await tradutor.traduzir("PEC 45")
    assert resultado["resumo_simples"] == "Resumo."


async def test_traduz_json_em_bloco_markdown(monkeypatch):
    fenced = "```json\n" + json.dumps(VALIDO) + "\n```"
    monkeypatch.setattr(tradutor, "chat", _fake_chat(fenced))
    resultado = await tradutor.traduzir("PEC 45")
    assert resultado["roteiro_video_30s"] == "[0-5s] ..."


async def test_retenta_uma_vez_quando_primeira_resposta_invalida(monkeypatch):
    monkeypatch.setattr(
        tradutor, "chat", _fake_chat("isso nao e json", json.dumps(VALIDO))
    )
    resultado = await tradutor.traduzir("PEC 45")
    assert resultado["objetivo_do_conteudo"] == "Objetivo."


async def test_levanta_erro_quando_sempre_invalido(monkeypatch):
    monkeypatch.setattr(tradutor, "chat", _fake_chat("nao", "json"))
    with pytest.raises(ValueError):
        await tradutor.traduzir("PEC 45")
