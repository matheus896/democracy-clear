import json
import uuid

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from app import database
from app.pipeline.tradutor import traduzir
from app.pipeline.link_extractor import extrair_texto
from app.web.pages import render_page

router = APIRouter()


class TraduzirRequest(BaseModel):
    texto: str


async def executar_pipeline(id: str, entrada: str) -> None:
    try:
        texto = entrada
        if entrada.startswith(("http://", "https://")):
            extraido = await extrair_texto(entrada)
            texto = extraido or entrada
        if len(texto.strip()) < 20:
            database.atualizar_status(id, "failed")
            return
        resultado = await traduzir(texto)
        database.atualizar_traducao(id, json.dumps(resultado, ensure_ascii=False))
    except Exception:
        database.atualizar_status(id, "failed")


@router.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    return HTMLResponse(render_page())


@router.get("/resultado/{id}", response_class=HTMLResponse)
async def resultado_page(id: str) -> HTMLResponse:
    return HTMLResponse(render_page(result_id=id))


@router.post("/traduzir")
async def post_traduzir(
    req: TraduzirRequest, background: BackgroundTasks
) -> JSONResponse:
    texto = (req.texto or "").strip()
    if not texto:
        return JSONResponse({"erro": "Texto vazio."}, status_code=400)
    id = str(uuid.uuid4())
    database.criar_traducao(id, texto)
    background.add_task(executar_pipeline, id, texto)
    return JSONResponse({"id": id})


@router.get("/poll/{id}")
async def poll(id: str) -> JSONResponse:
    traducao = database.obter_traducao(id)
    if traducao is None:
        return JSONResponse({"status": "not_found"}, status_code=404)
    return JSONResponse({"status": traducao["status"]})


@router.get("/api/resultado/{id}")
async def api_resultado(id: str) -> JSONResponse:
    traducao = database.obter_traducao(id)
    if traducao is None or not traducao.get("resultado_json"):
        return JSONResponse({"erro": "Resultado não encontrado."}, status_code=404)
    return JSONResponse(json.loads(traducao["resultado_json"]))
