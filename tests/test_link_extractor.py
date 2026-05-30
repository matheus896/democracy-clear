from app.pipeline import link_extractor


def test_url_segura_aceita_ip_publico():
    assert link_extractor._url_segura("http://8.8.8.8/artigo") is True


def test_url_segura_rejeita_loopback_literal():
    assert link_extractor._url_segura("http://127.0.0.1:8080/") is False


def test_url_segura_rejeita_metadata_link_local():
    assert link_extractor._url_segura("http://169.254.169.254/latest/meta-data/") is False


def test_url_segura_rejeita_scheme_nao_http():
    assert link_extractor._url_segura("file:///etc/passwd") is False


async def test_extrair_texto_bloqueia_loopback():
    assert await link_extractor.extrair_texto("http://127.0.0.1:5000/") == ""


async def test_extrair_texto_bloqueia_metadata():
    assert await link_extractor.extrair_texto("http://169.254.169.254/") == ""
