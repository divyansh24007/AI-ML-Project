# CineRate — Expanded Product Requirements Document

## Metadata Summary

| Field | Definition |
|---|---|
| **Product** | CineRate — Movie Rating Prediction & 3D Poster Showcase Platform |
| **Tagline** | Explore movie ratings and personalised recommendations with transparent, reproducible ML. |
| **Document Status** | Phase 1 completed implementation and submission specification grounded in verified local runs. |
| **Release** | **Phase 1: Complete Academic ML Prototype, 3D Web Showcase & Interactive Studio** |
| **Core MVP** | Validated MovieLens `latest-small` data; reproducible, leakage-controlled evaluation; Baseline, Ridge, Random Forest, and user-specific Matrix Factorization (SVD); Folio-inspired Three.js r160 3D movie-poster hero; FastAPI REST API + CineRate Studio workspace; pytest suite; and reconciled academic documentation. |
| **Later Release** | **Phase 2:** optional live TMDb/OMDb metadata/poster integration, full MovieLens 25M/32M scaling, and authenticated persistent accounts. |
| **Primary Platform** | Local Python 3.13 + FastAPI web application (`http://127.0.0.1:8000/`) with an optional Streamlit compatibility entrypoint (`app.py`). |
| **Product Owner Decisions** | Adopt MovieLens `latest-small` as sole rating source; preserve `80/20` random rating-level split (`seed=42`) as primary comparable benchmark; report `temporal_80_20` and `cold_user_80_20` separately; use `BiasedSVDRecommender` for personalized `For You` ranking; keep 32 poster assets offline via local sprite sheets; prohibit IMDb scraping or fabricated metrics. |

> **MVP truth statement.** CineRate Phase 1 trains and evaluates models strictly on historical ratings in GroupLens MovieLens `latest-small`. It does **not** scrape IMDb, retrieve live IMDb scores, authenticate real user accounts, or claim commercial recommendation scale. Community averages, historical user ratings, and ML estimates are distinct quantities and are labeled separately wherever displayed.

---

## 1. Executive Summary

CineRate transforms an academic movie-rating regression prototype into a clean, reproducible, end-to-end ML web product. It addresses three core gaps in typical student MovieLens demos: (1) additive linear models (`Ridge`) cannot personalize item rankings per user, (2) random rating-level splits conceal temporal drift and cold-start degradation, and (3) academic prototypes often lack clean service boundaries, automated tests, and honest provenance labeling.

> **Phase 1 user promise:** “I can explore an interactive 3D showcase of iconic MovieLens films, search any title or IMDb ID, compare transparent model estimates against historical community averages and past user ratings, and inspect personalized SVD recommendations—with every split caveat and limitation stated plainly.”

---

## 2. Product Context and Rationale

### Problem statement
Prior to Phase 1 hardening, the repository contained a broken `.venv` pointing to Python 3.14 on another machine, used `Ridge Regression` (additive user + movie weights) for `For You` recommendations—resulting in identical relative rankings across users—ignored `tags.csv`, lacked automated tests, and left metrics placeholders unfilled in documentation.

### Product principles
1. **Honest provenance over inflated accuracy.** Every metric and score identifies its model, split, seed, and dataset source.
2. **Zero target leakage.** All encoders, scalers, leave-one-out history statistics, and latent factors are fitted strictly on training partitions.
3. **Personalization must be real.** Recommendations require user×item preference interactions (`Matrix Factorization (SVD)`), never purely additive ID biases.
4. **Reproducibility by default.** SHA-256 dataset fingerprinting, schema-versioned bundles, fixed seeds (`42`), and CLI automation guarantee repeatable outputs.
5. **Graceful, explicit failure.** Missing datasets, unseen cold-start IDs, and WebGL-disabled browsers degrade cleanly with clear messages.
6. **Offline-ready academic scope.** All 32 3D movie poster textures reside locally on two `2336 × 1744` `.webp` sheets so demos run reliably without external API keys.

### Target users and needs

