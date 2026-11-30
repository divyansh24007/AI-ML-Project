# Movie Rating Prediction Using Machine Learning (CineRate)

## Abstract
CineRate is an academic Statistical Machine Learning application built on GroupLens **MovieLens latest-small** paired with a curated 4-table extension (`data/extensions/`) covering **New Hollywood (`2019–2024`)**, **South Indian Cinema** (Telugu, Tamil, Malayalam, Kannada), and **Bollywood**. It validates and integrates anonymised ratings, movie metadata, release years, genres, IMDb/TMDb link mappings, and community tags, and evaluates four models: **Global Mean Baseline**, **Ridge Regression**, **Random Forest Regressor**, and **Regularized Biased Matrix Factorization (SVD)**. On the primary 80/20 random rating-level split (`seed=42`, `20,969` test rows), Ridge Regression achieves the lowest rating RMSE (`0.8583`, MAE `0.6617`, R² `0.3061`), while Biased Matrix Factorization (SVD) delivers nearly identical accuracy (`RMSE 0.8648`, MAE `0.6645`, R² `0.2956`) alongside 20D item factor similarity (`similar_items()`). Secondary chronological (`temporal_80_20`) and cold-user (`cold_user_80_20`) benchmarks quantify temporal drift and unseen-user degradation. An interactive FastAPI web application pairs a vendored Three.js r160 3D showcase of 32 movie posters with realistic neutral-audience predictions, model explanations, SVD similarity matching, and filterable discovery.

---

## 1. Problem Identification & Objectives
Movie ratings blend film quality, era, and genre appeal. Naive unweighted averages fail on low-sample titles, whereas injecting high-bias synthetic user profiles pushes popular films unrealistically to `5.00 / 5.0`. Meanwhile, classic MovieLens `latest-small` omits post-2018 Hollywood releases and regional Indian cinema. CineRate solves both issues with leak-free neutral-audience ML inference across a unified Global + New Hollywood + South Indian + Bollywood catalogue.

## 2. Dataset and Data Source
Verified via `python main.py --check-data` (SHA-256 `41772d7c39f17720e32b4b9e8b3ddd8cb0cb03a3bb43e6f75a79da345c53c139`):
- **Primary Core:** GroupLens **MovieLens latest-small** (`9,742` base titles, `100,836` ratings, `610` anonymised users, `3,683` tags).
- **Curated 4-CSV Extensions (`data/extensions/` — `movies.csv`, `links.csv`, `ratings.csv`, `tags.csv`):**
  - `20` **New Hollywood (`2019–2024`)** titles (*Oppenheimer*, *Dune: Part Two*, *Across the Spider-Verse*, *Top Gun: Maverick*, etc.)
  - `20` **South Indian Cinema** titles (*RRR*, *Baahubali 1 & 2*, *K.G.F 1 & 2*, *Kantara*, *Vikram*, *Kaithi*, *Jai Bhim*, *Drishyam (2013)*, *Kumbalangi Nights*, *Aavesham*, *Manjummel Boys*, etc.)
  - `25` **Bollywood** titles (`5` enriched MovieLens classics + `20` curated additions)
  - Total extension records: `4,006` curated supplement ratings and `285` tags.
- **Merged Validated Dataset:** `104,841` valid ratings (`1` out-of-range row excluded from `104,842` raw rows), `9,802` unique movies (`20` New Hollywood, `20` South Indian, `28` Bollywood), `13` imputed years, `19` genres, `3,968` tags.

**Scope rule:** IMDb IDs construct title lookup links (`https://www.imdb.com/title/tt.../`). CineRate never scrapes IMDb and explicitly discloses `data/extensions/` as a curated extension.

## 3. Methodology & Realistic Audience Inference
1. **Validation & Merging (`src/db/dataset_loader.py`):** Validates CSV schemas, filters rating bounds (`0.5–5.0`), deduplicates `(userId, movieId)`, parses years, assigns `industry` (`Hollywood`, `South Indian`, `Bollywood`, `Global`), builds binary genre flags, and hashes all CSVs.
2. **Leak-Free Splitting (`src/services/featurization.py`):** Splits ratings (`80/20`, `random_state=42`, `83,872` train / `20,969` test) **before** fitting encoders, scalers, leave-one-out statistics, or SVD factors.
3. **Neutral Audience Scoring (`src/services/prediction.py`):**
   - **Biased SVD (`K=20`, ALS):** Evaluates expectation at the mean training user vector (`mean_user_bias_ + mean_user_factor_ · q_i`) and computes 20D item cosine similarity.
   - **Ridge Regression (`alpha=12.0`, `lsqr`):** Uses training `movieId`, scaled `year`, and 19 genres centered by `ridge_neutral_user_offset`.
   - **Random Forest Regressor (`n_estimators=100`, `max_depth=18`):** Uses leave-one-out training history stats under neutral user priors (`global_mean`, `median_user_history_count`).
   - **Ensemble Consensus:** Average of **SVD**, **Ridge**, and **Random Forest** predictions (e.g., *Oppenheimer (2023)* `3.99`, *RRR (2022)* `3.99`, *Drishyam (2013)* `4.08`).

---

## 4. Measured Evaluation Results (`run_id: 20261130T184808Z`)

### Primary Benchmark — 80/20 Random Rating Split (`seed=42`, `20,969` Test Samples)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| **Ridge Regression** | `0.6617` | `0.8583` | `0.3061` | No |
| **Matrix Factorization (SVD)** | `0.6645` | `0.8648` | `0.2956` | **Yes (20D ALS)** |
| **Random Forest Regressor** | `0.6787` | `0.8810` | `0.2690` | No |
| **Global Mean Baseline** | `0.8192` | `1.0305` | `-0.0001` | No |

### Secondary Benchmarks — Temporal & Cold-User Generalization

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Samples |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | **Ridge Regression** | `0.7953` | `1.0126` | `0.0562` | 20,968 |
| `temporal_80_20` | **Matrix Factorization (SVD)** | `0.7926` | `1.0144` | `0.0530` | 20,968 |
| `temporal_80_20` | **Global Mean Baseline** | `0.8233` | `1.0424` | `-0.0000` | 20,968 |
| `temporal_80_20` | **Random Forest Regressor** | `0.8265` | `1.0678` | `-0.0494` | 20,968 |
| `cold_user_80_20` | **Ridge Regression** | `0.7024` | `0.9105` | `0.1611` | 19,397 |
| `cold_user_80_20` | **Matrix Factorization (SVD)** | `0.7225` | `0.9283` | `0.1280` | 19,397 |
| `cold_user_80_20` | **Global Mean Baseline** | `0.7968` | `1.0015` | `-0.0150` | 19,397 |
| `cold_user_80_20` | **Random Forest Regressor** | `0.8095` | `1.0120` | `-0.0365` | 19,397 |

## References
1. Harper, F. M., & Konstan, J. A. (2015). *The MovieLens Datasets: History and Context.* ACM TiiS, 5(4). https://doi.org/10.1145/2827872
2. Koren, Y., Bell, R., & Volinsky, C. (2009). *Matrix Factorization Techniques for Recommender Systems.* IEEE Computer, 42(8), 30–37.
3. Scikit-learn, FastAPI, Three.js, and pandas official documentation.
