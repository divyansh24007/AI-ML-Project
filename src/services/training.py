from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.core.config import (
    BUNDLE_PATH,
    MODEL_DIR,
    OUTPUT_DIR,
    RANDOM_STATE,
    RATING_MAX,
    RATING_MIN,
    SCHEMA_VERSION,
    TEST_SIZE,
)
from src.core.errors import BundleIncompatibleError
from src.core.logging import get_logger
from src.db.dataset_loader import DatasetBundle, load_dataset
from src.services.featurization import (
    build_history_features_fit,
    build_history_features_infer,
    compute_history_stats,
    create_cold_user_split,
    create_rating_split,
    create_temporal_split,
)
from src.services.models.matrix_factorization import BiasedSVDRecommender

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

logger = get_logger(__name__)

MODEL_NAMES = (
    "Global Mean Baseline",
    "Ridge Regression",
    "Random Forest Regressor",
    "Matrix Factorization (SVD)",
)
REQUIRED_BUNDLE_KEYS = {
    "schema_version",
    "dataset_fingerprint",
    "ridge",
    "random_forest",
    "svd",
    "metrics",
    "best_model_name",
    "best_personalization_model",
    "genre_names",
    "genre_cols",
    "stats",
    "user_ids",
    "movie_ids",
}


def compute_metric_row(
    name: str,
    actual: np.ndarray,
    predicted: np.ndarray,
    *,
    split_kind: str,
    seed: int,
    run_id: str,
    supports_personalization: bool,
) -> dict:
    """Compute clipped rating evaluation metrics matching Phase 1 display bounds."""
    clipped = np.clip(np.asarray(predicted, dtype=float), RATING_MIN, RATING_MAX)
    y_true = np.asarray(actual, dtype=float)
    return {
        "Model": name,
        "MAE": float(mean_absolute_error(y_true, clipped)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, clipped))),
        "R2": float(r2_score(y_true, clipped)),
        "split_kind": split_kind,
        "seed": int(seed),
        "sample_count": int(len(y_true)),
        "run_id": run_id,
        "supports_personalization": bool(supports_personalization),
    }


def _evaluate_models_on_split(
    train: pd.DataFrame,
    test: pd.DataFrame,
    genre_cols: list[str],
    *,
    split_kind: str,
    seed: int,
    run_id: str,
    train_full_rf: bool = True,
) -> tuple[list[dict], dict[str, object], dict[str, np.ndarray]]:
    """Train all Phase 1 models on train partition only and evaluate on held-out test partition."""
    y_train = train["rating"].to_numpy(dtype=float)
    y_test = test["rating"].to_numpy(dtype=float)

    # 1) Global Mean Baseline
    global_mean = float(y_train.mean())
    baseline_pred = np.full(len(test), global_mean, dtype=float)
    metrics = [
        compute_metric_row(
            "Global Mean Baseline",
            y_test,
            baseline_pred,
            split_kind=split_kind,
            seed=seed,
            run_id=run_id,
            supports_personalization=False,
        )
    ]

    # 2) Ridge Regression (additive userId + movieId + year + genres)
    numeric_cols = ["year"] + genre_cols
    preprocessor = ColumnTransformer(
        transformers=[
            ("ids", OneHotEncoder(handle_unknown="ignore"), ["userId", "movieId"]),
            ("numeric", StandardScaler(), numeric_cols),
        ],
        remainder="drop",
    )
    ridge = Pipeline([
        ("preprocess", preprocessor),
        ("model", Ridge(alpha=12.0, solver="lsqr")),
    ])
    ridge_cols = ["userId", "movieId"] + numeric_cols
    ridge.fit(train[ridge_cols], y_train)
    ridge_pred = np.clip(ridge.predict(test[ridge_cols]), RATING_MIN, RATING_MAX)
    metrics.append(
        compute_metric_row(
            "Ridge Regression",
            y_test,
            ridge_pred,
            split_kind=split_kind,
            seed=seed,
            run_id=run_id,
            supports_personalization=False,
        )
    )

    # 3) Random Forest Regressor (leakage-safe leave-one-out history features)
    rf_train_x, train_stats = build_history_features_fit(train, genre_cols)
    rf_test_x = build_history_features_infer(test, train_stats, genre_cols)
    random_forest = RandomForestRegressor(
        n_estimators=100 if train_full_rf else 50,
        max_depth=18,
        min_samples_leaf=3,
        max_features=0.85,
        random_state=seed,
        n_jobs=-1,
    )
    random_forest.fit(rf_train_x, y_train)
    rf_pred = np.clip(random_forest.predict(rf_test_x), RATING_MIN, RATING_MAX)
    metrics.append(
        compute_metric_row(
            "Random Forest Regressor",
            y_test,
            rf_pred,
            split_kind=split_kind,
            seed=seed,
            run_id=run_id,
            supports_personalization=False,
        )
    )

    # 4) Matrix Factorization / Biased SVD (user x item latent interaction model)
    svd = BiasedSVDRecommender(
        n_factors=20,
        reg_bias=5.0,
        reg_factors=8.0,
        n_iters=16,
        random_state=seed,
    )
    svd.fit(
        train["userId"].to_numpy(dtype=np.int64),
        train["movieId"].to_numpy(dtype=np.int64),
        y_train,
    )
    svd_pred = np.clip(
        svd.predict(
            test["userId"].to_numpy(dtype=np.int64),
            test["movieId"].to_numpy(dtype=np.int64),
        ),
        RATING_MIN,
        RATING_MAX,
    )
    metrics.append(
        compute_metric_row(
            "Matrix Factorization (SVD)",
            y_test,
            svd_pred,
            split_kind=split_kind,
            seed=seed,
            run_id=run_id,
            supports_personalization=True,
        )
    )

    models = {
        "ridge": ridge,
        "random_forest": random_forest,
        "svd": svd,
        "rf_feature_names": list(rf_train_x.columns),
    }
    predictions = {
        "Global Mean Baseline": baseline_pred,
        "Ridge Regression": ridge_pred,
        "Random Forest Regressor": rf_pred,
        "Matrix Factorization (SVD)": svd_pred,
    }
    return metrics, models, predictions