| User | Primary Job & Needs |
|---|---|
| **Student / Developer** | Reproducible Python 3.13 setup, modular code layout, clear ML pipeline, passing `pytest` suite, and viva-ready evidence. |
| **Faculty / Evaluator** | Verify zero-leakage splits, real metrics reconciled across code/outputs/reports, cold-start honesty, and working browser demo. |
| **Explorer / Reviewer** | Intuitive 3D movie poster hero, instant search by title/ID/IMDb ID, transparent prediction comparison, and genre-filtered recommendations. |

---

## 3. Goals, Non-Goals, and Success Measures

### Phase 1 goals
- Rebuild a clean Python 3.13 environment and DevSim-aligned repository structure (`src/core`, `src/db`, `src/schemas`, `src/services`, `src/api`, `src/frontend`, `config`, `scripts`, `tests`, `docs`).
- Evaluate Baseline, Ridge, Random Forest, and Biased Matrix Factorization (SVD) on the primary `80/20` random split (`seed=42`) plus secondary `temporal_80_20` and `cold_user_80_20` splits.
- Deliver the Folio-inspired Three.js r160 3D movie poster hero and complete CineRate Studio workspace over FastAPI.
- Verify all behaviors via `pytest` and live browser checks; reconcile every number in `docs/`.

### Explicit non-goals
- No IMDb scraping, live IMDb score claims, or live TMDb/OMDb API dependencies.
- No real authentication, PII collection, or server-side persistent user accounts.
- No fabricated or cherry-picked metrics.

### Release success criteria

| Measure | Target | Verification |
|---|---|---|
| Fresh setup | Python 3.13 `.venv` builds cleanly via documented commands | `scripts/setup_windows.bat` & `main.py --check-data` |
| Reproducibility | Fixed seed `42` and SHA-256 dataset fingerprint stored in bundle | `outputs/training_summary.json` |
| Leakage control | Held-out test targets never influence training features or SVD factors | `tests/test_leakage_and_models.py` |
| Personalization | SVD learns user×item interactions yielding distinct preference rankings | `test_recommendations_exclude_seen_and_personalize_by_user` |
| Web UI & 3D Hero | 32 3D movie posters render with spring wave + click-to-predict | Live browser verification & screenshots in `docs/screenshots/` |
| Automated tests | All unit and FastAPI integration tests pass | `pytest -q` |

---

## 4. Release Scope and Priority (`P0 / P1 / P2`)

- **P0 (Core MVP — Implemented):** Clean Python 3.13 setup, MovieLens validation (`ratings.csv`, `movies.csv`, `links.csv`, `tags.csv`), leak-free 4-model ML pipeline with ALS Biased SVD, FastAPI `/api/v1/*`, Folio-style 3D Movie Poster WebGL Hero + CineRate Studio (`Movie Predictor`, `For You`, `Data & Insights`, `Model Evaluation`, `About & Scope`), Streamlit compatibility app, `pytest` suite, and reconciled docs.
- **P1 (Enhancements — Implemented):** `tags.csv` surfacing & top-tags insights, user profile summary strip with top genre affinities, actual historical rating comparison, genre/min-rating filters in `For You`, 7 high-DPI diagnostic charts (including jittered actual-vs-predicted, residual distribution, and feature importances), and secondary `temporal_80_20` / `cold_user_80_20` evaluation tables.
- **P2 (Later Release — Out of Scope):** Live TMDb/OMDb poster APIs, MovieLens 25M/32M distributed training, user login & persistent PostgreSQL profiles.

---

## 5. Core User Flow and Experience Contract

1. **Launch:** Run `run_app.bat` or `python main.py --serve` and open `http://127.0.0.1:8000/`.
2. **3D Showcase Hero:** View the pure-black editorial `"CineRate"` wordmark and 32 3D movie poster cases rising back-to-front in a spring wave. Move pointer (or watch idle/touch sweep) to lift posters and preview SVD + Community ratings in the hover HUD.
3. **Click Poster / Navigate:** Click any 3D poster to jump straight to **Movie Predictor** for that film, click a genre link (`Sci-Fi`, `Drama`, etc.) to open **For You** filtered by that genre, or switch profiles (`1–610`) from the top nav modal.
4. **Inspect Predictions:** Search by title, MovieLens ID, or `tt...` IMDb ID; compare all 4 model estimates alongside actual historical user rating (if rated) and MovieLens community average.
5. **Review Data & Evaluation:** Inspect validated EDA charts with accessible table toggles, primary vs secondary split tables, diagnostic plots, and truth/scope caveats.

