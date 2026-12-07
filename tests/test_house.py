"""Tests for House Price Prediction."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app import app


def test_health() -> None:
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200


def test_valuation_when_trained() -> None:
    proc_dir = Path(__file__).resolve().parents[1] / "data" / "processed"
    if not (proc_dir / "house_model.pkl").exists():
        return
    client = TestClient(app)
    m = client.get("/api/metrics")
    assert m.status_code == 200
    assert m.json()["r2"] > 0.85

    res = client.post("/api/predict", json={"sqft_living": 2200, "grade": 8, "bedrooms": 3, "bathrooms": 2.5, "yr_built": 2000})
    assert res.status_code == 200
    assert res.json()["predicted_price"] > 100000
