# CineRate — Expanded Product Requirements Document

## Metadata Summary

| Field | Definition |
|---|---|
| **Product** | CineRate — Movie Rating Prediction & 3D Poster Showcase Platform |
| **Tagline** | Explore Global Cinema, New Hollywood, South Indian, and Bollywood ratings with transparent, reproducible ML. |
| **Document Status** | Phase 1 completed implementation grounded in verified local runs (`run_id: 20261130T184808Z`). |
| **Release** | **Phase 1: Complete Academic ML Prototype, 3D Web Showcase & Interactive Studio** |
| **Core MVP** | Validated MovieLens `latest-small` + curated 4-CSV regional & modern extension (`104,841` ratings, `9,802` movies including `20` New Hollywood `2019–2024`, `20` South Indian, and `28` Bollywood titles, `3,968` tags); reproducible, leakage-controlled evaluation; Baseline, Ridge, Random Forest, Biased Matrix Factorization (SVD), and Ensemble Consensus audience scoring; Folio-inspired vendored Three.js r160 3D movie-poster hero; FastAPI REST API + CineRate Studio workspace; `pytest` suite (`13` tests); and clean documentation. |
| **Primary Platform** | Local Python 3.13 + FastAPI web application (`http://127.0.0.1:8011/`) with optional Streamlit compatibility (`app.py`). |
| **Product Owner Decisions** | Pair MovieLens `latest-small` with curated 4-table `data/extensions/` (`4,006` supplement ratings); remove synthetic user-profile selectors so predictions stay realistic and neutral instead of `5.00`-saturated; remove regional clicker clutter from the Home Hero while supporting Hollywood, South Indian, Bollywood, and Global in Studio search & discovery; report `random_rating_80_20` (`seed=42`) alongside separate `temporal_80_20` and `cold_user_80_20` benchmarks; prohibit IMDb scraping or fabricated metrics. |

> **MVP truth statement.** CineRate Phase 1 trains and evaluates models strictly on historical ratings in GroupLens MovieLens `latest-small` plus the curated local CSV extension (`data/extensions/`). It does **not** scrape IMDb, retrieve live IMDb scores, require user profile logins, or claim commercial recommendation scale. Community averages and ML estimates are distinct quantities and are labeled separately wherever displayed.

---

## 1. Product Principles
1. **Honest provenance over inflated accuracy.** Every metric and score identifies its model, split, seed, and dataset source, disclosing `data/extensions/` clearly as a curated supplement.
2. **Realistic audience-level inference.** Predictions never inflate estimates using skewed individual user biases; verified examples stay calibrated (*Oppenheimer (2023)* `3.99 / 5.0`, *RRR (2022)* `3.99 / 5.0`, *Dangal (2016)* `4.02 / 5.0`, *3 Idiots (2009)* `3.88 / 5.0`, *The Shawshank Redemption (1994)* `4.20 / 5.0`).
3. **Zero target leakage.** All encoders, scalers, leave-one-out history statistics, and latent factors are fitted strictly on training partitions.
4. **Latent item structure.** `BiasedSVDRecommender` learns 20D item vectors used both for collaborative rating estimation and cosine similar-movie discovery.
5. **Offline reproducibility & clean repo structure.** SHA-256 dataset fingerprinting (`41772d7c39f17720e32b4b9e8b3ddd8cb0cb03a3bb43e6f75a79da345c53c139`), `SCHEMA_VERSION == 3`, vendored Three.js r160, local sprite sheets, and clean DevSim-aligned directories.

---

## 2. Measured Evaluation Summary (Verified Local Run `20261130T184808Z`)

Dataset fingerprint: `41772d7c39f17720e32b4b9e8b3ddd8cb0cb03a3bb43e6f75a79da345c53c139` (`104,841` valid ratings from `104,842` raw rows, `1` excluded, `9,802` movies including `20` New Hollywood, `20` South Indian, `28` Bollywood, `610` users, `3,968` tags).

### Primary Split (`random_rating_80_20`, `seed=42`, `83,872` train / `20,969` test rows)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Role |
|---|---:|---:|---:|---|
| **Ridge Regression** | `0.6617` | `0.8583` | `0.3061` | Best primary-split RMSE comparator |
| **Matrix Factorization (SVD)** | `0.6645` | `0.8648` | `0.2956` | 20D ALS latent similarity & collaborative bias |
| **Random Forest Regressor** | `0.6787` | `0.8810` | `0.2690` | Non-linear tree ensemble |
| **Global Mean Baseline** | `0.8192` | `1.0305` | `-0.0001` | Reference mean floor |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | **Ridge Regression** | `0.7953` | `1.0126` | `0.0562` | 20,968 |
| `temporal_80_20` | **Matrix Factorization (SVD)** | `0.7926` | `1.0144` | `0.0530` | 20,968 |
| `temporal_80_20` | **Global Mean Baseline** | `0.8233` | `1.0424` | `-0.0000` | 20,968 |
| `temporal_80_20` | **Random Forest Regressor** | `0.8265` | `1.0678` | `-0.0494` | 20,968 |
| `cold_user_80_20` | **Ridge Regression** | `0.7024` | `0.9105` | `0.1611` | 19,397 |
| `cold_user_80_20` | **Matrix Factorization (SVD)** | `0.7225` | `0.9283` | `0.1280` | 19,397 |
| `cold_user_80_20` | **Global Mean Baseline** | `0.7968` | `1.0015` | `-0.0150` | 19,397 |
| `cold_user_80_20` | **Random Forest Regressor** | `0.8095` | `1.0120` | `-0.0365` | 19,397 |
