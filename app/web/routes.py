import json
import uuid

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from app import database
from app.llm import video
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


async def executar_video(id: str, prompt: str) -> None:
    try:
        url = await video.gerar_video(prompt)
        database.atualizar_video(id, "completed", url)
    except Exception:
        database.atualizar_video(id, "failed")


@router.post("/gerar-video/{id}")
async def post_gerar_video(id: str, background: BackgroundTasks) -> JSONResponse:
    traducao = database.obter_traducao(id)
    if traducao is None or not traducao.get("resultado_json"):
        return JSONResponse({"erro": "Análise não encontrada."}, status_code=404)
    resultado = json.loads(traducao["resultado_json"])
    roteiro = (resultado.get("roteiro_video_30s") or "").strip()
    if not roteiro:
        return JSONResponse({"erro": "Sem roteiro de vídeo."}, status_code=400)
    if not database.iniciar_video(id):
        return JSONResponse({"status": "processing"})
    background.add_task(executar_video, id, roteiro)
    return JSONResponse({"status": "processing"})


@router.get("/video-poll/{id}")
async def video_poll(id: str) -> JSONResponse:
    traducao = database.obter_traducao(id)
    if traducao is None:
        return JSONResponse({"status": "not_found"}, status_code=404)
    return JSONResponse(
        {
            "status": traducao.get("video_status"),
            "url": traducao.get("video_url"),
        }
    )
