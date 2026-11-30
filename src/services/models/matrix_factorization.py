from __future__ import annotations

import numpy as np


class BiasedSVDRecommender:
    """Regularized biased matrix factorization fitted via Alternating Least Squares.

    Predicts r_hat(u, i) = mu + b_u + b_i + p_u . q_i strictly from training
    interactions, and supports audience-expected movie scoring and cosine
    item-similarity lookup in the learned latent factor space.
    """

    def __init__(
        self,
        n_factors: int = 20,
        reg_bias: float = 5.0,
        reg_factors: float = 8.0,
        n_iters: int = 16,
        random_state: int = 42,
    ) -> None:
        self.n_factors = n_factors
        self.reg_bias = reg_bias
        self.reg_factors = reg_factors
        self.n_iters = n_iters
        self.random_state = random_state

        self.global_mean_: float = 3.5
        self.user_to_idx_: dict[int, int] = {}
        self.item_to_idx_: dict[int, int] = {}
        self.idx_to_item_: list[int] = []
        self.user_bias_: np.ndarray = np.empty(0, dtype=np.float64)
        self.item_bias_: np.ndarray = np.empty(0, dtype=np.float64)
        self.user_factors_: np.ndarray = np.empty((0, 0), dtype=np.float64)
        self.item_factors_: np.ndarray = np.empty((0, 0), dtype=np.float64)
        self.mean_user_bias_: float = 0.0
        self.mean_user_factor_: np.ndarray = np.empty(0, dtype=np.float64)

    def fit(self, user_ids: np.ndarray, item_ids: np.ndarray, ratings: np.ndarray) -> "BiasedSVDRecommender":
        user_arr = np.asarray(user_ids, dtype=np.int64)
        item_arr = np.asarray(item_ids, dtype=np.int64)
        rating_arr = np.asarray(ratings, dtype=np.float64)
        if len(rating_arr) == 0:
            raise ValueError("Cannot fit BiasedSVDRecommender on an empty training set.")

        unique_users = np.unique(user_arr)
        unique_items = np.unique(item_arr)
        self.user_to_idx_ = {int(uid): idx for idx, uid in enumerate(unique_users)}
        self.item_to_idx_ = {int(mid): idx for idx, mid in enumerate(unique_items)}
        self.idx_to_item_ = [int(mid) for mid in unique_items]

        u_idx = np.fromiter((self.user_to_idx_[int(u)] for u in user_arr), dtype=np.int64, count=len(user_arr))
        i_idx = np.fromiter((self.item_to_idx_[int(m)] for m in item_arr), dtype=np.int64, count=len(item_arr))

        n_users = len(unique_users)
        n_items = len(unique_items)
        k = self.n_factors

        self.global_mean_ = float(rating_arr.mean())
        self.user_bias_ = np.zeros(n_users, dtype=np.float64)
        self.item_bias_ = np.zeros(n_items, dtype=np.float64)

        rng = np.random.default_rng(self.random_state)
        self.user_factors_ = rng.normal(0.0, 0.05, size=(n_users, k))
        self.item_factors_ = rng.normal(0.0, 0.05, size=(n_items, k))

        u_order = np.argsort(u_idx, kind="mergesort")
        u_sorted = u_idx[u_order]
        u_splits = np.flatnonzero(np.diff(u_sorted)) + 1
        u_groups_obs = np.split(u_order, u_splits)
        u_counts = np.bincount(u_idx, minlength=n_users).astype(np.float64)

        i_order = np.argsort(i_idx, kind="mergesort")
        i_sorted = i_idx[i_order]
        i_splits = np.flatnonzero(np.diff(i_sorted)) + 1
        i_groups_obs = np.split(i_order, i_splits)
        i_counts = np.bincount(i_idx, minlength=n_items).astype(np.float64)

        eye_k = np.eye(k, dtype=np.float64)
        residuals_base = rating_arr - self.global_mean_

        for _ in range(self.n_iters):
            dots = np.sum(self.user_factors_[u_idx] * self.item_factors_[i_idx], axis=1)

            u_res = residuals_base - self.item_bias_[i_idx] - dots
            self.user_bias_ = np.bincount(u_idx, weights=u_res, minlength=n_users) / (u_counts + self.reg_bias)

            i_res = residuals_base - self.user_bias_[u_idx] - dots
            self.item_bias_ = np.bincount(i_idx, weights=i_res, minlength=n_items) / (i_counts + self.reg_bias)

            target_no_dot = residuals_base - self.user_bias_[u_idx] - self.item_bias_[i_idx]
            for obs_idx in u_groups_obs:
                u = int(u_idx[obs_idx[0]])
                items = i_idx[obs_idx]
                q_sub = self.item_factors_[items]
                y_sub = target_no_dot[obs_idx]
                a = q_sub.T @ q_sub + self.reg_factors * eye_k
                b = q_sub.T @ y_sub
                self.user_factors_[u] = np.linalg.solve(a, b)

            for obs_idx in i_groups_obs:
                m = int(i_idx[obs_idx[0]])
                users = u_idx[obs_idx]
                p_sub = self.user_factors_[users]
                y_sub = target_no_dot[obs_idx]
                a = p_sub.T @ p_sub + self.reg_factors * eye_k
                b = p_sub.T @ y_sub
                self.item_factors_[m] = np.linalg.solve(a, b)

        self.mean_user_bias_ = float(self.user_bias_.mean()) if n_users else 0.0
        self.mean_user_factor_ = self.user_factors_.mean(axis=0) if n_users else np.zeros(k, dtype=np.float64)
        return self

    def predict_with_fallback(
        self,
        user_ids: np.ndarray,
        item_ids: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray, list[str | None]]:
        """Predict ratings for (user, item) pairs and report cold-start fallback metadata."""
        user_arr = np.asarray(user_ids, dtype=np.int64)
        item_arr = np.asarray(item_ids, dtype=np.int64)
        n = len(user_arr)
        preds = np.full(n, self.global_mean_, dtype=np.float64)
        is_fallback = np.zeros(n, dtype=bool)
        reasons: list[str | None] = [None] * n

        u_map = self.user_to_idx_
        i_map = self.item_to_idx_
        for idx in range(n):
            ui = u_map.get(int(user_arr[idx]))
            ii = i_map.get(int(item_arr[idx]))
            if ui is not None and ii is not None:
                preds[idx] = (
                    self.global_mean_
                    + self.user_bias_[ui]
                    + self.item_bias_[ii]
                    + float(np.dot(self.user_factors_[ui], self.item_factors_[ii]))
                )
            elif ui is None and ii is not None:
                preds[idx] = self.global_mean_ + self.item_bias_[ii]
                is_fallback[idx] = True
                reasons[idx] = "User ID unseen in training partition; using movie bias + global mean."
            elif ui is not None and ii is None:
                preds[idx] = self.global_mean_ + self.user_bias_[ui]
                is_fallback[idx] = True
                reasons[idx] = "Movie ID unseen in training partition; using user bias + global mean."
            else:
                is_fallback[idx] = True
                reasons[idx] = "Both user and movie unseen in training partition; using global mean."

        return preds, is_fallback, reasons

    def predict(self, user_ids: np.ndarray, item_ids: np.ndarray) -> np.ndarray:
        preds, _, _ = self.predict_with_fallback(user_ids, item_ids)
        return preds

    def predict_movie_audience(
        self,
        item_ids: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray, list[str | None]]:
        """Predict expected general-audience rating for movies without assuming a specific user ID."""
        item_arr = np.asarray(item_ids, dtype=np.int64)
        n = len(item_arr)
        base = self.global_mean_ + self.mean_user_bias_
        preds = np.full(n, self.global_mean_, dtype=np.float64)
        is_fallback = np.ones(n, dtype=bool)
        reasons: list[str | None] = [
            "Title had no ratings in the training partition; falling back to global mean."
        ] * n

        i_map = self.item_to_idx_
        mean_vec = self.mean_user_factor_
        for idx in range(n):
            ii = i_map.get(int(item_arr[idx]))
            if ii is not None:
                preds[idx] = base + self.item_bias_[ii] + float(np.dot(mean_vec, self.item_factors_[ii]))
                is_fallback[idx] = False
                reasons[idx] = None

        return preds, is_fallback, reasons

    def similar_items(self, movie_id: int, limit: int = 8) -> list[tuple[int, float]]:
        """Find nearest neighbor movies by cosine similarity in learned SVD item factor space."""
        ii = self.item_to_idx_.get(int(movie_id))
        if ii is None or len(self.item_factors_) <= 1:
            return []

        target = self.item_factors_[ii]
        t_norm = float(np.linalg.norm(target))
        if t_norm < 1e-8:
            return []

        norms = np.linalg.norm(self.item_factors_, axis=1)
        denom = np.maximum(norms * t_norm, 1e-8)
        sims = (self.item_factors_ @ target) / denom
        sims[ii] = -2.0  # exclude self

        top_indices = np.argsort(sims)[::-1][: max(1, limit)]
        results = []
        for idx in top_indices:
            sim_val = float(sims[idx])
            if sim_val > -1.0:
                results.append((int(self.idx_to_item_[int(idx)]), sim_val))
        return results
