# CineRate — Modeling & API Specification

> Authoritative blueprint of CineRate's data validation, leak-free ML pipeline, typed contracts, and FastAPI REST endpoints (`/api/v1`).

---

## 1. Core Architectural Invariants

1. **Zero Target Leakage:** `create_rating_split()`, `create_temporal_split()`, and `create_cold_user_split()` execute **before** fitting encoders, scalers, leave-one-out history statistics, or `BiasedSVDRecommender` latent factors.
2. **Personalization Separation:** `Ridge Regression` is strictly additive in user and movie bias (`user_id` + `movie_id` + `year` + `genres`). Consequently, **Matrix Factorization (SVD)** serves as the authoritative `For You` personalized ranker (`supports_personalization = True`).
3. **Typed Service Contracts (`src/schemas/domain.py`):** Domain errors return `ServiceResult` values (`MovieRecord`, `UserProfileSummary`, `PredictionResult`, `RecommendationItem`, `ModelMetricRow`, `TrainingBundle`) without exposing raw stack traces to the UI.
4. **Bundle Compatibility Verification:** `load_validated_bundle()` enforces `SCHEMA_VERSION == 2`, required model keys, and exact SHA-256 dataset fingerprint matching.

---

## 2. Models Implemented (`src/services/`)

| Model | Features / Formulation | Role |
|---|---|---|
| **Global Mean Baseline** | Constant training-set rating mean $\mu$ | Reference floor |
| **Ridge Regression** | `OneHotEncoder(userId, movieId)` + `StandardScaler(year, 19 genre flags)`, $\alpha=12.0$, `lsqr` | Best primary-split RMSE comparator |
| **Random Forest Regressor** | Leave-one-out `user_history_mean`, `user_history_count`, `movie_history_mean`, `movie_history_count`, `year`, `19` genre flags (`n_estimators=100`, `max_depth=18`) | Non-linear tree ensemble |
| **Matrix Factorization (SVD)** | Regularized Biased ALS: $\hat{r}_{ui} = \mu + b_u + b_i + \mathbf{p}_u \cdot \mathbf{q}_i$ ($K=20$, $\lambda_b=5.0$, $\lambda_f=8.0$, `16` iters) | **Personalized `For You` ranker** + explicit cold-start fallback |

---

## 3. REST API Contract (`/api/v1`)

| Method & Path | Purpose |
|---|---|
| `GET /healthz` | Lightweight server liveness check. |
| `GET /api/v1/health` | Returns dataset counts, SHA-256 fingerprint, bundle schema version, `run_id`, and active best models. |
| `GET /api/v1/posters?user_id=` | Returns the 32 hero poster slots with sheet coordinates, spine colors, MovieLens stats, and live SVD estimates. |
| `GET /api/v1/users` | Lists valid MovieLens user IDs (`1..610`) and high-activity featured profile IDs. |
| `GET /api/v1/users/{user_id}` | Returns `UserProfileSummary` (rating count, mean rating, top genres, affinities, recent high-rated films). |
| `GET /api/v1/movies/search?q=&limit=` | Searches local catalogue by title, MovieLens ID, or normalized `tt...` IMDb ID. |
| `POST /api/v1/predict` | Returns selected model estimate, cold-start fallback status, actual historical rating (if present), and all 4 model comparisons. |
| `GET /api/v1/recommend/{user_id}` | Returns SVD-ranked unseen recommendations with `genre`, `min_ratings`, and `limit` filters. |
| `GET /api/v1/insights` | Returns dataset validation report, rating distribution, genre averages, decade counts, top `tags.csv` tags, and sample rows. |
| `GET /api/v1/evaluation` | Returns primary `80/20` metrics, secondary `temporal_80_20` / `cold_user_80_20` tables, reproducibility metadata, and chart URLs. |
