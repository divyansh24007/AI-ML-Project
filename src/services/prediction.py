from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import RATING_MAX, RATING_MIN
from src.db.catalog_repo import row_to_movie_record
from src.schemas.domain import PredictionResult, ServiceResult
from src.services.featurization import build_history_features_infer


def _confidence_from_count(rating_count: int) -> str:
    if rating_count >= 50:
        return f"High Support ({rating_count:,} ratings)"
    if rating_count >= 12:
        return f"Moderate Support ({rating_count:,} ratings)"
    if rating_count >= 1:
        return f"Low Sample · Regularized ({rating_count:,} ratings)"
    return "Cold Start (0 historical ratings)"


def _verdict_from_score(score: float) -> str:
    if score >= 4.10:
        return "Critically Acclaimed"
    if score >= 3.65:
        return "Well-Received"
    if score >= 3.10:
        return "Mixed Audience Response"
    return "Niche / Below Average"


def _compute_batch_movie_predictions(bundle: dict, movies_df: pd.DataFrame) -> dict[str, np.ndarray]:
    """Compute neutral audience-level predictions for every row in movies_df across all models."""
    n = len(movies_df)
    if n == 0:
        empty = np.empty(0, dtype=float)
        return {
            "Ensemble Consensus": empty,
            "Matrix Factorization (SVD)": empty,
            "Ridge Regression": empty,
            "Random Forest Regressor": empty,
            "Global Mean Baseline": empty,
        }

    # Neutral unseen userId (-1) yields zero OHE user weight; add exact mean training user coefficient.
    ridge_frame = pd.DataFrame({
        "userId": np.full(n, -1, dtype=np.int64),
        "movieId": movies_df["movieId"].astype(int).to_numpy(),
        "year": movies_df["year"].astype(int).to_numpy(),
    })
    for col in bundle["genre_cols"]:
        ridge_frame[col] = movies_df[col].astype(int).to_numpy() if col in movies_df else 0

    ridge_cols = ["userId", "movieId", "year"] + bundle["genre_cols"]
    ridge_raw = bundle["ridge"].predict(ridge_frame[ridge_cols]) + float(bundle["ridge_neutral_user_offset"])
    ridge_preds = np.clip(ridge_raw, RATING_MIN, RATING_MAX)

    # Random Forest uses neutral training global mean + median user activity paired with training movie stats
    train_stats = bundle["train_stats"]
    rf_frame = ridge_frame.copy()
    rf_features = build_history_features_infer(rf_frame, train_stats, bundle["genre_cols"])
    rf_features["user_history_mean"] = float(train_stats["global_mean"])
    rf_features["user_history_count"] = float(bundle["median_user_history_count"])
    rf_preds = np.clip(bundle["random_forest"].predict(rf_features), RATING_MIN, RATING_MAX)

    # Matrix Factorization (SVD) audience expectation
    svd_raw, _, _ = bundle["svd"].predict_movie_audience(movies_df["movieId"].to_numpy(dtype=np.int64))
    svd_preds = np.clip(svd_raw, RATING_MIN, RATING_MAX)

    baseline_val = float(np.clip(train_stats["global_mean"], RATING_MIN, RATING_MAX))
    baseline_preds = np.full(n, baseline_val, dtype=float)

    consensus_preds = np.clip((svd_preds + ridge_preds + rf_preds) / 3.0, RATING_MIN, RATING_MAX)
    return {
        "Ensemble Consensus": consensus_preds,
        "Matrix Factorization (SVD)": svd_preds,
        "Ridge Regression": ridge_preds,
        "Random Forest Regressor": rf_preds,
        "Global Mean Baseline": baseline_preds,
    }


