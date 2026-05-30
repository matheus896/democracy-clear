import ipaddress
import re
import socket
from urllib.parse import urljoin, urlparse

import httpx

_TAG_RE = re.compile(r"<[^>]+>")
_SCRIPT_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
_WS_RE = re.compile(r"\n\s*\n\s*\n+")
_MAX_REDIRECTS = 4


def _ip_publico(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        return False
    if not infos:
        return False
    for info in infos:
        try:
            addr = ipaddress.ip_address(info[4][0])
        except ValueError:
            return False
        if (
            addr.is_private
            or addr.is_loopback
            or addr.is_link_local
            or addr.is_reserved
            or addr.is_multicast
            or addr.is_unspecified
        ):
            return False
    return True


def _url_segura(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.hostname:
        return False
    return _ip_publico(parsed.hostname)


def _html_para_texto(html: str) -> str:
    html = _SCRIPT_RE.sub(" ", html)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    html = re.sub(r"</(p|div|h[1-6]|li|tr)>", "\n", html, flags=re.IGNORECASE)
    texto = _TAG_RE.sub(" ", html)
    texto = (
        texto.replace("&nbsp;", " ")
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .replace("&#39;", "'")
    )
    linhas = [linha.strip() for linha in texto.splitlines()]
    texto = "\n".join(linha for linha in linhas if linha)
    return _WS_RE.sub("\n\n", texto).strip()


async def extrair_texto(url: str) -> str:
    if not _url_segura(url):
        return ""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    try:
        async with httpx.AsyncClient(
            timeout=60.0, follow_redirects=False, headers=headers
        ) as client:
            atual = url
            for _ in range(_MAX_REDIRECTS):
                if not _url_segura(atual):
                    return ""
                response = await client.get(atual)
                if response.is_redirect:
                    destino = response.headers.get("location")
                    if not destino:
                        return ""
                    atual = urljoin(atual, destino)
                    continue
                response.raise_for_status()
                return _html_para_texto(response.text)
            return ""
    except Exception:
        return ""
