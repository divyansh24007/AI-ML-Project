# CineRate — Modeling & API Specification

> Authoritative blueprint of CineRate's data validation, leak-free ML pipeline, neutral audience inference, typed contracts, and FastAPI REST endpoints (`/api/v1`).

---

## 1. Core Architectural Invariants

1. **Zero Target Leakage:** `create_rating_split()`, `create_temporal_split()`, and `create_cold_user_split()` execute **before** fitting encoders, scalers, leave-one-out history statistics, or `BiasedSVDRecommender` latent factors.
2. **Realistic Neutral Audience Inference (No User Profile Bias):** Inference does not require or inject synthetic user profile biases (`userId=1`). Instead, each model predicts the expected general-audience score (`Ensemble Consensus`, **Biased SVD**, **Ridge Regression**, **Random Forest Regressor**, **Global Mean Baseline**), preventing extreme rating saturation (such as artificial `5.00` clamping).
3. **Latent Item Similarity:** `BiasedSVDRecommender.similar_items()` computes cosine similarity across learned `20`-dimensional ALS item vectors $\mathbf{q}_i$ to surface similar films.
4. **Typed Service Contracts (`src/schemas/domain.py`):** Domain errors return `ServiceResult` values (`MovieRecord`, `PredictionResult`, `DiscoveryItem`, `ModelMetricRow`, `TrainingBundle`) cleanly without raw stack traces.
5. **Bundle Compatibility Verification:** `load_validated_bundle()` enforces `SCHEMA_VERSION == 3`, required bundle keys, and exact SHA-256 dataset fingerprint matching.

---

## 2. Models Implemented (`src/services/`)

| Model | Features / Formulation | Audience Inference Role |
|---|---|---|
| **Global Mean Baseline** | Constant training-set rating mean $\mu$ (`3.51`) | Reference floor |
| **Ridge Regression** | `OneHotEncoder(userId, movieId)` + `StandardScaler(year, 19 genre flags)`, $\alpha=12.0$, `lsqr` | Best primary-split RMSE comparator evaluated at mean user bias offset |
| **Random Forest Regressor** | Leave-one-out `user_history_mean`, `user_history_count`, `movie_history_mean`, `movie_history_count`, `year`, `19` genre flags (`n_estimators=100`, `max_depth=18`) | Non-linear tree ensemble under neutral user history priors (`global_mean`, `median_user_history_count`) |
| **Matrix Factorization (SVD)** | Regularized Biased ALS: $\hat{r}_{ui} = \mu + b_u + b_i + \mathbf{p}_u \cdot \mathbf{q}_i$ ($K=20$, $\lambda_b=5.0$, $\lambda_f=8.0$, `16` iters) | Audience prediction via `mean_user_bias_ + mean_user_factor_ · q_i` + **cosine similarity neighbors** |
| **Ensemble Consensus** | Equal-weight average of **SVD**, **Ridge Regression**, and **Random Forest** predictions (`clamped to [0.5, 5.0]`) | Balanced headline estimate shown in Hover HUD, Predictor, and Discover |

---

## 3. REST API Contract (`/api/v1`)

| Method & Path | Purpose |
|---|---|
| `GET /healthz` | Lightweight server liveness check. |
| `GET /api/v1/health` | Returns dataset counts (including `bollywood_movies_count`, `bollywood_ratings_count`), SHA-256 fingerprint, `schema_version` (`3`), `run_id`, and `best_model_name`. |
| `GET /api/v1/posters` | Returns the 32 hero poster slots with sheet coordinates, spine colors, Global/Bollywood metadata, and live `Ensemble Consensus` estimates. |
| `GET /api/v1/movies/search?q=&industry=&limit=` | Searches local catalogue by title, MovieLens ID, industry (`bollywood`), tag, or normalized `tt...` IMDb ID. |
| `POST /api/v1/predict` | Accepts `{"movie_id": int, "model_name": str?}` and returns `estimate`, `consensus_rating`, `verdict_tier`, `confidence_label`, `predictions_by_model` (5 entries), `model_explanations`, cold-start `is_fallback`, and top-6 SVD `similar_movies`. |
| `GET /api/v1/discover` | Ranks Global/Bollywood films filtered by `industry`, `genre`, `era`, `min_ratings`, and `sort_by` (`consensus`, `svd`, `ridge`, `rf`, `community`). |
| `GET /api/v1/insights` | Returns dataset validation report, rating distribution, genre averages, most-rated films, `bollywood_highlights`, top `tags.csv` tags, and sample rows. |
| `GET /api/v1/evaluation` | Returns primary `80/20` metrics, secondary `temporal_80_20` / `cold_user_80_20` tables, reproducibility metadata, and chart URLs. |
