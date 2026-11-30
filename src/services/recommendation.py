from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import RATING_MAX, RATING_MIN
from src.db.catalog_repo import row_to_movie_record
from src.schemas.domain import RecommendationItem, ServiceResult


def recommend_for_user(
    bundle: dict,
    user_id: int,
    movies: pd.DataFrame,
    ratings: pd.DataFrame,
    *,
    limit: int = 8,
    min_ratings: int = 5,
    genre: str | None = None,
    include_seen: bool = False,
) -> ServiceResult[list[RecommendationItem]]:
    """Generate personalized recommendations using Matrix Factorization (SVD).

    Excludes movies already rated by user_id by default, sorts deterministically by
    (-predicted_score, -movie_count, movieId), and reports fallback status honestly
    when user_id lacks trained latent factors.
    """
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return ServiceResult.failure("INVALID_USER_ID", "User ID must be a positive integer.")

    if uid not in set(bundle["user_ids"]):
        return ServiceResult.failure(
            "UNKNOWN_USER_ID",
            f"User ID {uid} does not exist in the MovieLens profile catalogue. Select a profile between 1 and {max(bundle['user_ids'])}.",
        )

    candidates = movies.copy()
    if not include_seen:
        already_seen = set(ratings.loc[ratings["userId"] == uid, "movieId"].astype(int))
        candidates = candidates[~candidates["movieId"].isin(already_seen)]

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

    if candidates.empty:
        return ServiceResult.success([])

    svd = bundle["svd"]
    item_ids = candidates["movieId"].to_numpy(dtype=np.int64)
    raw_scores, is_fallback, fallback_reason = svd.score_user_candidates(uid, item_ids)
    clipped_scores = np.clip(raw_scores, RATING_MIN, RATING_MAX)

    scored = candidates.copy()
    scored["predicted_score"] = clipped_scores
    scored = scored.sort_values(
        ["predicted_score", "movie_count", "movieId"],
        ascending=[False, False, True],
    ).head(max(1, min(limit, 40)))

    model_label = "Matrix Factorization (SVD)"
    items = [
        RecommendationItem(
            movie=row_to_movie_record(row),
            score=float(row["predicted_score"]),
            score_kind="estimated rating (0.5-5.0 scale)",
            model_name=model_label,
            is_fallback=bool(is_fallback),
            fallback_reason=fallback_reason,
        )
        for _, row in scored.iterrows()
    ]
    return ServiceResult.success(items)
