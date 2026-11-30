from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException, Query

from src.core.config import BUNDLE_PATH, FRONTEND_WEB_DIR, OUTPUT_DIR, RATING_MAX, RATING_MIN
from src.core.errors import BundleIncompatibleError, DatasetSetupError
from src.db.catalog_repo import (
    get_user_actual_rating,
    get_user_profile_summary,
    resolve_movie_query,
    row_to_movie_record,
)
from src.db.dataset_loader import DatasetBundle, load_dataset
from src.schemas.api import MovieSummaryOut, PredictRequest
from src.services.prediction import predict_user_movie
from src.services.recommendation import recommend_for_user
from src.services.training import load_validated_bundle, train_and_save

router = APIRouter(prefix="/api/v1", tags=["cinerate"])


def _get_dataset_and_bundle() -> tuple[DatasetBundle, dict]:
    try:
        ds = load_dataset(download=False)
    except DatasetSetupError as exc:
        raise HTTPException(status_code=503, detail={"error_code": exc.error_code, "message": str(exc)}) from exc

    try:
        bundle = load_validated_bundle(bundle_path=BUNDLE_PATH, expected_fingerprint=ds.report.fingerprint)
    except BundleIncompatibleError:
        bundle = train_and_save(force=False, dataset=ds)
    return ds, bundle


def _movie_record_to_dict(rec) -> dict[str, Any]:
    return MovieSummaryOut(
        movie_id=rec.movie_id,
        title=rec.title,
        year=rec.year,
        genres=list(rec.genres),
        imdb_id=rec.imdb_id,
        tmdb_id=rec.tmdb_id,
        community_mean=round(rec.community_mean, 4) if rec.community_mean is not None else None,
        community_count=rec.community_count,
        tags=list(rec.tags),
    ).model_dump()


@lru_cache(maxsize=1)
def _load_poster_manifest() -> dict[str, Any]:
    manifest_path = FRONTEND_WEB_DIR / "assets" / "posters_manifest.json"
    if not manifest_path.exists():
        return {"sheet_width": 2336, "sheet_height": 1744, "order": [], "posters": []}
    return json.loads(manifest_path.read_text(encoding="utf-8"))


@router.get("/health")
def health() -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    return {
        "status": "ok",
        "dataset_fingerprint": ds.report.fingerprint,
        "ratings_rows": ds.report.ratings_valid_rows,
        "movies_count": ds.report.movies_count,
        "users_count": ds.report.users_count,
        "tags_rows": ds.report.tags_rows,
        "schema_version": bundle["schema_version"],
        "best_model_name": bundle["best_model_name"],
        "best_personalization_model": bundle["best_personalization_model"],
        "run_id": bundle.get("run_id"),
    }


@router.get("/posters")
def get_posters(user_id: int | None = Query(default=None, ge=1)) -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    manifest = _load_poster_manifest()
    posters_by_index = {int(item["index"]): item for item in manifest.get("posters", [])}
    order = manifest.get("order") or list(range(len(posters_by_index)))

    movie_lookup = ds.movies.set_index("movieId")
    selected_entries = []
    for slot, idx in enumerate(order):
        meta = posters_by_index.get(int(idx))
        if not meta:
            continue
        movie_id = int(meta["movie_id"])
        if movie_id in movie_lookup.index:
            selected_entries.append((slot, int(idx), meta, movie_id))

    svd_scores_map: dict[int, float] = {}
    actual_map: dict[int, float] = {}
    if user_id is not None and selected_entries:
        candidate_ids = np.array([entry[3] for entry in selected_entries], dtype=np.int64)
        raw_scores, _, _ = bundle["svd"].score_user_candidates(int(user_id), candidate_ids)
        clipped = np.clip(raw_scores, RATING_MIN, RATING_MAX)
        svd_scores_map = {int(mid): round(float(score), 2) for mid, score in zip(candidate_ids, clipped)}
        user_rows = ds.ratings[ds.ratings["userId"] == int(user_id)]
        if not user_rows.empty:
            actual_map = {int(r.movieId): float(r.rating) for r in user_rows[["movieId", "rating"]].itertuples(index=False)}

    items = []
    for slot, idx, meta, movie_id in selected_entries:
        row = movie_lookup.loc[movie_id].to_dict()
        row["movieId"] = movie_id
        rec = row_to_movie_record(row)
        items.append({
            "slot": slot,
            "index": idx,
            "sheet": meta["sheet"],
            "box": meta["box"],
            "spine_color": meta["spine_color"],
            "movie": _movie_record_to_dict(rec),
            "predicted_rating": svd_scores_map.get(movie_id),
            "actual_rating": actual_map.get(movie_id),
        })

    return {
        "sheet_width": manifest.get("sheet_width", 2336),
        "sheet_height": manifest.get("sheet_height", 1744),
        "items": items,
    }


