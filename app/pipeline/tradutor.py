import json
import re
from app.llm.client import chat

SYSTEM_PROMPT = """Você é um assistente de educação cívica. Sua função é explicar conteúdos políticos de forma simples, neutra e acessível.

REGRAS ABSOLUTAS:
- Nunca emita opinião, recomendação ou julgamento de valor
- Nunca defenda candidato, partido ou ideologia
- Não diga se algo é bom ou ruim
- Use linguagem de nível ensino médio
- Separe fato, contexto e possível impacto
- Identifique expressões emocionais/tendenciosas sem julgá-las
- Finalize com perguntas que incentivem reflexão, não conclusões

Retorne APENAS JSON válido neste formato exato:
{
  "resumo_simples": "string — 3 a 5 frases em linguagem simples",
  "objetivo_do_conteudo": "string — o que essa lei/notícia/proposta quer fazer",
  "impacto_na_pratica": "string — quem é afetado e o que muda no dia a dia",
  "termos_explicados": [{"termo": "string", "explicacao": "string"}],
  "alerta_linguagem": [{"expressao": "string", "motivo": "string"}],
  "perguntas_reflexao": ["string", "string", "string"],
  "roteiro_video_30s": "string — roteiro neutro de 30 segundos para um vídeo curto explicando o conteúdo, com marcações de tempo. Mantenha a neutralidade: explique, não recomende."
}"""


def _extrair_json(texto: str) -> dict:
    bloco = re.search(r"```(?:json)?\s*([\s\S]+?)```", texto)
    if bloco:
        return json.loads(bloco.group(1).strip())
    return json.loads(texto.strip())


async def traduzir(texto: str) -> dict:
    prompt = f"{SYSTEM_PROMPT}\n\nTexto a analisar:\n\n{texto}"
    tentativas = 0
    ultimo_erro = None
    while tentativas < 2:
        tentativas += 1
        try:
            resposta = await chat(prompt)
            conteudo = resposta["choices"][0]["message"]["content"]
            return _extrair_json(conteudo)
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            ultimo_erro = e
            continue
        except Exception as e:
            raise e
    raise ValueError(f"JSON inválido após {tentativas} tentativas: {ultimo_erro}")
