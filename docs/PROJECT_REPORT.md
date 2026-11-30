# Movie Rating Prediction Using Machine Learning (CineRate)

## Abstract
CineRate is an academic Statistical Machine Learning application built on GroupLens **MovieLens latest-small** paired with a curated **Bollywood Cinema** supplement (`data/bollywood/`). It validates and integrates anonymised ratings, movie metadata, release years, genres, IMDb/TMDb link mappings, and community tags, and evaluates four models: **Global Mean Baseline**, **Ridge Regression**, **Random Forest Regressor**, and **Regularized Biased Matrix Factorization (SVD)**. On the primary 80/20 random rating-level split (`seed=42`, `20,452` test rows), Ridge Regression achieves the lowest rating RMSE (`0.8676`, MAE `0.6666`, R² `0.3038`), while Biased Matrix Factorization (SVD) delivers nearly identical rating accuracy (`RMSE 0.8697`, MAE `0.6655`, R² `0.3005`) plus 20D item factor similarity (`similar_items()`). Secondary chronological (`temporal_80_20`) and cold-user (`cold_user_80_20`) benchmarks quantify temporal drift and unseen-user degradation. An interactive FastAPI web application pairs a vendored Three.js r160 3D showcase of 32 Global & Bollywood posters with realistic neutral-audience predictions, model explanations, SVD similarity matching, and filterable discovery.

---

## 1. Problem Identification
Movie ratings blend consensus film quality, era, and genre appeal. Naive averages fail when rating counts are small, whereas injecting skewed individual user biases into a public predictor pushes popular classics artificially toward `5.00 / 5.0`. Formulated as a regression and similarity task, CineRate predicts realistic neutral-audience ratings on the `0.5–5.0` scale across Global and Bollywood cinema while maintaining zero target leakage.

## 2. Objectives
- Integrate and validate a real-world ratings dataset (`MovieLens latest-small`) alongside a curated Bollywood cinema extension (`data/bollywood/`).
- Enforce zero target leakage across preprocessing, leave-one-out history features, and alternating least squares factorization.
- Replace user-biased prediction clamping (`5.00`) with realistic general-audience inference across **Ensemble Consensus**, **Biased SVD**, **Ridge**, **Random Forest**, and **Global Mean Baseline**.
- Benchmark models rigorously on primary random (`80/20`) and secondary (`temporal_80_20`, `cold_user_80_20`) splits.
- Deliver an interactive 3D showcase and Studio web app without user-profile gatekeeping.

## 3. Dataset and Data Source
Verified via `python main.py --check-data` (SHA-256 `01cecee786a1a32b7b75a6c9848335fa3b0c81c853c22c708dfa8a2e83aaf87b`):
- **Primary Core:** GroupLens **MovieLens latest-small** (`9,742` base titles, `100,836` ratings, `610` anonymised users, `3,683` tags).
- **Bollywood Supplement (`data/bollywood/`, curated synthetic supplement):** Adds `20` iconic Bollywood films (`movieId` `200001..200020`), enriches `5` existing MovieLens Bollywood titles (`73881` *3 Idiots*, `6776` *Lagaan*, `57183` *Taare Zameen Par*, `120138` *PK*, `171751` *Munna Bhai M.B.B.S.*), and provides `1,424` curated supplement ratings and `112` tags across `28` total Bollywood films.
- **Merged Validated Dataset:** `102,259` valid ratings (`1` out-of-range row excluded from `102,260` raw rows), `9,762` unique movies (`13` missing years imputed with median), `19` genres, `3,795` tags.

**Important scope rule:** IMDb IDs construct title lookup links (`https://www.imdb.com/title/tt.../`). CineRate never scrapes IMDb and never claims live IMDb scores; `data/bollywood/` is explicitly disclosed as a curated extension.

## 4. Methodology & Realistic Audience Inference
1. **Validation & Merging (`src/db/dataset_loader.py`):** Validates CSV schemas, filters rating bounds (`0.5–5.0`), deduplicates `(userId, movieId)` pairs, parses years, encodes `industry` (`Bollywood` vs `Global`), builds binary genre flags, and hashes the dataset.
2. **Leak-Free Splitting (`src/services/featurization.py`):** Splits ratings (`80/20`, `random_state=42`, `81,807` train / `20,452` test) **before** fitting encoders, scalers, leave-one-out statistics, or SVD factors.
3. **Neutral Audience Scoring (`src/services/prediction.py`):**
   - **Biased SVD (`K=20`, ALS):** Learns $\hat{r}_{ui} = \mu + b_u + b_i + \mathbf{p}_u \cdot \mathbf{q}_i$, then evaluates audience consensus at the mean training user vector (`mean_user_bias_ + mean_user_factor_ · q_i`) and computes cosine similarity over $\mathbf{q}_i$.
   - **Ridge Regression (`alpha=12.0`, `lsqr`):** Uses training `movieId`, scaled `year`, and 19 genres centered by the training `ridge_neutral_user_offset`.
   - **Random Forest Regressor (`n_estimators=100`, `max_depth=18`):** Uses leave-one-out training history stats under neutral user priors (`global_mean`, `median_user_history_count`).
   - **Ensemble Consensus:** Average of **SVD**, **Ridge**, and **Random Forest** predictions (e.g., *The Shawshank Redemption* `4.20`, *Dangal* `4.02`, *3 Idiots* `3.88`, *Inception* `3.86`).

