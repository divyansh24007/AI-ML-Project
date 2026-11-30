from __future__ import annotations

import numpy as np
import pandas as pd

from src.services.featurization import build_history_features_fit, create_rating_split
from src.services.models.matrix_factorization import BiasedSVDRecommender
from src.services.prediction import predict_movie
from src.services.recommendation import discover_movies


def test_split_has_no_overlap_and_is_deterministic(synthetic_bundle) -> None:
    ds, _ = synthetic_bundle
    tr1, te1 = create_rating_split(ds.merged, test_size=0.20, random_state=42)
    tr2, te2 = create_rating_split(ds.merged, test_size=0.20, random_state=42)
    assert list(tr1.index) == list(tr2.index)
    assert list(te1.index) == list(te2.index)
    assert set(tr1.index).isdisjoint(set(te1.index))


def test_history_features_leave_one_out_prevents_target_leakage(synthetic_bundle) -> None:
    ds, _ = synthetic_bundle
    train, test = create_rating_split(ds.merged, test_size=0.25, random_state=42)

    test_perturbed = test.copy()
    test_perturbed["rating"] = 0.5

    x1, stats1 = build_history_features_fit(train, ds.genre_cols)
    x2, stats2 = build_history_features_fit(train, ds.genre_cols)
    assert np.allclose(x1.to_numpy(), x2.to_numpy())
    assert stats1 == stats2

    uid = int(train.iloc[0]["userId"])
    other_ratings = train[(train["userId"] == uid) & (train.index != train.index[0])]["rating"]
    expected_mean = float(other_ratings.mean()) if len(other_ratings) else stats1["global_mean"]
    assert np.isclose(float(x1.iloc[0]["user_history_mean"]), expected_mean)
    assert len(other_ratings) == int(x1.iloc[0]["user_history_count"])


def test_svd_audience_fallback_and_similar_items() -> None:
    svd = BiasedSVDRecommender(n_factors=6, n_iters=12, random_state=42)
    svd.fit(
        np.array([1, 1, 1, 2, 2, 2, 3, 3, 3], dtype=np.int64),
        np.array([10, 20, 30, 10, 20, 30, 10, 20, 30], dtype=np.int64),
        np.array([5.0, 4.9, 1.5, 4.8, 5.0, 1.8, 1.5, 1.6, 5.0], dtype=np.float64),
    )

    preds, fb, reasons = svd.predict_movie_audience(np.array([10, 999], dtype=np.int64))
    assert np.all(np.isfinite(preds))
    assert list(fb) == [False, True]
    assert reasons[0] is None and reasons[1] is not None

    sims = svd.similar_items(10, limit=2)
    sim_ids = [mid for mid, _ in sims]
    assert 10 not in sim_ids
    assert sim_ids[0] == 20  # Items 10 and 20 share identical taste polarization


def test_audience_prediction_bounds_explanations_and_cold_start(synthetic_bundle) -> None:
    ds, bundle = synthetic_bundle
    movie_row = ds.movies[ds.movies["movieId"] == 2].iloc[0]

    res = predict_movie(
        bundle,
        movie_row,
        model_name="Matrix Factorization (SVD)",
        movies_df=ds.movies,
    )
    assert res.ok and res.value is not None
    assert 0.5 <= res.value.estimate <= 5.0
    assert 0.5 <= res.value.consensus_rating <= 5.0
    assert res.value.confidence_label
    assert res.value.verdict_tier
    assert set(res.value.predictions_by_model.keys()) == {
        "Ensemble Consensus",
        "Global Mean Baseline",
        "Ridge Regression",
        "Random Forest Regressor",
        "Matrix Factorization (SVD)",
    }
    assert set(res.value.model_explanations.keys()) == set(res.value.predictions_by_model.keys())

    # Unseen movie ID triggers honest cold-start fallback disclosure
    unseen_row = pd.Series({
        "movieId": 999999,
        "title": "Brand New Mystery (2026)",
        "year": 2026,
        "genres": "Drama",
        "industry": "Global",
        "movie_count": 0,
        "movie_mean": np.nan,
        **{c: 1 if c == "genre__Drama" else 0 for c in ds.genre_cols},
    })
    cold = predict_movie(bundle, unseen_row, model_name="Matrix Factorization (SVD)", movies_df=ds.movies)
    assert cold.ok and cold.value is not None
    assert cold.value.is_fallback is True
    assert cold.value.fallback_reason is not None


def test_discover_movies_filters_and_sorting(synthetic_bundle) -> None:
    ds, bundle = synthetic_bundle

    sci_fi = discover_movies(bundle, ds.movies, limit=10, min_ratings=0, genre="Sci-Fi", sort_by="consensus")
    assert sci_fi.ok and sci_fi.value is not None
    sci_ids = [item.movie.movie_id for item in sci_fi.value]
    assert set(sci_ids) == {2, 3, 6}
    assert all(0.5 <= item.consensus_score <= 5.0 for item in sci_fi.value)

    classic = discover_movies(bundle, ds.movies, limit=10, min_ratings=0, era="classic", sort_by="community")
    assert classic.ok and classic.value is not None
    classic_ids = {item.movie.movie_id for item in classic.value}
    assert 6 in classic_ids or 7 in classic_ids
    assert all(item.movie.year < 1990 for item in classic.value)
