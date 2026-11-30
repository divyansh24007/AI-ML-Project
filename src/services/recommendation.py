from __future__ import annotations

import numpy as np
import pandas as pd

from src.db.catalog_repo import row_to_movie_record
from src.schemas.domain import DiscoveryItem, ServiceResult
from src.services.prediction import _compute_batch_movie_predictions


def discover_movies(
    bundle: dict,
    movies: pd.DataFrame,
    *,
    limit: int = 12,
    min_ratings: int = 10,
    industry: str = "All",
    genre: str = "All",
    era: str = "All",
    sort_by: str = "consensus",
) -> ServiceResult[list[DiscoveryItem]]:
    """Discover and rank movies across the catalogue using realistic ML predictions."""
    candidates = movies.copy()

    if industry and industry.lower() != "all":
        candidates = candidates[candidates["industry"].str.lower() == industry.strip().lower()]

    if min_ratings > 0:
        candidates = candidates[candidates["movie_count"] >= int(min_ratings)]

    if genre and genre.strip() and genre.strip().lower() != "all":
        target_genre = genre.strip()
        col = f"genre__{target_genre}"
        if col in candidates.columns:
            candidates = candidates[candidates[col] == 1]
        else:
            candidates = candidates[
                candidates["genres"].astype(str).str.contains(target_genre, case=False, regex=False)
            ]

    if era and era.lower() != "all":
        if era == "classic":
            candidates = candidates[candidates["year"] < 1990]
        elif era == "1990s-2000s":
            candidates = candidates[(candidates["year"] >= 1990) & (candidates["year"] < 2010)]
        elif era == "modern":
            candidates = candidates[candidates["year"] >= 2010]

    if candidates.empty:
        return ServiceResult.success([])

    # Limit candidate scoring pool cleanly by popularity for snappy latency while preserving full Bollywood pool
    if len(candidates) > 1500:
        candidates = candidates.sort_values(["movie_count", "movie_mean"], ascending=[False, False]).head(1500).copy()

    batch = _compute_batch_movie_predictions(bundle, candidates)
    model_key_map = {
        "consensus": "Ensemble Consensus",
        "svd": "Matrix Factorization (SVD)",
        "ridge": "Ridge Regression",
        "rf": "Random Forest Regressor",
    }
    chosen_model = model_key_map.get(sort_by.lower(), "Ensemble Consensus")

    scored = candidates.copy()
    scored["consensus_score"] = batch["Ensemble Consensus"]
    if sort_by.lower() == "community":
        scored["rank_score"] = scored["movie_mean"].astype(float)
        model_label = "Community Average"
    else:
        scored["rank_score"] = batch[chosen_model]
        model_label = chosen_model

    scored = scored.sort_values(
        ["rank_score", "movie_count", "movieId"],
        ascending=[False, False, True],
    ).head(max(1, min(limit, 48)))

    items = [
        DiscoveryItem(
            movie=row_to_movie_record(row),
            score=float(row["rank_score"]),
            consensus_score=float(row["consensus_score"]),
            model_name=model_label,
            is_fallback=bool(int(row.get("movie_count", 0) or 0) == 0),
        )
        for _, row in scored.iterrows()
    ]
    return ServiceResult.success(items)