---

## 5. Measured Evaluation Results (`run_id: 20261130T181632Z`)

### Primary Benchmark — 80/20 Random Rating Split (`seed=42`, `20,452` Test Samples)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| **Ridge Regression** | `0.6666` | `0.8676` | `0.3038` | No |
| **Matrix Factorization (SVD)** | `0.6655` | `0.8697` | `0.3005` | **Yes (20D ALS)** |
| **Random Forest Regressor** | `0.6854` | `0.8907` | `0.2663` | No |
| **Global Mean Baseline** | `0.8237` | `1.0398` | `-0.0000` | No |

### Secondary Benchmarks — Temporal & Cold-User Generalization

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Samples |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | **Ridge Regression** | `0.7956` | `1.0131` | `0.1031` | 20,452 |
| `temporal_80_20` | **Matrix Factorization (SVD)** | `0.7955` | `1.0175` | `0.0953` | 20,452 |
| `temporal_80_20` | **Global Mean Baseline** | `0.8483` | `1.0698` | `-0.0001` | 20,452 |
| `temporal_80_20` | **Random Forest Regressor** | `0.8595` | `1.0745` | `-0.0089` | 20,452 |
| `cold_user_80_20` | **Ridge Regression** | `0.7072` | `0.9158` | `0.1601` | 18,846 |
| `cold_user_80_20` | **Matrix Factorization (SVD)** | `0.7284` | `0.9343` | `0.1258` | 18,846 |
| `cold_user_80_20` | **Global Mean Baseline** | `0.8034` | `1.0068` | `-0.0152` | 18,846 |
| `cold_user_80_20` | **Random Forest Regressor** | `0.8578` | `1.0459` | `-0.0956` | 18,846 |

**Key findings:**
1. Under the random split, Ridge (`0.8676` RMSE) and SVD (`0.8697` RMSE, lowest MAE at `0.6655`) both cut error by ~`0.17` stars (~`16.5%`) over the Global Mean Baseline and explain ~`30%` of variance.
2. Under `temporal_80_20`, RMSE increases to `~1.013–1.075` across models, demonstrating real temporal catalogue/taste drift (with Ridge and SVD outperforming Random Forest and Baseline).
3. Under `cold_user_80_20` (`18,846` test samples), Random Forest drops below the Global Mean Baseline (`RMSE 1.0459, R² -0.0956`) because tree splits depend heavily on `user_history_mean`/`count`, whereas Ridge (`0.9158`) and SVD (`0.9343`) fall back cleanly to item quality biases.

---

## 6. Application Workflow & Diagnostic Artifacts
- **3D Showcase (`/`):** Vendored Three.js r160 WebGL hero displaying 32 interactive Global & Bollywood poster cases with spring wave Hover HUD (`ML Consensus` & `Dataset Avg`) and `/` Spotlight search.
- **CineRate Studio:** Debounced live Predictor with Bollywood & Global quick picks, verdict gauge, 5-model explanations, and SVD Similar Movies; `Discover & Rank` by Industry/Genre/Era; `Data & Insights` with `Bollywood Cinema Highlights`; and `Model Evaluation` displaying 7 diagnostic Matplotlib/Seaborn plots in `outputs/`.

## 7. Limitations & Future Scope
- Small-scale academic corpus (`102,259` ratings; Bollywood supplement is curated synthetic data for academic representation).
- Unseen titles without ratings fall back honestly to the global training mean (`is_fallback=True`).
- Future work includes larger regional catalogues, TF-IDF plot/tag hybrid embeddings for zero-rating titles, and MovieLens 25M/32M scaling.

## References
1. Harper, F. M., & Konstan, J. A. (2015). *The MovieLens Datasets: History and Context.* ACM TiiS, 5(4). https://doi.org/10.1145/2827872
2. Koren, Y., Bell, R., & Volinsky, C. (2009). *Matrix Factorization Techniques for Recommender Systems.* IEEE Computer, 42(8), 30–37.
3. Scikit-learn, FastAPI, Three.js, and pandas official documentation.
