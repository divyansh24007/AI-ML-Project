# Movie Rating Prediction Using Machine Learning (CineRate)

## Abstract
CineRate is an academic Statistical Machine Learning prototype built on the GroupLens **MovieLens latest-small** dataset. It validates and integrates anonymised user ratings, movie metadata, release years, genres, IMDb/TMDb link mappings, and community tags, and evaluates four models: **Global Mean Baseline**, **Ridge Regression**, **Random Forest Regressor**, and **Regularized Biased Matrix Factorization (SVD)**. On the primary 80/20 random rating-level split (`seed=42`, `20,168` test rows), Ridge Regression achieves the lowest rating RMSE (`0.8671`, MAE `0.6667`, R² `0.3092`), while Biased Matrix Factorization (SVD) delivers nearly identical rating accuracy (RMSE `0.8729`, MAE `0.6687`, R² `0.2998`) alongside true user×item latent interactions required for personalized recommendations. Secondary chronological (`temporal_80_20`) and cold-user (`cold_user_80_20`) benchmarks demonstrate the impact of temporal drift and unseen-user degradation. An interactive FastAPI web application pairs a Folio-inspired Three.js r160 3D movie-poster hero with search, prediction comparison, personalized SVD recommendations, EDA, and model diagnostics.

---

## 1. Problem Identification
Movie ratings are subjective and depend on both general title quality and individual taste. Formulated as a regression and personalized ranking task, the objective is to predict a user's numerical rating on the MovieLens `0.5–5.0` half-star scale and rank unseen films tailored to each user profile.

## 2. Objectives
- Acquire and validate a documented, real-world user–movie ratings dataset (`MovieLens latest-small`).
- Integrate ratings with movie metadata (`title`, `genres`, extracted release `year`), link mappings (`imdbId`, `tmdbId`), and community tags (`tags.csv`).
- Enforce zero target leakage across preprocessing, feature engineering, and factorization.
- Compare additive linear models, tree ensembles, and latent-factor collaborative filtering using MAE, RMSE, and R² across primary and secondary splits.
- Deliver an interactive 3D showcase and studio web application with transparent provenance labels.

## 3. Dataset and Data Source
The system uses **MovieLens latest-small** (GroupLens Research), verified via `python main.py --check-data` (dataset SHA-256 `b98c08a7381fa8ed0f27cb5edbdeeafb74f9ea6e53efa6461af5b3f8ba528c16`):
- `ratings.csv`: `100,836` valid ratings (`0` excluded), `610` unique anonymised users, `0.5–5.0` scale, UNIX timestamps.
- `movies.csv`: `9,742` unique titles (`13` missing title years imputed with dataset median year), `19` genre categories.
- `links.csv`: MovieLens `movieId` mapped to `imdbId` and `tmdbId`.
- `tags.csv`: `3,683` community-contributed tag applications surfaced as descriptive metadata.

**Important scope rule:** IMDb IDs construct title-page links (`https://www.imdb.com/title/tt.../`). CineRate never scrapes IMDb and never claims live IMDb scores.

## 4. Methodology & Model Development
1. **Validation & Cleaning (`src/db/dataset_loader.py`):** Validates CSV schemas, filters rating bounds (`0.5–5.0`), deduplicates `(userId, movieId)` keeping latest timestamp, parses release years, creates binary genre indicators, and computes a SHA-256 dataset fingerprint.
2. **Leak-Free Splitting (`src/services/featurization.py`):** Splits ratings (`80/20`, `random_state=42`, `80,668` train / `20,168` test) **before** fitting encoders, scalers, leave-one-out history statistics, or SVD factors.
3. **Models (`src/services/training.py`, `src/services/models/matrix_factorization.py`):**
   - **Global Mean Baseline:** Predicts the training-set mean rating (`~3.5`).
   - **Ridge Regression (`alpha=12.0`, `lsqr`):** One-hot encodes `userId` and `movieId` plus scaled `year` and 19 binary genre columns. Strong rating baseline, but strictly additive—unable to distinguish relative movie rankings across different users.
   - **Random Forest Regressor (`n_estimators=100`, `max_depth=18`, `min_samples_leaf=3`):** Uses leakage-safe leave-one-out training history features (`user_history_mean`, `user_history_count`, `movie_history_mean`, `movie_history_count`), `year`, and genres.
   - **Matrix Factorization (`BiasedSVDRecommender` via ALS):** Learns $\hat{r}_{ui} = \mu + b_u + b_i + \mathbf{p}_u \cdot \mathbf{q}_i$ ($K=20$, $\lambda_b=5.0$, $\lambda_f=8.0$, `16` iterations) strictly on training pairs, enabling genuine user-specific rankings and explicit cold-start fallbacks.