def _plot_outputs(
    dataset: DatasetBundle,
    metrics: list[dict],
    secondary_metrics: list[dict],
    y_test: np.ndarray,
    best_prediction: np.ndarray,
    best_model_name: str,
    random_forest: RandomForestRegressor,
    rf_feature_names: list[str],
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    ratings = dataset.ratings
    movies = dataset.movies
    merged = dataset.merged

    # 1) Rating distribution
    plt.figure(figsize=(8.2, 4.8))
    counts = ratings["rating"].value_counts().sort_index()
    plt.bar([str(x) for x in counts.index], counts.values, color="#6C63FF")
    plt.title("Distribution of MovieLens User Ratings", fontsize=14, weight="bold")
    plt.xlabel("Rating (0.5 to 5.0 stars)")
    plt.ylabel("Number of ratings")
    plt.tight_layout()
    plt.savefig(output_dir / "rating_distribution.png", dpi=170)
    plt.close()

    # 2) Average rating by genre
    genre_rows = merged[["rating", "genres"]].copy()
    genre_rows["genre"] = genre_rows["genres"].str.split("|")
    genre_rows = genre_rows.explode("genre")
    genre_rows = genre_rows[(genre_rows["genre"] != "") & (genre_rows["genre"] != "(no genres listed)")]
    avg_genre = genre_rows.groupby("genre")["rating"].mean().sort_values()
    plt.figure(figsize=(8.2, 6.2))
    avg_genre.plot(kind="barh", color="#16A6A1")
    plt.title("Average MovieLens Rating by Genre", fontsize=14, weight="bold")
    plt.xlabel("Average rating (out of 5)")
    plt.ylabel("Genre")
    plt.tight_layout()
    plt.savefig(output_dir / "average_rating_by_genre.png", dpi=170)
    plt.close()

    # 3) Most-rated movies
    popular = movies.sort_values("movie_count", ascending=False).head(12).sort_values("movie_count")
    plt.figure(figsize=(9.2, 6.0))
    plt.barh(popular["title"].str.slice(0, 40), popular["movie_count"], color="#E3B341")
    plt.title("Most Rated Movies in MovieLens latest-small", fontsize=14, weight="bold")
    plt.xlabel("Number of ratings")
    plt.tight_layout()
    plt.savefig(output_dir / "most_rated_movies.png", dpi=170)
    plt.close()

    # 4) Model comparison (all 4 models)
    metrics_df = pd.DataFrame(metrics).sort_values("RMSE")
    x = np.arange(len(metrics_df))
    width = 0.35
    plt.figure(figsize=(9.2, 5.0))
    plt.bar(x - width / 2, metrics_df["MAE"], width, label="MAE", color="#6C63FF")
    plt.bar(x + width / 2, metrics_df["RMSE"], width, label="RMSE", color="#16A6A1")
    plt.xticks(x, metrics_df["Model"], rotation=12, ha="right")
    plt.ylabel("Error (lower is better)")
    plt.title("Model Error Comparison (80/20 Random Split, seed=42)", fontsize=14, weight="bold")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "model_comparison.png", dpi=170)
    plt.close()

    # 5) Actual vs Predicted with jitter + mean trend curve
    pred = np.clip(np.asarray(best_prediction, dtype=float), RATING_MIN, RATING_MAX)
    rng = np.random.default_rng(RANDOM_STATE)
    jitter = rng.uniform(-0.08, 0.08, size=len(y_test))
    plt.figure(figsize=(7.0, 5.6))
    plt.scatter(y_test + jitter, pred, alpha=0.18, s=12, color="#6C63FF", edgecolors="none", label="Held-out predictions")
    trend_df = pd.DataFrame({"actual": y_test, "pred": pred}).groupby("actual")["pred"].mean()
    plt.plot(trend_df.index, trend_df.values, "o-", color="#E3B341", linewidth=2.2, markersize=6, label="Mean predicted per star")
    plt.plot([0.5, 5.0], [0.5, 5.0], "--", color="#E45757", linewidth=1.8, label="Ideal y = x")
    plt.xlim(0.3, 5.2)
    plt.ylim(0.5, 5.1)
    plt.xlabel("Actual MovieLens rating (jittered)")
    plt.ylabel("Predicted rating")
    plt.title(f"Actual vs Predicted — {best_model_name}", fontsize=13, weight="bold")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "actual_vs_predicted.png", dpi=170)
    plt.close()

    # 6) Residual distribution
    residuals = pred - y_test
    plt.figure(figsize=(8.0, 4.6))
    plt.hist(residuals, bins=35, color="#16A6A1", edgecolor="white", alpha=0.9)
    plt.axvline(0.0, color="#E45757", linestyle="--", linewidth=1.8, label="Zero error")
    plt.axvline(float(residuals.mean()), color="#E3B341", linestyle="-", linewidth=1.8, label=f"Mean error ({residuals.mean():+.3f})")
    plt.title(f"Prediction Residual Distribution — {best_model_name}", fontsize=13, weight="bold")
    plt.xlabel("Residual (Predicted - Actual)")
    plt.ylabel("Held-out rating count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "residual_distribution.png", dpi=170)
    plt.close()

    # 7) Random Forest Feature Importance
    importances = pd.Series(random_forest.feature_importances_, index=rf_feature_names).sort_values().tail(12)
    plt.figure(figsize=(8.2, 5.2))
    importances.plot(kind="barh", color="#E3B341")
    plt.title("Top Random Forest Feature Importances", fontsize=13, weight="bold")
    plt.xlabel("Relative importance (Gini / variance reduction)")
    plt.tight_layout()
    plt.savefig(output_dir / "feature_importance.png", dpi=170)
    plt.close()

    pd.DataFrame(metrics).sort_values("RMSE").to_csv(output_dir / "model_metrics.csv", index=False)
    pd.DataFrame(secondary_metrics).to_csv(output_dir / "secondary_metrics.csv", index=False)
    genre_rows.groupby("genre")["rating"].agg(["mean", "count"]).sort_values("mean", ascending=False).to_csv(
        output_dir / "genre_analysis.csv"
    )


def train_and_save(
    force: bool = False,
    *,
    dataset: DatasetBundle | None = None,
    bundle_path: Path = BUNDLE_PATH,
    output_dir: Path = OUTPUT_DIR,
) -> dict:
    """Train all Phase 1 models on MovieLens ratings, evaluate splits, save bundle & charts."""
    ds = dataset if dataset is not None else load_dataset(download=True)
    if bundle_path.exists() and not force:
        bundle = load_validated_bundle(bundle_path=bundle_path, expected_fingerprint=ds.report.fingerprint)
        return bundle

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    train_df, test_df = create_rating_split(ds.merged, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    y_test = test_df["rating"].to_numpy(dtype=float)

    metrics, fitted_models, predictions_by_name = _evaluate_models_on_split(
        train_df,
        test_df,
        ds.genre_cols,
        split_kind="random_rating_80_20",
        seed=RANDOM_STATE,
        run_id=run_id,
        train_full_rf=True,
    )

    metrics_df = pd.DataFrame(metrics).sort_values("RMSE")
    best_model_name = str(metrics_df.iloc[0]["Model"])
    best_prediction = predictions_by_name[best_model_name]

    personal_rows = [row for row in metrics if row["supports_personalization"]]
    best_personalization_model = (
        min(personal_rows, key=lambda r: r["RMSE"])["Model"]
        if personal_rows
        else "Matrix Factorization (SVD)"
    )

    # Secondary honest splits (never mixed into primary comparison table)
    temp_train, temp_test = create_temporal_split(ds.merged, test_size=TEST_SIZE)
    temp_metrics, _, _ = _evaluate_models_on_split(
        temp_train,
        temp_test,
        ds.genre_cols,
        split_kind="temporal_80_20",
        seed=RANDOM_STATE,
        run_id=run_id,
        train_full_rf=False,
    )
    cold_train, cold_test = create_cold_user_split(ds.merged, test_user_frac=TEST_SIZE, random_state=RANDOM_STATE)
    cold_metrics, _, _ = _evaluate_models_on_split(
        cold_train,
        cold_test,
        ds.genre_cols,
        split_kind="cold_user_80_20",
        seed=RANDOM_STATE,
        run_id=run_id,
        train_full_rf=False,
    )
    secondary_metrics = temp_metrics + cold_metrics

    # Fit serving SVD on all available ratings? Wait: for honest UI ground-truth checks vs
    # serving predictions, keep serving stats from full ratings and also retain test_pairs index
    # or train serving SVD on full ratings while clearly storing primary metrics from 80/20 split!
    # Wait: PRD Section 6.2 & 7 says: "Do not imply the historical rating is an independent test
    # observation unless it is in the held-out partition for the relevant evaluation."
    # Keeping the split-trained models OR also recording held-out test pair keys lets us tell the user!
    # Even better: keep the 80/20 trained models in the bundle so predictions reflect the exact
    # evaluated models AND record test_pairs (set of (userId, movieId) in held-out 20% test split)!
    full_stats = compute_history_stats(ds.ratings)
    held_out_pairs = {(int(r.userId), int(r.movieId)) for r in test_df[["userId", "movieId"]].itertuples(index=False)}

    bundle = {
        "schema_version": SCHEMA_VERSION,
        "dataset_fingerprint": ds.report.fingerprint,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "split_kind": "random_rating_80_20",
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "ridge": fitted_models["ridge"],
        "random_forest": fitted_models["random_forest"],
        "svd": fitted_models["svd"],
        "rf_feature_names": fitted_models["rf_feature_names"],
        "metrics": metrics,
        "secondary_metrics": secondary_metrics,
        "best_model_name": best_model_name,
        "best_personalization_model": best_personalization_model,
        "genre_names": ds.genre_names,
        "genre_cols": ds.genre_cols,
        "stats": full_stats,
        "held_out_pairs": held_out_pairs,
        "user_ids": sorted(int(x) for x in ds.ratings["userId"].unique()),
        "movie_ids": sorted(int(x) for x in ds.movies["movieId"].unique()),
        "dataset_rows": int(len(ds.ratings)),
        "movie_count": int(ds.movies["movieId"].nunique()),
        "user_count": int(ds.ratings["userId"].nunique()),
        "tags_rows": int(ds.report.tags_rows),
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "library_versions": {
            "python": f"{np.__version__}",
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "config": {
            "ridge_alpha": 12.0,
            "rf_n_estimators": 100,
            "rf_max_depth": 18,
            "svd_n_factors": 20,
            "svd_reg_bias": 5.0,
            "svd_reg_factors": 8.0,
            "svd_n_iters": 16,
        },
    }

    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, bundle_path, compress=3)
    _plot_outputs(
        ds,
        metrics,
        secondary_metrics,
        y_test,
        best_prediction,
        best_model_name,
        fitted_models["random_forest"],
        fitted_models["rf_feature_names"],
        output_dir,
    )

    summary_payload = {
        k: v
        for k, v in bundle.items()
        if k not in {"ridge", "random_forest", "svd", "stats", "held_out_pairs"}
    }
    with (output_dir / "training_summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary_payload, fh, indent=2)

    logger.info("Saved compressed bundle to %s (best=%s)", bundle_path, best_model_name)
    load_validated_bundle.cache_clear()
    return bundle


@lru_cache(maxsize=2)
def load_validated_bundle(
    bundle_path: Path = BUNDLE_PATH,
    expected_fingerprint: str | None = None,
) -> dict:
    """Load a saved model bundle and validate schema version, keys, and dataset fingerprint."""
    if not bundle_path.exists():
        raise BundleIncompatibleError(
            f"Model bundle not found at '{bundle_path}'. Run `python main.py --train` first."
        )
    try:
        bundle = joblib.load(bundle_path)
    except Exception as exc:
        raise BundleIncompatibleError(
            f"Could not load model bundle '{bundle_path}'. Retrain with `python main.py --train`. ({exc})"
        ) from exc

    if not isinstance(bundle, dict) or not REQUIRED_BUNDLE_KEYS.issubset(bundle.keys()):
        raise BundleIncompatibleError(
            "Saved model bundle is missing required keys or uses an outdated format. "
            "Retrain with `python main.py --train`."
        )
    if int(bundle.get("schema_version", -1)) != SCHEMA_VERSION:
        raise BundleIncompatibleError(
            f"Bundle schema version {bundle.get('schema_version')} does not match expected v{SCHEMA_VERSION}. "
            "Retrain with `python main.py --train`."
        )
    if expected_fingerprint and bundle.get("dataset_fingerprint") != expected_fingerprint:
        raise BundleIncompatibleError(
            "Dataset fingerprint changed since the model bundle was trained. "
            "Retrain with `python main.py --train`."
        )
    return bundle
