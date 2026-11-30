# CineRate — Expanded Product Requirements Document

## Metadata Summary

| Field | Definition |
|---|---|
| **Product** | CineRate — Movie Rating Prediction & 3D Poster Showcase Platform |
| **Tagline** | Explore Global Cinema & Bollywood ratings and 3D recommendations with transparent, reproducible ML. |
| **Document Status** | Phase 1 completed implementation grounded in verified local runs (`run_id: 20261130T181632Z`). |
| **Release** | **Phase 1: Complete Academic ML Prototype, 3D Web Showcase & Interactive Studio** |
| **Core MVP** | Validated MovieLens `latest-small` + curated Bollywood extension (`102,259` ratings, `9,762` movies including `28` Bollywood titles, `3,795` tags); reproducible, leakage-controlled evaluation; Baseline, Ridge, Random Forest, Biased Matrix Factorization (SVD), and Ensemble Consensus audience scoring; Folio-inspired vendored Three.js r160 3D movie-poster hero; FastAPI REST API + CineRate Studio workspace; `pytest` suite (`13` tests); and reconciled documentation. |
| **Later Release** | **Phase 2:** optional live TMDb/OMDb metadata/poster integration and large-scale MovieLens 25M/32M benchmarks. |
| **Primary Platform** | Local Python 3.13 + FastAPI web application (with an optional Streamlit compatibility entrypoint `app.py`). |
| **Product Owner Decisions** | Pair MovieLens `latest-small` with curated `data/bollywood/` extension (`1,424` ratings); remove synthetic user-profile selectors so predictions reflect realistic neutral audience-level scores instead of user-biased `5.00` saturation; report `random_rating_80_20` (`seed=42`) alongside separate `temporal_80_20` and `cold_user_80_20` benchmarks; surface SVD cosine-similar movies; keep 36 poster assets offline via local sprite sheets; prohibit IMDb scraping or fabricated metrics. |

> **MVP truth statement.** CineRate Phase 1 trains and evaluates models strictly on historical ratings in GroupLens MovieLens `latest-small` plus the curated local Bollywood CSV supplement (`data/bollywood/`). It does **not** scrape IMDb, retrieve live IMDb scores, require user profile logins, or claim commercial recommendation scale. Community averages and ML estimates are distinct quantities and are labeled separately wherever displayed.

---

## 1. Executive Summary

CineRate transforms an academic movie-rating regression prototype into a clean, reproducible, end-to-end ML web product. Rather than injecting single-user biases that artificially inflate popular titles to `5.00 / 5.0`, CineRate evaluates realistic general-audience predictions across **Ensemble Consensus**, **Biased Matrix Factorization (SVD)**, **Ridge Regression**, **Random Forest Regressor**, and **Global Mean Baseline**, across both **Global Cinema** and **Bollywood Cinema**.

> **Phase 1 user promise:** “I can explore an interactive 3D showcase of 32 Global & Bollywood films, launch Spotlight `/` search, compare realistic multi-model predictions with clear explanations and SVD similar-movie discovery, filter top-ranked films by industry/genre/era, and inspect every split caveat honestly.”

---

## 2. Product Context and Rationale

### Product principles
1. **Honest provenance over inflated accuracy.** Every metric and score identifies its model, split, seed, and dataset source, noting clearly that `data/bollywood/` is a curated synthetic-supplement extension.
2. **Realistic audience-level inference.** Predictions never inflate estimates using skewed individual user biases; verified predictions fall realistically (`4.20 / 5.0` for *The Shawshank Redemption*, `4.02 / 5.0` for *Dangal*, `3.88 / 5.0` for *3 Idiots*).
3. **Zero target leakage.** All encoders, scalers, leave-one-out history statistics, and latent factors are fitted strictly on training partitions.
4. **Latent item structure.** `BiasedSVDRecommender` learns 20D item vectors used both for collaborative rating estimation and cosine similar-movie discovery.
5. **Reproducibility & offline reliability.** SHA-256 dataset fingerprinting (`01cecee786a1a32b...`), `SCHEMA_VERSION == 3`, vendored Three.js r160, and local `2336 × 1744` `.webp` poster sprite sheets ensure dependable localhost demos.

---

## 3. Core Architecture & End-to-End Flow (`P0 / P1`)

