# House Price Prediction

> Roadmap #17 (Intermediate, Priority 3/5) — Spatial + Feature-Engineered House Price Prediction over **21,613 real King County home sales** (`harlfoxem/housesalesprediction`), with `HistGradientBoostingRegressor`, live interactive valuation, and a **Three.js 3D Geospatial Price Map**.

## Quickstart
```bash
pip install -r requirements.txt
python scripts/fetch_data.py
python -m src.house_model
uvicorn app:app --host 127.0.0.1 --port 8020
```

## Run Tests
```bash
python -m pytest -v
```
