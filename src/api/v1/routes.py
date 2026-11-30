from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import numpy as np
from fastapi import APIRouter, HTTPException, Query

from src.core.config import BUNDLE_PATH, FRONTEND_WEB_DIR, OUTPUT_DIR, RATING_MAX, RATING_MIN
from src.core.errors import BundleIncompatibleError, DatasetSetupError
from src.db.catalog_repo import resolve_movie_query, row_to_movie_record
from src.db.dataset_loader import DatasetBundle, load_dataset
from src.schemas.api import MovieSummaryOut, PredictRequest, SimilarMovieOut
from src.services.prediction import _compute_batch_movie_predictions, predict_movie
from src.services.recommendation import discover_movies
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
        industry=rec.industry,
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
        "bollywood_movies_count": ds.report.bollywood_movies_count,
        "hollywood_movies_count": ds.report.hollywood_movies_count,
        "south_movies_count": ds.report.south_movies_count,
        "extension_ratings_count": ds.report.extension_ratings_count,
        "tags_rows": ds.report.tags_rows,
        "schema_version": bundle["schema_version"],
        "best_model_name": bundle["best_model_name"],
        "run_id": bundle.get("run_id"),
    }


@router.get("/posters")
def get_posters() -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    manifest = _load_poster_manifest()
    posters_by_index = {int(item["index"]): item for item in manifest.get("posters", [])}
    order = manifest.get("order") or list(range(len(posters_by_index)))

    movie_lookup = ds.movies.set_index("movieId")
    selected_entries = []
    selected_rows = []
    for slot, idx in enumerate(order):
        meta = posters_by_index.get(int(idx))
        if not meta:
            continue
        movie_id = int(meta["movie_id"])
        if movie_id in movie_lookup.index:
            row = movie_lookup.loc[movie_id].to_dict()
            row["movieId"] = movie_id
            selected_entries.append((slot, int(idx), meta, row))
            selected_rows.append(row)

    consensus_map: dict[int, float] = {}
    if selected_rows:
        import pandas as pd

        batch = _compute_batch_movie_predictions(bundle, pd.DataFrame(selected_rows))
        for row, score in zip(selected_rows, batch["Ensemble Consensus"]):
            consensus_map[int(row["movieId"])] = round(float(score), 2)

    items = []
    for slot, idx, meta, row in selected_entries:
        rec = row_to_movie_record(row)
        items.append({
            "slot": slot,
            "index": idx,
            "sheet": meta["sheet"],
            "box": meta["box"],
            "spine_color": meta["spine_color"],
            "movie": _movie_record_to_dict(rec),
            "predicted_rating": consensus_map.get(rec.movie_id),
        })

    return {
        "sheet_width": manifest.get("sheet_width", 2336),
        "sheet_height": manifest.get("sheet_height", 1744),
        "items": items,
    }


@router.get("/movies/search")
def search_movies(
    q: str = Query(default="", min_length=0),
    industry: str = Query(default="All"),
    limit: int = Query(default=25, ge=1, le=50),
) -> dict[str, Any]:
    ds, _ = _get_dataset_and_bundle()
    pool = ds.movies
    if industry and industry.lower() != "all":
        pool = pool[pool["industry"].str.lower() == industry.strip().lower()]

    query = q.strip()
    if not query:
        popular = pool.sort_values(["movie_count", "movie_mean"], ascending=[False, False]).head(limit)
        return {
            "query": "",
            "mode": "popular_catalogue",
            "items": [_movie_record_to_dict(row_to_movie_record(row)) for _, row in popular.iterrows()],
        }

    found = resolve_movie_query(query, pool, ds.links, limit=limit)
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
    res = predict_movie(
        bundle,
        row,
        model_name=req.model_name,
        movies_df=ds.movies,
    )
    if not res.ok or res.value is None:
        raise HTTPException(status_code=400, detail={"error_code": res.error_code, "message": res.user_message})

    val = res.value
    rec = row_to_movie_record(row)
    similar_out = [
        SimilarMovieOut(
            movie=MovieSummaryOut(**_movie_record_to_dict(sim_rec)),
            similarity=round(sim_score, 3),
            predicted_rating=round(pred_score, 2),
        ).model_dump()
        for sim_rec, sim_score, pred_score in val.similar_movies
    ]
    return {
        "movie": _movie_record_to_dict(rec),
        "selected_model": val.model_name,
        "estimate": round(float(val.estimate), 2),
        "consensus_rating": round(float(val.consensus_rating), 2),
        "rating_scale": [RATING_MIN, RATING_MAX],
        "is_fallback": val.is_fallback,
        "fallback_reason": val.fallback_reason,
        "confidence_label": val.confidence_label,
        "verdict_tier": val.verdict_tier,
        "predictions_by_model": {k: round(float(v), 2) for k, v in val.predictions_by_model.items()},
        "model_explanations": dict(val.model_explanations),
        "similar_movies": similar_out,
    }


