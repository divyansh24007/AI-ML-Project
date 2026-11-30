from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.core.config import RANDOM_STATE, TEST_SIZE


def create_rating_split(
    merged: pd.DataFrame,
    test_size: float = TEST_SIZE,
    random_state: int = RANDOM_STATE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create a deterministic rating-level train/test split before fitting transforms."""
    train_idx, test_idx = train_test_split(
        merged.index,
        test_size=test_size,
        random_state=random_state,
    )
    return merged.loc[train_idx].copy(), merged.loc[test_idx].copy()


def create_temporal_split(
    merged: pd.DataFrame,
    test_size: float = TEST_SIZE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split chronologically by timestamp (earliest 80% train, latest 20% test)."""
    ordered = merged.sort_values(["timestamp", "userId", "movieId"], kind="mergesort")
    split_pos = int(round(len(ordered) * (1.0 - test_size)))
    split_pos = max(1, min(len(ordered) - 1, split_pos))
    return ordered.iloc[:split_pos].copy(), ordered.iloc[split_pos:].copy()


def create_cold_user_split(
    merged: pd.DataFrame,
    test_user_frac: float = TEST_SIZE,
    random_state: int = RANDOM_STATE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hold out an entire subset of users to evaluate cold-user fallback behavior."""
    users = np.sort(merged["userId"].unique())
    rng = np.random.default_rng(random_state)
    n_test_users = max(1, int(round(len(users) * test_user_frac)))
    test_users = set(int(u) for u in rng.choice(users, size=n_test_users, replace=False))
    is_test = merged["userId"].isin(test_users)
    return merged[~is_test].copy(), merged[is_test].copy()


def build_history_features_fit(
    train: pd.DataFrame,
    genre_cols: list[str],
) -> tuple[pd.DataFrame, dict]:
    """Compute leakage-safe leave-one-out user/movie history features on training rows only."""
    global_mean = float(train["rating"].mean())
    user_stats = train.groupby("userId")["rating"].agg(["sum", "count"])
    movie_stats = train.groupby("movieId")["rating"].agg(["sum", "count"])

    u_sum = train["userId"].map(user_stats["sum"])
    u_count = train["userId"].map(user_stats["count"])
    m_sum = train["movieId"].map(movie_stats["sum"])
    m_count = train["movieId"].map(movie_stats["count"])

    features = pd.DataFrame(index=train.index)
    features["user_history_mean"] = ((u_sum - train["rating"]) / (u_count - 1)).where(u_count > 1, global_mean)
    features["user_history_count"] = (u_count - 1).clip(lower=0).astype(float)
    features["movie_history_mean"] = ((m_sum - train["rating"]) / (m_count - 1)).where(m_count > 1, global_mean)
    features["movie_history_count"] = (m_count - 1).clip(lower=0).astype(float)
    features["year"] = train["year"].astype(float)
    for col in genre_cols:
        features[col] = train[col].astype(float)

    stats = {
        "global_mean": global_mean,
        "user_mean": (user_stats["sum"] / user_stats["count"]).to_dict(),
        "user_count": user_stats["count"].to_dict(),
        "movie_mean": (movie_stats["sum"] / movie_stats["count"]).to_dict(),
        "movie_count": movie_stats["count"].to_dict(),
    }
    return features.fillna(global_mean), stats


def build_history_features_infer(
    rows: pd.DataFrame,
    stats: dict,
    genre_cols: list[str],
) -> pd.DataFrame:
    """Apply frozen training-partition history statistics to held-out or serving rows."""
    global_mean = float(stats["global_mean"])
    features = pd.DataFrame(index=rows.index)
    features["user_history_mean"] = rows["userId"].map(stats["user_mean"]).fillna(global_mean).astype(float)
    features["user_history_count"] = rows["userId"].map(stats["user_count"]).fillna(0).astype(float)
    features["movie_history_mean"] = rows["movieId"].map(stats["movie_mean"]).fillna(global_mean).astype(float)
    features["movie_history_count"] = rows["movieId"].map(stats["movie_count"]).fillna(0).astype(float)
    features["year"] = rows["year"].astype(float)
    for col in genre_cols:
        features[col] = rows[col].astype(float) if col in rows else 0.0
    return features.fillna(global_mean)


def compute_history_stats(ratings_df: pd.DataFrame) -> dict:
    """Summarize observed rating statistics for serving predictions."""
    user_stats = ratings_df.groupby("userId")["rating"].agg(["sum", "count"])
    movie_stats = ratings_df.groupby("movieId")["rating"].agg(["sum", "count"])
    return {
        "global_mean": float(ratings_df["rating"].mean()),
        "user_mean": (user_stats["sum"] / user_stats["count"]).to_dict(),
        "user_count": user_stats["count"].to_dict(),
        "movie_mean": (movie_stats["sum"] / movie_stats["count"]).to_dict(),
        "movie_count": movie_stats["count"].to_dict(),
    }
