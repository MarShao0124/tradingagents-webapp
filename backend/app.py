from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .models import RunRequest, RunStartResponse, RunStatusResponse
from .run_manager import RunManager


app = FastAPI(title="TradingAgents WebApp MVP", version="0.1.0")
manager = RunManager()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


@app.get("/")
def index():
    return FileResponse(frontend_dir / "index.html")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/run", response_model=RunStartResponse)
def start_run(req: RunRequest):
    run_id = manager.start_run(req)
    return RunStartResponse(run_id=run_id)


@app.get("/api/run/{run_id}", response_model=RunStatusResponse)
def get_run_status(run_id: str):
    rs = manager.get_run(run_id)
    if not rs:
        raise HTTPException(status_code=404, detail="run_id not found")
    return RunStatusResponse(
        run_id=rs.run_id,
        status=rs.status,
        progress=rs.progress,
        logs=rs.logs,
        result=rs.result,
        error=rs.error,
    )