---

## 5. Measured Evaluation Results (`run_id: 20261130T171944Z`)

### Primary Benchmark — 80/20 Random Rating Split (`seed=42`, `20,168` Test Samples)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Personalizes Ranking? |
|---|---:|---:|---:|---|
| **Ridge Regression** | `0.6667` | `0.8671` | `0.3092` | No (additive bias) |
| **Matrix Factorization (SVD)** | `0.6687` | `0.8729` | `0.2998` | **Yes (20 latent factors)** |
| **Random Forest Regressor** | `0.6858` | `0.8954` | `0.2633` | No |
| **Global Mean Baseline** | `0.8253` | `1.0432` | `-0.0000` | No |

### Secondary Benchmarks — Temporal & Cold-User Generalization

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Samples |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | **Ridge Regression** | `0.7937` | `1.0157` | `0.1125` | 20,167 |
| `temporal_80_20` | **Matrix Factorization (SVD)** | `0.7909` | `1.0183` | `0.1079` | 20,167 |
| `temporal_80_20` | **Random Forest Regressor** | `0.8142` | `1.0211` | `0.1030` | 20,167 |
| `temporal_80_20` | **Global Mean Baseline** | `0.8540` | `1.0787` | `-0.0010` | 20,167 |
| `cold_user_80_20` | **Ridge Regression** | `0.7087` | `0.9179` | `0.1595` | 18,572 |
| `cold_user_80_20` | **Matrix Factorization (SVD)** | `0.7305` | `0.9368` | `0.1246` | 18,572 |
| `cold_user_80_20` | **Global Mean Baseline** | `0.8062` | `1.0089` | `-0.0153` | 18,572 |
| `cold_user_80_20` | **Random Forest Regressor** | `0.8982` | `1.0991` | `-0.2050` | 18,572 |

**Key findings:**
1. Under the random split, Ridge and SVD both reduce RMSE by ~`0.17` stars (~`16–17%`) over the Global Mean Baseline and explain ~`30–31%` of rating variance.
2. Under chronological evaluation (`temporal_80_20`), RMSE rises to `~1.016–1.021` across all models, demonstrating real preference/catalogue drift over time (with SVD slightly leading in MAE at `0.7909`).
3. Under completely unseen users (`cold_user_80_20`), Random Forest drops below the Global Mean Baseline (`R² = -0.2050`) because its tree splits rely heavily on `user_history_mean`/`count`, whereas Ridge (`0.9179`) and SVD (`0.9368`) fall back cleanly to item biases.

---

## 6. Application Workflow & Diagnostic Artifacts
- **3D Showcase (`/`):** Three.js r160 WebGL hero displaying 32 interactive movie poster cases on local `2336 × 1744` `.webp` sheets with spring-physics hover waves and click-to-predict routing.
- **CineRate Studio:** Search by title/ID/IMDb ID, compare all 4 model estimates with historical user ratings, explore SVD recommendations (`For You`), inspect EDA tables/charts, and review evaluation plots saved in `outputs/` (`model_comparison.png`, `actual_vs_predicted.png`, `residual_distribution.png`, `feature_importance.png`, `rating_distribution.png`, `average_rating_by_genre.png`, `most_rated_movies.png`).

## 7. Limitations & Future Scope
- Small-scale historical dataset (`100k` ratings, `610` anonymous users); not representative of all viewers.
- Cold-start users/movies have no learned SVD latent vectors and rely on bias fallbacks.
- Future Phase 2 work includes hybrid tag/genre content features for cold-start personalization, live TMDb/OMDb metadata integration, and ranking metrics (`NDCG@K`, `Recall@K`).

## References
1. Harper, F. M., & Konstan, J. A. (2015). *The MovieLens Datasets: History and Context.* ACM TiiS, 5(4). https://doi.org/10.1145/2827872
2. Koren, Y., Bell, R., & Volinsky, C. (2009). *Matrix Factorization Techniques for Recommender Systems.* IEEE Computer, 42(8), 30–37.
3. Scikit-learn, FastAPI, Three.js, and pandas official documentation.
