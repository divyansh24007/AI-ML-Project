# Viva Preparation — CineRate Movie Rating Prediction

## 30-Second Project Explanation
"CineRate predicts realistic general-audience movie ratings across Global Cinema, New Hollywood (2019–2024), South Indian Cinema, and Bollywood without artificial user-profile saturation. We merge GroupLens MovieLens latest-small with a curated 4-CSV regional & modern extension (104,841 valid ratings, 9,802 movies, 3,968 tags), split data strictly before fitting transforms to prevent target leakage, and compare Global Mean Baseline, Ridge Regression, Random Forest, and Biased Matrix Factorization (SVD) across random, temporal, and cold-user benchmarks—served via a Three.js r160 3D showcase and FastAPI Studio."

---

## Key Technical Questions & Answers

**1. Why remove user profiles and use neutral audience-level predictions?**  
Anchoring predictions to a high-bias single profile (like `User #1` with `+0.85` personal bias) saturated popular movies at `5.00 / 5.0`. Evaluating SVD (`mean_user_bias_ + mean_user_factor_ · q_i`), Ridge (`ridge_neutral_user_offset`), and Random Forest under neutral training priors produces realistic expectations (e.g., *Oppenheimer (2023)* `3.99`, *RRR (2022)* `3.99`, *3 Idiots (2009)* `3.88`).

**2. How are New Hollywood, South Indian, and Bollywood movies integrated cleanly?**  
We keep raw MovieLens `latest-small/` untouched and generate a structured 4-table supplement in `data/extensions/` (`movies.csv`, `links.csv`, `ratings.csv`, `tags.csv`) via `scripts/build_catalog_extensions.py`—adding 20 New Hollywood releases (`2019–2024`), 20 South Indian cinema hits (Telugu, Tamil, Malayalam, Kannada), and 25 Bollywood titles, tagged with explicit `industry` metadata.

**3. How did you prevent target leakage?**  
All splits (`80/20` random, `temporal_80_20`, `cold_user_80_20`) run before fitting one-hot encoders, standard scalers, history statistics, or SVD factors. Random Forest training features use leave-one-out subtraction so no rating leaks into its own predictors.

**4. What happened on secondary temporal and cold-user splits?**  
On `temporal_80_20`, RMSE rises from `~0.86` to `~1.013–1.068` due to temporal catalogue drift (with Random Forest slipping to `R² = -0.0494`). On `cold_user_80_20` (unseen users), Random Forest falls below the Baseline (`RMSE = 1.0120, R² = -0.0365`), whereas Ridge (`RMSE = 0.9105`) and SVD (`RMSE = 0.9283`) degrade gracefully using learned movie biases.

---

## Verified Local Benchmark Metrics (`run_id: 20261130T184808Z`)

### Primary Evaluation (`random_rating_80_20`, `seed=42`, `20,969` test rows)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| Ridge Regression | 0.6617 | 0.8583 | 0.3061 | No |
| Matrix Factorization (SVD) | 0.6645 | 0.8648 | 0.2956 | **Yes (20D ALS)** |
| Random Forest Regressor | 0.6787 | 0.8810 | 0.2690 | No |
| Global Mean Baseline | 0.8192 | 1.0305 | -0.0001 | No |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | Ridge Regression | 0.7953 | 1.0126 | 0.0562 | 20,968 |
| `temporal_80_20` | Matrix Factorization (SVD) | 0.7926 | 1.0144 | 0.0530 | 20,968 |
| `temporal_80_20` | Global Mean Baseline | 0.8233 | 1.0424 | -0.0000 | 20,968 |
| `temporal_80_20` | Random Forest Regressor | 0.8265 | 1.0678 | -0.0494 | 20,968 |
| `cold_user_80_20` | Ridge Regression | 0.7024 | 0.9105 | 0.1611 | 19,397 |
| `cold_user_80_20` | Matrix Factorization (SVD) | 0.7225 | 0.9283 | 0.1280 | 19,397 |
| `cold_user_80_20` | Global Mean Baseline | 0.7968 | 1.0015 | -0.0150 | 19,397 |
| `cold_user_80_20` | Random Forest Regressor | 0.8095 | 1.0120 | -0.0365 | 19,397 |