@router.get("/users")
def list_users() -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    counts = ds.ratings.groupby("userId")["rating"].agg(["count", "mean"]).reset_index()
    featured = counts.sort_values("count", ascending=False).head(8)["userId"].astype(int).tolist()
    return {
        "user_ids": bundle["user_ids"],
        "total_users": len(bundle["user_ids"]),
        "featured_user_ids": sorted(set([1] + featured)),
    }


@router.get("/users/{user_id}")
def get_user(user_id: int) -> dict[str, Any]:
    ds, _ = _get_dataset_and_bundle()
    res = get_user_profile_summary(user_id, ds.ratings, ds.movies)
    if not res.ok or res.value is None:
        raise HTTPException(status_code=404, detail={"error_code": res.error_code, "message": res.user_message})

    user_ratings = (
        ds.ratings[ds.ratings["userId"] == user_id]
        .merge(ds.movies[["movieId", "title", "year", "genres"]], on="movieId", how="left")
        .sort_values(["rating", "timestamp"], ascending=[False, False])
        .head(8)
    )
    recent = [
        {
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "year": int(r["year"]),
            "genres": [g for g in str(r["genres"]).split("|") if g and g != "(no genres listed)"],
            "rating": float(r["rating"]),
        }
        for _, r in user_ratings.iterrows()
    ]
    summary = res.value
    return {
        "user_id": summary.user_id,
        "rating_count": summary.rating_count,
        "mean_rating": round(summary.mean_rating, 3) if summary.mean_rating is not None else None,
        "top_genres": list(summary.top_genres),
        "genre_affinities": dict(summary.genre_affinities),
        "data_scope": summary.data_scope,
        "recent_ratings": recent,
    }


@router.get("/movies/search")
def search_movies(
    q: str = Query(default="", min_length=0),
    limit: int = Query(default=25, ge=1, le=50),
) -> dict[str, Any]:
    ds, _ = _get_dataset_and_bundle()
    query = q.strip()
    if not query:
        popular = ds.movies.sort_values(["movie_count", "movie_mean"], ascending=[False, False]).head(limit)
        return {
            "query": "",
            "mode": "popular_catalogue",
            "items": [_movie_record_to_dict(row_to_movie_record(row)) for _, row in popular.iterrows()],
        }

    found = resolve_movie_query(query, ds.movies, ds.links, limit=limit)
    return {
        "query": query,
        "mode": "search",
        "items": [_movie_record_to_dict(row_to_movie_record(row)) for _, row in found.iterrows()],
    }


@router.post("/predict")
def predict(req: PredictRequest) -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    matches = ds.movies[ds.movies["movieId"] == int(req.movie_id)]
    if matches.empty:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "MOVIE_NOT_FOUND", "message": f"MovieLens ID {req.movie_id} was not found in the local catalogue."},
        )
    row = matches.iloc[0]
    res = predict_user_movie(
        bundle,
        req.user_id,
        row,
        ratings=ds.ratings,
        model_name=req.model_name,
    )
    if not res.ok or res.value is None:
        raise HTTPException(status_code=400, detail={"error_code": res.error_code, "message": res.user_message})

    val = res.value
    rec = row_to_movie_record(row)
    return {
        "user_id": val.user_id,
        "movie": _movie_record_to_dict(rec),
        "selected_model": val.model_name,
        "estimate": round(float(val.estimate), 4),
        "rating_scale": [RATING_MIN, RATING_MAX],
        "is_fallback": val.is_fallback,
        "fallback_reason": val.fallback_reason,
        "actual_rating": val.actual_rating,
        "actual_rating_source": val.actual_rating_source,
        "predictions_by_model": {k: round(float(v), 4) for k, v in val.predictions_by_model.items()},
    }


@router.get("/recommend/{user_id}")
def recommend(
    user_id: int,
    limit: int = Query(default=12, ge=1, le=32),
    min_ratings: int = Query(default=5, ge=0, le=200),
    genre: str | None = Query(default=None),
) -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    res = recommend_for_user(
        bundle,
        user_id,
        ds.movies,
        ds.ratings,
        limit=limit,
        min_ratings=min_ratings,
        genre=genre,
        include_seen=False,
    )
    if not res.ok or res.value is None:
        status = 404 if res.error_code == "UNKNOWN_USER_ID" else 400
        raise HTTPException(status_code=status, detail={"error_code": res.error_code, "message": res.user_message})

    items = res.value
    is_fb = items[0].is_fallback if items else False
    fb_reason = items[0].fallback_reason if items else None
    return {
        "user_id": user_id,
        "model_name": "Matrix Factorization (SVD)",
        "is_fallback": is_fb,
        "fallback_reason": fb_reason,
        "count": len(items),
        "items": [
            {
                "movie": _movie_record_to_dict(item.movie),
                "score": round(float(item.score), 4),
                "score_kind": item.score_kind,
                "model_name": item.model_name,
            }
            for item in items
        ],
    }


