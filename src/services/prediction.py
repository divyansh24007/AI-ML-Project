from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import RATING_MAX, RATING_MIN
from src.db.catalog_repo import get_user_actual_rating
from src.schemas.domain import PredictionResult, ServiceResult
from src.services.featurization import build_history_features_infer


def predict_user_movie(
    bundle: dict,
    user_id: int,
    movie_row: pd.Series | dict,
    ratings: pd.DataFrame | None = None,
    model_name: str | None = None,
) -> ServiceResult[PredictionResult]:
    """Predict a rating for (user_id, movie_row) with explicit fallback and actual-rating checks."""
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return ServiceResult.failure("INVALID_USER_ID", "User ID must be a positive integer.")

    if uid not in set(bundle["user_ids"]):
        # Allow predicting via documented fallback, but report cold-start status honestly.
        user_known = False
    else:
        user_known = True

    row = dict(movie_row)
    movie_id = int(row["movieId"])
    movie_known = movie_id in set(bundle["movie_ids"])
    year = int(row.get("year", 2000) or 2000)

    row_data = {"userId": uid, "movieId": movie_id, "year": year}
    for col in bundle["genre_cols"]:
        row_data[col] = int(row.get(col, 0))
    frame = pd.DataFrame([row_data])

    ridge_cols = ["userId", "movieId", "year"] + bundle["genre_cols"]
    ridge_pred = float(np.clip(bundle["ridge"].predict(frame[ridge_cols])[0], RATING_MIN, RATING_MAX))

    rf_features = build_history_features_infer(frame, bundle["stats"], bundle["genre_cols"])
    rf_pred = float(np.clip(bundle["random_forest"].predict(rf_features)[0], RATING_MIN, RATING_MAX))

    svd_raw, svd_fb, svd_reasons = bundle["svd"].predict_with_fallback(
        np.array([uid], dtype=np.int64),
        np.array([movie_id], dtype=np.int64),
    )
    svd_pred = float(np.clip(svd_raw[0], RATING_MIN, RATING_MAX))
    global_pred = float(np.clip(bundle["stats"]["global_mean"], RATING_MIN, RATING_MAX))

    predictions = {
        "Matrix Factorization (SVD)": svd_pred,
        "Ridge Regression": ridge_pred,
        "Random Forest Regressor": rf_pred,
        "Global Mean Baseline": global_pred,
    }

    selected = model_name or bundle.get("best_personalization_model", bundle["best_model_name"])
    if selected not in predictions:
        selected = bundle["best_model_name"]

    is_fallback = False
    fallback_reason = None
    if selected == "Matrix Factorization (SVD)" and bool(svd_fb[0]):
        is_fallback = True
        fallback_reason = svd_reasons[0]
    elif not user_known or not movie_known:
        is_fallback = True
        fallback_reason = (
            "Unseen user or movie ID; prediction falls back to global/item/user priors."
        )

    actual_rating = None
    actual_source = None
    if ratings is not None:
        observed_rating, _ = get_user_actual_rating(uid, movie_id, ratings)
        if observed_rating is not None:
            actual_rating = observed_rating
            held_out = bundle.get("held_out_pairs", set())
            if (uid, movie_id) in held_out:
                actual_source = "Historical MovieLens rating (held-out 20% evaluation pair)"
            else:
                actual_source = "Historical MovieLens rating (observed in training partition)"

    return ServiceResult.success(
        PredictionResult(
            user_id=uid,
            movie_id=movie_id,
            title=str(row.get("title", f"Movie {movie_id}")),
            estimate=predictions[selected],
            model_name=selected,
            rating_scale=(RATING_MIN, RATING_MAX),
            is_fallback=is_fallback,
            fallback_reason=fallback_reason,
            actual_rating=actual_rating,
            actual_rating_source=actual_source,
            predictions_by_model=predictions,
        )
    )