def predict_movie(
    bundle: dict,
    movie_row: pd.Series | dict,
    *,
    model_name: str | None = None,
    movies_df: pd.DataFrame | None = None,
) -> ServiceResult[PredictionResult]:
    """Predict realistic audience-level rating estimates for a single movie across all models."""
    row = dict(movie_row)
    movie_id = int(row["movieId"])
    frame = pd.DataFrame([row])
    batch = _compute_batch_movie_predictions(bundle, frame)

    svd_raw, svd_fb, svd_reasons = bundle["svd"].predict_movie_audience(np.array([movie_id], dtype=np.int64))
    is_fallback = bool(svd_fb[0])
    fallback_reason = svd_reasons[0]

    predictions = {name: float(vals[0]) for name, vals in batch.items()}
    selected = model_name or "Ensemble Consensus"
    if selected not in predictions:
        selected = "Ensemble Consensus"

    rating_count = int(row.get("movie_count", 0) or 0)
    estimate = predictions[selected]
    consensus = predictions["Ensemble Consensus"]

    train_stats = bundle["train_stats"]
    m_train_mean = train_stats["movie_mean"].get(movie_id)
    m_train_count = int(train_stats["movie_count"].get(movie_id, 0))
    explanations = {
        "Ensemble Consensus": (
            f"Balanced average of SVD ({predictions['Matrix Factorization (SVD)']:.2f}), "
            f"Ridge ({predictions['Ridge Regression']:.2f}), and Random Forest ({predictions['Random Forest Regressor']:.2f})."
        ),
        "Matrix Factorization (SVD)": (
            f"Combines training global mean ({train_stats['global_mean']:.2f}), learned item quality bias, "
            f"and average viewer dot-product across 20 latent factors"
            + (f" ({m_train_count} train ratings)." if m_train_count else " (cold-start fallback).")
        ),
        "Ridge Regression": (
            f"L2-regularized linear weight for movie #{movie_id}, release year ({int(row.get('year', 2000))}), "
            "and genre indicators centered by the mean training user bias."
        ),
        "Random Forest Regressor": (
            f"100-tree ensemble using training movie history ("
            + (f"mean {m_train_mean:.2f} over {m_train_count} ratings" if m_train_mean is not None else "global fallback")
            + "), release year, and genre flags under neutral user priors."
        ),
        "Global Mean Baseline": (
            f"Constant training-set average ({train_stats['global_mean']:.2f}) ignoring movie features."
        ),
    }

    # Find top similar movies via SVD latent cosine similarity
    similar_list = []
    if movies_df is not None and not movies_df.empty:
        neighbors = bundle["svd"].similar_items(movie_id, limit=12)
        lookup = movies_df.set_index("movieId")
        neighbor_rows = []
        neighbor_sims = []
        for n_mid, sim_score in neighbors:
            if n_mid in lookup.index:
                r = lookup.loc[n_mid]
                if int(r.get("movie_count", 0) or 0) >= 5:
                    n_dict = r.to_dict()
                    n_dict["movieId"] = n_mid
                    neighbor_rows.append(n_dict)
                    neighbor_sims.append(sim_score)
            if len(neighbor_rows) >= 6:
                break

        if neighbor_rows:
            n_df = pd.DataFrame(neighbor_rows)
            n_preds = _compute_batch_movie_predictions(bundle, n_df)["Ensemble Consensus"]
            for n_dict, sim_score, n_score in zip(neighbor_rows, neighbor_sims, n_preds):
                similar_list.append((row_to_movie_record(n_dict), float(sim_score), float(n_score)))

    return ServiceResult.success(
        PredictionResult(
            movie_id=movie_id,
            title=str(row.get("title", f"Movie {movie_id}")),
            estimate=estimate,
            model_name=selected,
            consensus_rating=consensus,
            rating_scale=(RATING_MIN, RATING_MAX),
            is_fallback=is_fallback,
            fallback_reason=fallback_reason,
            confidence_label=_confidence_from_count(rating_count),
            verdict_tier=_verdict_from_score(estimate),
            predictions_by_model=predictions,
            model_explanations=explanations,
            similar_movies=tuple(similar_list),
        )
    )