@router.get("/insights")
def insights() -> dict[str, Any]:
    ds, _ = _get_dataset_and_bundle()
    ratings = ds.ratings
    movies = ds.movies
    merged = ds.merged
    tags = ds.tags

    dist_series = ratings["rating"].value_counts().sort_index()
    rating_distribution = [
        {"rating": float(star), "label": f"{star:.1f}", "count": int(cnt)}
        for star, cnt in dist_series.items()
    ]

    genre_rows = merged[["rating", "genres"]].assign(genre=merged["genres"].str.split("|")).explode("genre")
    genre_rows = genre_rows[(genre_rows["genre"] != "") & (genre_rows["genre"] != "(no genres listed)")]
    genre_agg = (
        genre_rows.groupby("genre")["rating"]
        .agg(mean="mean", count="count")
        .sort_values("mean", ascending=False)
    )
    genre_summary = [
        {"genre": str(g), "mean": round(float(r["mean"]), 4), "count": int(r["count"])}
        for g, r in genre_agg.iterrows()
    ]

    top_movies_df = movies.nlargest(12, "movie_count")[["movieId", "title", "year", "genres", "movie_mean", "movie_count"]]
    most_rated = [
        {
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "year": int(r["year"]),
            "mean": round(float(r["movie_mean"]), 3),
            "count": int(r["movie_count"]),
        }
        for _, r in top_movies_df.iterrows()
    ]

    decade_df = movies[movies["year"] >= 1920].copy()
    decade_df["decade"] = (decade_df["year"] // 10) * 10
    decade_agg = decade_df.groupby("decade").agg(movies=("movieId", "count"), mean_rating=("movie_mean", "mean")).sort_index()
    decades = [
        {"decade": f"{int(d)}s", "movies": int(r["movies"]), "mean_rating": round(float(r["mean_rating"]), 3)}
        for d, r in decade_agg.iterrows()
    ]

    top_tags = []
    if not tags.empty:
        tag_counts = (
            tags.assign(tag_lower=tags["tag_clean"].str.lower())
            .groupby("tag_lower")["tag_clean"]
            .agg(count="count", label="first")
            .sort_values("count", ascending=False)
            .head(15)
        )
        top_tags = [{"tag": str(r["label"]), "count": int(r["count"])} for _, r in tag_counts.iterrows()]

    sample_rows = [
        {
            "user_id": int(r["userId"]),
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "genres": str(r["genres"]),
            "year": int(r["year"]),
            "rating": float(r["rating"]),
        }
        for _, r in merged.head(12).iterrows()
    ]

    return {
        "validation_report": {
            "ratings_raw_rows": ds.report.ratings_raw_rows,
            "ratings_valid_rows": ds.report.ratings_valid_rows,
            "ratings_excluded_rows": ds.report.ratings_excluded_rows,
            "duplicate_movies_removed": ds.report.duplicate_movies_removed,
            "missing_year_count": ds.report.missing_year_count,
            "movies_count": ds.report.movies_count,
            "users_count": ds.report.users_count,
            "genres_count": len(ds.genre_names),
            "tags_rows": ds.report.tags_rows,
            "fingerprint": ds.report.fingerprint,
        },
        "genre_names": ds.genre_names,
        "rating_distribution": rating_distribution,
        "genre_summary": genre_summary,
        "most_rated": most_rated,
        "decades": decades,
        "top_tags": top_tags,
        "sample_rows": sample_rows,
    }


@router.get("/evaluation")
def evaluation() -> dict[str, Any]:
    _, bundle = _get_dataset_and_bundle()
    charts = []
    chart_specs = [
        ("model_comparison.png", "Primary Model Error Comparison (MAE & RMSE)"),
        ("actual_vs_predicted.png", f"Held-Out Actual vs Predicted — {bundle['best_model_name']}"),
        ("residual_distribution.png", f"Prediction Residual Histogram — {bundle['best_model_name']}"),
        ("feature_importance.png", "Top Random Forest Feature Importances"),
        ("rating_distribution.png", "MovieLens Rating Distribution"),
        ("average_rating_by_genre.png", "Average Rating by Genre"),
        ("most_rated_movies.png", "Most Rated Titles in MovieLens"),
    ]
    for filename, caption in chart_specs:
        if (OUTPUT_DIR / filename).exists():
            charts.append({"url": f"/outputs/{filename}", "filename": filename, "caption": caption})

    return {
        "schema_version": bundle["schema_version"],
        "run_id": bundle.get("run_id"),
        "created_at_utc": bundle.get("created_at_utc"),
        "dataset_fingerprint": bundle["dataset_fingerprint"],
        "split_kind": bundle.get("split_kind", "random_rating_80_20"),
        "random_state": bundle.get("random_state", 42),
        "train_rows": bundle.get("train_rows"),
        "test_rows": bundle.get("test_rows"),
        "best_model_name": bundle["best_model_name"],
        "best_personalization_model": bundle.get("best_personalization_model"),
        "config": bundle.get("config", {}),
        "library_versions": bundle.get("library_versions", {}),
        "primary_metrics": sorted(bundle["metrics"], key=lambda r: r["RMSE"]),
        "secondary_metrics": bundle.get("secondary_metrics", []),
        "charts": charts,
    }