---

## 6. Functional Requirements & Typed Contracts

Implemented across `src/schemas/domain.py` (`MovieRecord`, `UserProfileSummary`, `PredictionResult`, `RecommendationItem`, `ModelMetricRow`, `TrainingBundle`, `ServiceResult`), `src/schemas/api.py`, and `src/api/v1/routes.py`:
- **Title / ID / IMDb Search:** Case-insensitive substring + tokenized matching, numeric `movieId`, and normalized `tt0000000` lookup.
- **Cold-Start Fallbacks:** `BiasedSVDRecommender.predict_with_fallback()` flags unseen users/movies explicitly (`is_fallback=True`, `fallback_reason=...`) instead of failing silently.
- **Seen-Item Exclusion:** `recommend_for_user()` removes movies already rated by `user_id` by default and breaks ties deterministically via `(-score, -movie_count, movieId)`.
- **Schema-Versioned Persistence:** `load_validated_bundle()` verifies `SCHEMA_VERSION == 2`, required keys, and matching SHA-256 dataset fingerprint before serving.

---

## 7. Measured Evaluation Summary (Verified Local Run `20261130T171944Z`)

Dataset fingerprint: `b98c08a7381fa8ed0f27cb5edbdeeafb74f9ea6e53efa6461af5b3f8ba528c16` (`100,836` valid ratings, `0` excluded, `9,742` movies, `610` users, `3,683` tags).

### Primary Split (`random_rating_80_20`, `seed=42`, `20,168` test rows)

| Model | MAE | RMSE | R² | Personalizes Ranking? |
|---|---:|---:|---:|---|
| Ridge Regression | 0.6667 | 0.8671 | 0.3092 | No |
| Matrix Factorization (SVD) | 0.6687 | 0.8729 | 0.2998 | **Yes** |
| Random Forest Regressor | 0.6858 | 0.8954 | 0.2633 | No |
| Global Mean Baseline | 0.8253 | 1.0432 | -0.0000 | No |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE | RMSE | R² | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | Ridge Regression | 0.7937 | 1.0157 | 0.1125 | 20,167 |
| `temporal_80_20` | Matrix Factorization (SVD) | 0.7909 | 1.0183 | 0.1079 | 20,167 |
| `temporal_80_20` | Random Forest Regressor | 0.8142 | 1.0211 | 0.1030 | 20,167 |
| `temporal_80_20` | Global Mean Baseline | 0.8540 | 1.0787 | -0.0010 | 20,167 |
| `cold_user_80_20` | Ridge Regression | 0.7087 | 0.9179 | 0.1595 | 18,572 |
| `cold_user_80_20` | Matrix Factorization (SVD) | 0.7305 | 0.9368 | 0.1246 | 18,572 |
| `cold_user_80_20` | Global Mean Baseline | 0.8062 | 1.0089 | -0.0153 | 18,572 |
| `cold_user_80_20` | Random Forest Regressor | 0.8982 | 1.0991 | -0.2050 | 18,572 |

---

## 8. Product Decisions Locked in Phase 1

1. MovieLens `latest-small` is the sole rating source; IMDb IDs are lookup links only.
2. Primary web delivery uses FastAPI + Folio-inspired Three.js r160 3D Movie Poster Showcase + CineRate Studio, while preserving a working `app.py` Streamlit compatibility interface.
3. All 32 3D movie poster textures are stored locally on `posters_sheet_a.webp` & `posters_sheet_b.webp` for zero-CORS, offline reliability.
4. `Matrix Factorization (SVD)` drives `For You` personalization; additive `Ridge` is retained as a rating-prediction comparator only.
5. `temporal_80_20` and `cold_user_80_20` benchmarks remain separated from primary random-split metrics.
6. Every displayed metric and chart reconciles directly with `outputs/model_metrics.csv`, `outputs/secondary_metrics.csv`, and `outputs/training_summary.json`.
