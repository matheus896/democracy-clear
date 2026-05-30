import os
import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "deepseek/deepseek-v4-flash"


def build_payload(prompt: str) -> dict:
    return {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
    }


async def chat(prompt: str) -> dict:
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://democraciaclara.replit.app",
        "X-Title": "Democracia Clara",
    }
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            OPENROUTER_URL, json=build_payload(prompt), headers=headers
        )
        response.raise_for_status()
        return response.json()
