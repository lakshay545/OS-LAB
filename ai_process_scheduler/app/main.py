from __future__ import annotations
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.scheduler import run_all
from app.recommender import recommend

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="AI Process Scheduler", version="1.0.0",
              description="CPU scheduling simulator with an ML policy recommender.")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class Process(BaseModel):
    pid: str = Field(min_length=1, max_length=12)
    arrival_time: int = Field(ge=0)
    burst_time: int = Field(gt=0, le=100000)
    priority: int = Field(default=1, ge=0, le=1000)

class SimulationRequest(BaseModel):
    processes: list[Process] = Field(min_length=1, max_length=30)
    quantum: int = Field(default=2, ge=1, le=1000)

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AI Process Scheduler"}

@app.post("/api/simulate")
def simulate(payload: SimulationRequest):
    try:
        processes = [p.model_dump() for p in payload.processes]
        results = run_all(processes, payload.quantum)
        recommendation = recommend(processes, results)
        return {"results": results, "recommendation": recommendation, "quantum": payload.quantum}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
