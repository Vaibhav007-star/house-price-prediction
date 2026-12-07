"""Feature engineering and HistGradientBoostingRegressor for King County House Sales."""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

FEATURE_COLS = [
    "bedrooms",
    "bathrooms",
    "sqft_living",
    "sqft_lot",
    "floors",
    "waterfront",
    "view",
    "condition",
    "grade",
    "yr_built",
    "lat",
    "long",
    "house_age",
    "was_renovated",
    "living_per_bed",
]


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["house_age"] = 2015 - out["yr_built"]
    out["was_renovated"] = (out["yr_renovated"] > 0).astype(int)
    out["living_per_bed"] = out["sqft_living"] / np.maximum(out["bedrooms"], 1)
    return out


def train_house_model(project_root: Path) -> dict[str, Any]:
    raw_csv = project_root / "data" / "raw" / "housing" / "kc_house_data.csv"
    proc_dir = project_root / "data" / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_csv).dropna().reset_index(drop=True)
    df = engineer_features(df)

    X = df[FEATURE_COLS]
    y = np.log1p(df["price"].to_numpy(dtype=np.float64))

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model = HistGradientBoostingRegressor(max_iter=300, max_depth=7, learning_rate=0.06, random_state=42)
    model.fit(X_tr, y_tr)

    pred_price = np.expm1(model.predict(X_te))
    true_price = np.expm1(y_te)

    mae = float(mean_absolute_error(true_price, pred_price))
    rmse = float(np.sqrt(mean_squared_error(true_price, pred_price)))
    r2 = float(r2_score(true_price, pred_price))
    mape = float(np.mean(np.abs(true_price - pred_price) / true_price) * 100.0)

    perm = permutation_importance(model, X_te.iloc[:1500], y_te[:1500], n_repeats=5, random_state=42)
    imp = sorted(
        [{"feature": f, "importance": round(float(v), 4)} for f, v in zip(FEATURE_COLS, perm.importances_mean)],
        key=lambda x: x["importance"],
        reverse=True,
    )[:8]

    # 3D Geo sample (1,500 homes in long x lat x price)
    samp = df.sample(n=min(1500, len(df)), random_state=42)
    lat_mid, lat_span = float(df["lat"].mean()), float(df["lat"].std())
    lon_mid, lon_span = float(df["long"].mean()), float(df["long"].std())
    p95 = float(np.percentile(df["price"], 95))

    geo_sample = [
        {
            "price": round(float(r.price), 0),
            "sqft": int(r.sqft_living),
            "grade": int(r.grade),
            "beds": int(r.bedrooms),
            "xyz": [
                round((float(r.long) - lon_mid) / lon_span * 1.4, 4),
                round(min(float(r.price), p95) / p95 * 2.6, 4),
                round((lat_mid - float(r.lat)) / lat_span * 1.4, 4),
            ],
        }
        for r in samp.itertuples(index=False)
    ]
    (proc_dir / "geo_sample.json").write_text(json.dumps(geo_sample), encoding="utf-8")

    with (proc_dir / "house_model.pkl").open("wb") as f:
        pickle.dump(model, f)

    metrics = {
        "total_sales": int(len(df)),
        "median_price": round(float(df["price"].median()), 0),
        "r2": round(r2, 4),
        "mae": round(mae, 0),
        "rmse": round(rmse, 0),
        "mape_pct": round(mape, 2),
        "top_features": imp,
    }
    (proc_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


class HouseValuator:
    def __init__(self, proc_dir: Path) -> None:
        with (proc_dir / "house_model.pkl").open("rb") as f:
            self.model: HistGradientBoostingRegressor = pickle.load(f)

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = pd.DataFrame(
            [
                {
                    "bedrooms": payload["bedrooms"],
                    "bathrooms": payload["bathrooms"],
                    "sqft_living": payload["sqft_living"],
                    "sqft_lot": payload.get("sqft_lot", 6000),
                    "floors": payload.get("floors", 1.5),
                    "waterfront": int(payload.get("waterfront", 0)),
                    "view": int(payload.get("view", 0)),
                    "condition": int(payload.get("condition", 3)),
                    "grade": int(payload["grade"]),
                    "yr_built": int(payload["yr_built"]),
                    "lat": float(payload.get("lat", 47.61)),
                    "long": float(payload.get("long", -122.22)),
                    "yr_renovated": 0,
                }
            ]
        )
        feat = engineer_features(row)[FEATURE_COLS]
        price = float(np.expm1(self.model.predict(feat)[0]))
        return {"predicted_price": round(price, 0), "price_per_sqft": round(price / max(payload["sqft_living"], 1), 2)}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(train_house_model(root), indent=2))
