import structlog
import json
import asyncio  # NEW
import os  # NEW
import tempfile  # NEW

from fastapi import Depends, FastAPI , HTTPException, Request, UploadFile # NEW
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.services.rag_pipeline import retrieve_evidence, stream_grounded_answer
from app.services.router import pick_model
from fastapi.middleware.cors import CORSMiddleware  # NEW

from app.core.config import Settings, settings  # NEW
from app.core.logging import setup_logging  # NEW
from app.services.chunker import chunk_pages  # NEW
from app.services.context_engine import contextualize_chunks  # NEW
from app.services.parser import parse_pdf  # NEW
from app.services.vector_store import upsert_chunks  # NEW

setup_logging()  # NEW
app = FastAPI(title="FinePrint AI")  # NEW
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])  # NEW


def get_settings() -> Settings:  # NEW
    return settings  # NEW


@app.get("/health")  # NEW
async def health(cfg: Settings = Depends(get_settings)) -> dict[str, str]:  # NEW
    return {"status": "ok", "log_level": cfg.log_level}  # NEW

@app.post("/upload")  # NEW
async def upload_pdf(file: UploadFile) -> dict[str, str | int]:  # NEW
    if not file.filename or not file.filename.lower().endswith(".pdf"):  # NEW
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:  # NEW
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:  # NEW
        pages = await asyncio.to_thread(parse_pdf, tmp_path)  # NEW
        chunks = contextualize_chunks(chunk_pages(pages, file.filename))  # NEW
        count = await upsert_chunks(chunks)  # NEW
        return {"doc_name": file.filename, "pages": len(pages), "chunks_indexed": count}
    finally:  # NEW
        os.unlink(tmp_path)  # NEW


class ChatRequest(BaseModel):  # NEW
    query: str = Field(min_length=1, max_length=2000)  # NEW
    doc_name: str | None = None  # NEW
    history: list[dict[str, str]] = Field(default_factory=list)  # NEW


@app.post("/chat/stream")
async def chat_stream(body: ChatRequest, request: Request) -> StreamingResponse:
    log = structlog.get_logger()  # NEW

    async def event_gen():
        try:  # NEW
            async with asyncio.timeout(45):  # NEW
                (model, decision), (ctx, cites) = await asyncio.gather(pick_model(body.query), retrieve_evidence(body.query, body.history, body.doc_name))
                yield f"data: {json.dumps({'type': 'meta', 'model': model, 'complexity': decision.complexity, 'citations': [c.model_dump() for c in cites]})}\n\n"
                async for tok in stream_grounded_answer(body.query, ctx, body.history, model):  # NEW
                    if await request.is_disconnected():  # NEW
                        log.info("client_disconnected")
                        break
                    yield f"data: {json.dumps({'type': 'token', 'text': tok})}\n\n"  # NEW
            yield f"data: {json.dumps({'type': 'done'})}\n\n"  # NEW
        except TimeoutError:  # NEW
            yield f"data: {json.dumps({'type': 'error', 'message': 'Response timed out. Please try again.'})}\n\n"
        except Exception as err:  # NEW
            log.error("stream_error", error=str(err))
            yield f"data: {json.dumps({'type': 'error', 'message': 'Something went wrong while streaming.'})}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})  # NEW