"""FastAPI backend for House Price Prediction."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.house_model import HouseValuator

PROJECT_ROOT = Path(__file__).resolve().parent
PROC_DIR = PROJECT_ROOT / "data" / "processed"
TEMPLATES_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"

app = FastAPI(title="House Price Prediction", version="1.0.0")
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_VAL: HouseValuator | None = None


def get_val() -> HouseValuator:
    global _VAL
    if _VAL is None:
        if not (PROC_DIR / "house_model.pkl").exists():
            raise HTTPException(status_code=503, detail="Model not trained yet.")
        _VAL = HouseValuator(PROC_DIR)
    return _VAL


class HouseInput(BaseModel):
    bedrooms: int = Field(3, ge=1, le=12)
    bathrooms: float = Field(2.25, ge=0.5, le=10.0)
    sqft_living: int = Field(2100, ge=300, le=15000)
    grade: int = Field(8, ge=1, le=13)
    yr_built: int = Field(1995, ge=1900, le=2025)
    waterfront: int = Field(0, ge=0, le=1)
    lat: float = Field(47.61, ge=47.1, le=47.8)
    long: float = Field(-122.22, ge=-122.6, le=-121.3)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse((TEMPLATES_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/metrics")
def metrics() -> Any:
    return json.loads((PROC_DIR / "metrics.json").read_text(encoding="utf-8"))


@app.get("/api/geo")
def geo() -> Any:
    return json.loads((PROC_DIR / "geo_sample.json").read_text(encoding="utf-8"))


@app.post("/api/predict")
def predict(req: HouseInput) -> dict[str, Any]:
    return get_val().predict(req.model_dump())
