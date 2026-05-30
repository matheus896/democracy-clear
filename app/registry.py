import os


def validate() -> None:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "OPENROUTER_API_KEY não está configurado. "
            "Adicione a chave nos Secrets do Replit antes de iniciar."
        )
