"""Backward-compatible wrapper around src.services ML training and movie prediction."""
from __future__ import annotations

import pandas as pd

from src.core.config import BUNDLE_PATH, MODEL_DIR, OUTPUT_DIR
from src.db.dataset_loader import load_dataset
from src.services.prediction import predict_movie as _predict_movie_service
from src.services.recommendation import discover_movies as _discover_service
from src.services.training import train_and_save


def predict_movie(bundle: dict, movie_row: pd.Series | dict, model_name: str | None = None) -> dict:
    res = _predict_movie_service(bundle, movie_row, model_name=model_name)
    if not res.ok or res.value is None:
        raise ValueError(res.user_message or "Prediction failed")
    val = res.value
    return {
        "selected_model": val.model_name,
        "predicted_rating": float(val.estimate),
        "consensus_rating": float(val.consensus_rating),
        "predictions": dict(val.predictions_by_model),
        "is_fallback": val.is_fallback,
        "fallback_reason": val.fallback_reason,
    }


def discover_movies(bundle: dict, movies: pd.DataFrame, limit: int = 12, industry: str = "All") -> pd.DataFrame:
    res = _discover_service(bundle, movies, limit=limit, industry=industry)
    if not res.ok or res.value is None or not res.value:
        return movies.iloc[0:0].copy()
    score_by_id = {item.movie.movie_id: item.score for item in res.value}
    ordered_ids = [item.movie.movie_id for item in res.value]
    subset = movies[movies["movieId"].isin(ordered_ids)].copy()
    subset["predicted_rating"] = subset["movieId"].map(score_by_id)
    return subset.sort_values(["predicted_rating", "movie_count"], ascending=[False, False]).head(limit)


__all__ = ["BUNDLE_PATH", "MODEL_DIR", "OUTPUT_DIR", "predict_movie", "discover_movies", "train_and_save", "load_dataset"]
