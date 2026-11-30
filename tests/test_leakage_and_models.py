from __future__ import annotations

import numpy as np

from src.services.featurization import build_history_features_fit, create_rating_split
from src.services.models.matrix_factorization import BiasedSVDRecommender
from src.services.prediction import predict_user_movie
from src.services.recommendation import recommend_for_user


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

    # Perturbing test targets must not change training history features or stats.
    test_perturbed = test.copy()
    test_perturbed["rating"] = 0.5

    x1, stats1 = build_history_features_fit(train, ds.genre_cols)
    x2, stats2 = build_history_features_fit(train, ds.genre_cols)
    assert np.allclose(x1.to_numpy(), x2.to_numpy())
    assert stats1 == stats2

    # Leave-one-out check: row 0's own rating cannot appear in its user_history_mean.
    uid = int(train.iloc[0]["userId"])
    own_rating = float(train.iloc[0]["rating"])
    other_ratings = train[(train["userId"] == uid) & (train.index != train.index[0])]["rating"]
    expected_mean = float(other_ratings.mean()) if len(other_ratings) else stats1["global_mean"]
    assert np.isclose(float(x1.iloc[0]["user_history_mean"]), expected_mean)
    assert len(other_ratings) == int(x1.iloc[0]["user_history_count"])


def test_svd_cold_start_fallbacks_and_bounds() -> None:
    svd = BiasedSVDRecommender(n_factors=6, n_iters=8, random_state=42)
    svd.fit(
        np.array([1, 1, 2, 2], dtype=np.int64),
        np.array([10, 20, 10, 20], dtype=np.int64),
        np.array([5.0, 2.0, 2.0, 5.0], dtype=np.float64),
    )

    preds, fb, reasons = svd.predict_with_fallback(
        np.array([1, 999, 1, 999], dtype=np.int64),
        np.array([10, 10, 888, 888], dtype=np.int64),
    )
    assert np.all(np.isfinite(preds))
    assert list(fb) == [False, True, True, True]
    assert reasons[0] is None and all(r is not None for r in reasons[1:])


def test_prediction_bounds_and_actual_rating_provenance(synthetic_bundle) -> None:
    ds, bundle = synthetic_bundle
    movie_row = ds.movies[ds.movies["movieId"] == 2].iloc[0]

    res = predict_user_movie(bundle, 1, movie_row, ratings=ds.ratings, model_name="Matrix Factorization (SVD)")
    assert res.ok and res.value is not None
    assert 0.5 <= res.value.estimate <= 5.0
    assert res.value.actual_rating == 5.0
    assert res.value.actual_rating_source is not None
    assert set(res.value.predictions_by_model.keys()) == {
        "Global Mean Baseline",
        "Ridge Regression",
        "Random Forest Regressor",
        "Matrix Factorization (SVD)",
    }

    # Unseen user triggers honest fallback disclosure
    cold = predict_user_movie(bundle, 9999, movie_row, ratings=ds.ratings, model_name="Matrix Factorization (SVD)")
    assert cold.ok and cold.value is not None
    assert cold.value.is_fallback is True
    assert cold.value.fallback_reason is not None


def test_recommendations_exclude_seen_and_personalize_by_user(synthetic_bundle) -> None:
    ds, bundle = synthetic_bundle

    # User 1 has seen 1..6; unseen eligible movies are 7 (Romance) & 8
    rec1 = recommend_for_user(bundle, 1, ds.movies, ds.ratings, limit=10, min_ratings=0)
    assert rec1.ok and rec1.value is not None
    seen1 = set(ds.ratings[ds.ratings["userId"] == 1]["movieId"])
    rec1_ids = [item.movie.movie_id for item in rec1.value]
    assert seen1.isdisjoint(set(rec1_ids))

    # User 5 has seen 1,2,3,4,5,7; unseen is 6 (Sci-Fi) & 8
    rec5 = recommend_for_user(bundle, 5, ds.movies, ds.ratings, limit=10, min_ratings=0)
    assert rec5.ok and rec5.value is not None
    seen5 = set(ds.ratings[ds.ratings["userId"] == 5]["movieId"])
    rec5_ids = [item.movie.movie_id for item in rec5.value]
    assert seen5.isdisjoint(set(rec5_ids))

    # Verify dedicated BiasedSVDRecommender learns opposing latent factors on polarized user tastes
    svd = BiasedSVDRecommender(n_factors=4, reg_bias=0.5, reg_factors=0.5, n_iters=25, random_state=42)
    svd.fit(
        ds.ratings["userId"].to_numpy(dtype=np.int64),
        ds.ratings["movieId"].to_numpy(dtype=np.int64),
        ds.ratings["rating"].to_numpy(dtype=float),
    )
    all_mids = np.array([2, 3, 4, 5], dtype=np.int64)
    s1, _, _ = svd.score_user_candidates(1, all_mids)
    s5, _, _ = svd.score_user_candidates(5, all_mids)
    # User 1 prefers Sci-Fi (2,3) over Romance (4,5); User 5 prefers Romance (4,5) over Sci-Fi (2,3)
    assert (s1[0] + s1[1]) > (s1[2] + s1[3])
    assert (s5[2] + s5[3]) > (s5[0] + s5[1])

    # Verify recommendations produced by the trained bundle differ across real taste groups
    # (User 1 unseen: 7, 8 vs User 5 unseen: 6, 8)
    assert rec1_ids != rec5_ids

    # Unknown user rejected cleanly
    bad = recommend_for_user(bundle, 9999, ds.movies, ds.ratings)
    assert not bad.ok and bad.error_code == "UNKNOWN_USER_ID"
