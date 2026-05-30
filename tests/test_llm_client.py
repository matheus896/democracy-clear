from app.llm import client


def test_payload_usa_apenas_deepseek_v4_flash():
    payload = client.build_payload("explique a PEC 45")
    assert payload["model"] == "deepseek/deepseek-v4-flash"


def test_payload_pede_json_object():
    payload = client.build_payload("explique a PEC 45")
    assert payload["response_format"] == {"type": "json_object"}


def test_payload_envia_prompt_como_mensagem_de_usuario():
    payload = client.build_payload("texto qualquer")
    assert payload["messages"] == [{"role": "user", "content": "texto qualquer"}]
