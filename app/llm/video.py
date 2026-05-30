import asyncio
import os
from urllib.parse import urlparse

import httpx

VIDEO_URL = "https://openrouter.ai/api/v1/videos"
VIDEO_MODEL = "kwaivgi/kling-v3.0-pro"
_HOSTS_POLLING = {"openrouter.ai"}
_INTERVALO = 5.0
_MAX_TENTATIVAS = 120


def build_video_payload(prompt: str) -> dict:
    return {"model": VIDEO_MODEL, "prompt": prompt}


def _polling_url_segura(url: str) -> bool:
    parsed = urlparse(url or "")
    return parsed.scheme == "https" and parsed.hostname in _HOSTS_POLLING


def _headers() -> dict:
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://democraciaclara.replit.app",
        "X-Title": "Democracia Clara",
    }


async def _submeter(prompt: str) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            VIDEO_URL, json=build_video_payload(prompt), headers=_headers()
        )
        response.raise_for_status()
        return response.json()


async def _consultar(polling_url: str) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.get(polling_url, headers=_headers())
        response.raise_for_status()
        return response.json()


async def gerar_video(
    prompt: str,
    intervalo: float = _INTERVALO,
    max_tentativas: int = _MAX_TENTATIVAS,
) -> str:
    inicial = await _submeter(prompt)
    polling_url = inicial.get("polling_url")
    if not _polling_url_segura(polling_url):
        raise RuntimeError("polling_url ausente ou não confiável.")
    for _ in range(max_tentativas):
        dados = await _consultar(polling_url)
        status = dados.get("status")
        if status == "completed":
            urls = dados.get("unsigned_urls") or []
            if not urls:
                raise RuntimeError("Vídeo concluído sem URL.")
            return urls[0]
        if status == "failed":
            raise RuntimeError(dados.get("error") or "Falha ao gerar vídeo.")
        await asyncio.sleep(intervalo)
    raise TimeoutError("Tempo esgotado ao gerar vídeo.")
