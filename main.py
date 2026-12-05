"""FastAPI backend serving Project Echo's REST API and dark-mode dashboard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.datastructures import UploadFile

import echo_engine

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
INDEX_PATH = STATIC_DIR / "index.html"

app = FastAPI(
    title="Project Echo — Organizational Memory OS",
    description="Strictly grounded AI organizational memory with conflict detection and forgotten knowledge radar.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question for Project Echo")
    role: Optional[str] = Field(default=None, description="Optional role filter")


class DiscoverRequest(BaseModel):
    context: Optional[str] = Field(default=None, description="Optional project note or problem text")
    project: Optional[str] = Field(default=None, description="Optional source project name")
    role: Optional[str] = Field(default=None, description="Optional role filter")
    memory_id: Optional[str] = Field(default=None, description="Optional memory ID to match against")


@app.get("/")
async def serve_index() -> FileResponse:
    """Serve the dark-mode Project Echo frontend."""
    if not INDEX_PATH.exists():
        raise HTTPException(status_code=404, detail="static/index.html not found")
    return FileResponse(INDEX_PATH)


@app.get("/api/health")
async def health() -> dict:
    """Return backend health, configured models, and store metrics."""
    return await run_in_threadpool(echo_engine.get_health)


@app.get("/api/memories")
async def list_memories(role: Optional[str] = Query(default=None)) -> dict:
    """Return organizational memories optionally filtered by role."""
    return await run_in_threadpool(echo_engine.get_memories, role)


@app.get("/api/demo-note")
async def get_live_demo_note() -> dict:
    """Return the sample live-demo upload note for quick 1-click testing."""
    demo_path = echo_engine.LIVE_DEMO_PATH
    if not demo_path.exists():
        raise HTTPException(status_code=404, detail="Live demo note not found")
    return {
        "filename": demo_path.name,
        "content": demo_path.read_text(encoding="utf-8"),
    }


@app.post("/api/reset")
async def reset_memories() -> dict:
    """Restore memory_store.json from clean seed_memory_store.json backup."""
    await run_in_threadpool(echo_engine.reset_memory_store)
    state = await run_in_threadpool(echo_engine.get_memories, None)
    return {
        "status": "reset",
        "message": "Organizational memory restored to clean NovaPay demo seed.",
        **state,
    }


@app.post("/api/ingest")
async def ingest(request: Request) -> dict:
    """Ingest a PDF/MD/TXT file upload or pasted text and run extraction, conflict check, and radar."""
    content_type = (request.headers.get("content-type") or "").lower()
    file_bytes: bytes | None = None
    filename: str | None = None
    raw_text: str | None = None
    project: str | None = None
    author: str | None = None
    role: str | None = None

    if "application/json" in content_type:
        body = await request.json()
        raw_text = body.get("text") or body.get("raw_text") or body.get("content")
        filename = body.get("filename")
        project = body.get("project")
        author = body.get("author")
        role = body.get("role")
    else:
        form = await request.form()
        upload = form.get("file")
        if isinstance(upload, UploadFile):
            filename = upload.filename or "uploaded-document"
            file_bytes = await upload.read()
        raw_text = form.get("text") or form.get("raw_text")
        filename = form.get("filename") or filename
        project = form.get("project")
        author = form.get("author")
        role = form.get("role")

    if not file_bytes and not (raw_text and str(raw_text).strip()):
        raise HTTPException(
            status_code=400,
            detail="Provide either a file upload (PDF/MD/TXT) or pasted text.",
        )

    try:
        return await run_in_threadpool(
            echo_engine.ingest_document,
            file_bytes=file_bytes,
            filename=str(filename) if filename else None,
            raw_text=str(raw_text) if raw_text else None,
            project=str(project) if project else None,
            author=str(author) if author else None,
            role=str(role) if role else None,
        )
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail=f"Model returned invalid JSON: {exc}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}") from exc


@app.post("/api/chat")
async def chat(payload: ChatRequest) -> dict:
    """Answer a question strictly from verified organizational memory."""
    try:
        return await run_in_threadpool(
            echo_engine.ask_echo, payload.question, payload.role
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Chat failed: {exc}") from exc


@app.post("/api/discover")
async def discover(payload: Optional[DiscoverRequest] = None) -> dict:
    """Run proactive Forgotten Knowledge Radar across organizational memories."""
    req = payload or DiscoverRequest()
    try:
        return await run_in_threadpool(
            echo_engine.discover_forgotten_knowledge,
            context=req.context,
            project=req.project,
            role=req.role,
            memory_id=req.memory_id,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Discovery scan failed: {exc}") from exc


@app.get("/api/evaluate")
async def get_last_evaluation() -> dict:
    """Return the latest saved eval_results.json if present."""
    data = await run_in_threadpool(echo_engine.load_eval_results)
    if not data:
        return {"available": False, "report": None}
    return {"available": True, "report": data}


@app.post("/api/evaluate")
async def evaluate() -> dict:
    """Run the 10-case AI evaluation suite using qwen3.5-397b and persist eval_results.json."""
    try:
        return await run_in_threadpool(echo_engine.run_evaluation)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {exc}") from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