- **P0 (Implemented):**
  - Python 3.13 + DevSim-aligned modular layout (`src/core`, `src/db`, `src/schemas`, `src/services`, `src/api`, `src/frontend`, `config`, `scripts`, `tests`, `docs`).
  - Merged validation (`main.py --check-data`), leak-free 4-model ML pipeline + `temporal_80_20` / `cold_user_80_20` evaluation (`main.py --train`), and 7 diagnostic Matplotlib/Seaborn charts.
  - Folio-style Three.js r160 3D Hero (`32` Global + `6` Bollywood showcase posters, `K=70 / C=12.5` spring physics, Hover HUD with `Industry`, `ML Consensus`, and `Dataset Avg`, Spotlight `/` search).
  - CineRate Studio (`Movie Predictor`, `Discover & Rank`, `Data & Insights`, `Model Evaluation`, `About & Scope`) and Streamlit compatibility runner.
- **P1 (Implemented):**
  - Bollywood showcase posters (`3 Idiots`, `Dangal`, `Dilwale Dulhania Le Jayenge`, `Sholay`, `Andhadhun`, `Zindagi Na Milegi Dobara`) & `Bollywood Cinema Highlights` in `Data & Insights`.
  - Predictor autocomplete, Bollywood/Global quick picks, Verdict Hero card + star-meter bar, 5-model breakdown bars with plain-English explanations, and clickable **SVD Similar Movies**.
  - Discover & Rank filtering by `Industry`, `Genre`, `Era`, `Min ratings`, and `Rank by`.

---

## 4. Measured Evaluation Summary (Verified Local Run `20261130T181632Z`)

Dataset fingerprint: `01cecee786a1a32b7b75a6c9848335fa3b0c81c853c22c708dfa8a2e83aaf87b` (`102,259` valid ratings from `102,260` raw rows, `1` excluded, `9,762` movies including `28` Bollywood titles, `610` users, `3,795` tags).

### Primary Split (`random_rating_80_20`, `seed=42`, `81,807` train / `20,452` test rows)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Role |
|---|---:|---:|---:|---|
| **Ridge Regression** | `0.6666` | `0.8676` | `0.3038` | Best primary-split RMSE comparator |
| **Matrix Factorization (SVD)** | `0.6655` | `0.8697` | `0.3005` | 20D ALS latent similarity & collaborative bias |
| **Random Forest Regressor** | `0.6854` | `0.8907` | `0.2663` | Non-linear tree ensemble |
| **Global Mean Baseline** | `0.8237` | `1.0398` | `-0.0000` | Reference mean floor |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | **Ridge Regression** | `0.7956` | `1.0131` | `0.1031` | 20,452 |
| `temporal_80_20` | **Matrix Factorization (SVD)** | `0.7955` | `1.0175` | `0.0953` | 20,452 |
| `temporal_80_20` | **Global Mean Baseline** | `0.8483` | `1.0698` | `-0.0001` | 20,452 |
| `temporal_80_20` | **Random Forest Regressor** | `0.8595` | `1.0745` | `-0.0089` | 20,452 |
| `cold_user_80_20` | **Ridge Regression** | `0.7072` | `0.9158` | `0.1601` | 18,846 |
| `cold_user_80_20` | **Matrix Factorization (SVD)** | `0.7284` | `0.9343` | `0.1258` | 18,846 |
| `cold_user_80_20` | **Global Mean Baseline** | `0.8034` | `1.0068` | `-0.0152` | 18,846 |
| `cold_user_80_20` | **Random Forest Regressor** | `0.8578` | `1.0459` | `-0.0956` | 18,846 |

---

## 5. Product Decisions Locked in Phase 1

1. MovieLens `latest-small` + curated `data/bollywood/` (`1,424` supplement ratings) form the complete local catalogue; IMDb IDs are lookup links only.
2. No user profiles exist in UI or active API routes; predictions compute neutral audience-level estimates across models for realistic scores.
3. Three.js r160 (`src/frontend/web/vendor/three/`) and all 36 3D movie poster textures (`posters_sheet_a.webp` & `posters_sheet_b.webp`) run locally for offline localhost reliability.
4. `temporal_80_20` and `cold_user_80_20` benchmarks remain separated from primary random-split metrics.
5. Every displayed metric and chart reconciles directly with `outputs/model_metrics.csv`, `outputs/secondary_metrics.csv`, and `outputs/training_summary.json`.