@router.get("/discover")
def discover(
    limit: int = Query(default=12, ge=1, le=48),
    min_ratings: int = Query(default=10, ge=0, le=200),
    industry: str = Query(default="All"),
    genre: str = Query(default="All"),
    era: str = Query(default="All"),
    sort_by: str = Query(default="consensus"),
) -> dict[str, Any]:
    ds, bundle = _get_dataset_and_bundle()
    res = discover_movies(
        bundle,
        ds.movies,
        limit=limit,
        min_ratings=min_ratings,
        industry=industry,
        genre=genre,
        era=era,
        sort_by=sort_by,
    )
    if not res.ok or res.value is None:
        raise HTTPException(status_code=400, detail={"error_code": res.error_code, "message": res.user_message})

    items = res.value
    model_used = items[0].model_name if items else "Ensemble Consensus"
    return {
        "model_name": model_used,
        "industry": industry,
        "genre": genre,
        "era": era,
        "count": len(items),
        "items": [
            {
                "movie": _movie_record_to_dict(item.movie),
                "score": round(float(item.score), 2),
                "consensus_score": round(float(item.consensus_score), 2),
                "model_name": item.model_name,
            }
            for item in items
        ],
    }


def _industry_highlights(movies_df, industry: str, limit: int = 10) -> list[dict[str, Any]]:
    subset = (
        movies_df[movies_df["industry"] == industry]
        .sort_values(["movie_count", "movie_mean"], ascending=[False, False])
        .head(limit)
    )
    return [
        {
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "year": int(r["year"]),
            "genres": str(r["genres"]),
            "mean": round(float(r["movie_mean"]), 2),
            "count": int(r["movie_count"]),
        }
        for _, r in subset.iterrows()
    ]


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

    top_movies_df = movies.nlargest(12, "movie_count")[["movieId", "title", "year", "industry", "genres", "movie_mean", "movie_count"]]
    most_rated = [
        {
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "year": int(r["year"]),
            "industry": str(r["industry"]),
            "mean": round(float(r["movie_mean"]), 2),
            "count": int(r["movie_count"]),
        }
        for _, r in top_movies_df.iterrows()
    ]

    bollywood_highlights = _industry_highlights(movies, "Bollywood", limit=10)
    hollywood_highlights = _industry_highlights(movies, "Hollywood", limit=10)
    south_highlights = _industry_highlights(movies, "South Indian", limit=10)

    top_tags = []
    if not tags.empty:
        tag_counts = (
            tags.assign(tag_lower=tags["tag_clean"].str.lower())
            .groupby("tag_lower")["tag_clean"]
            .agg(count="count", label="first")
            .sort_values("count", ascending=False)
            .head(18)
        )
        top_tags = [{"tag": str(r["label"]), "count": int(r["count"])} for _, r in tag_counts.iterrows()]

    sample_rows = [
        {
            "movie_id": int(r["movieId"]),
            "title": str(r["title"]),
            "industry": str(r["industry"]),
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
            "bollywood_movies_count": ds.report.bollywood_movies_count,
            "hollywood_movies_count": ds.report.hollywood_movies_count,
            "south_movies_count": ds.report.south_movies_count,
            "extension_ratings_count": ds.report.extension_ratings_count,
            "genres_count": len(ds.genre_names),
            "tags_rows": ds.report.tags_rows,
            "fingerprint": ds.report.fingerprint,
        },
        "genre_names": ds.genre_names,
        "rating_distribution": rating_distribution,
        "genre_summary": genre_summary,
        "most_rated": most_rated,
        "hollywood_highlights": hollywood_highlights,
        "south_highlights": south_highlights,
        "bollywood_highlights": bollywood_highlights,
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
        ("rating_distribution.png", "Dataset Rating Distribution"),
        ("average_rating_by_genre.png", "Average Rating by Genre"),
        ("most_rated_movies.png", "Most Rated Titles in Dataset"),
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
        "config": bundle.get("config", {}),
        "library_versions": bundle.get("library_versions", {}),
        "primary_metrics": sorted(bundle["metrics"], key=lambda r: r["RMSE"]),
        "secondary_metrics": bundle.get("secondary_metrics", []),
        "charts": charts,
    }
