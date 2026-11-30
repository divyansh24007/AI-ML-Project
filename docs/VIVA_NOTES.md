# Viva Preparation — CineRate Movie Rating Prediction

## 30-Second Project Explanation
"CineRate is an end-to-end Statistical ML application that predicts realistic audience ratings across Global Cinema and Bollywood films without artificial user-profile bias. We integrate MovieLens latest-small with a curated Bollywood extension (102,259 valid ratings, 9,762 movies including 28 Bollywood titles, 3,795 tags), split data strictly before fitting any transforms to eliminate leakage, and compare Global Mean Baseline, Ridge Regression, Random Forest, and Biased Matrix Factorization (SVD) across random, temporal, and cold-user benchmarks—served through a Three.js r160 3D movie-poster hero and FastAPI Studio."

---

## Key Technical Questions & Answers

**1. Why did you remove user profile selectors and change inference to neutral audience-level predictions?**  
Previously, anchoring predictions to a high-bias single user profile (such as `User #1` with a `+0.85` rating bias) pushed popular movies straight up to `5.00 / 5.0`, which looked unrealistic. By removing synthetic profile selectors and evaluating trained SVD (`mean_user_bias_ + mean_user_factor_ · q_i`), Ridge (`ridge_neutral_user_offset`), and Random Forest under neutral training user priors, popular films produce realistic, calibrated ratings (e.g., *The Shawshank Redemption* `4.20`, *Dangal* `4.02`, *3 Idiots* `3.88`, *Inception* `3.86`).

**2. How did you integrate Bollywood cinema responsibly without corrupting MovieLens?**  
MovieLens `latest-small` already had 8 Indian/Bollywood entries (such as *3 Idiots* `73881` and *Lagaan* `6776`), mostly with sparse counts. We created a clean separate module `scripts/create_bollywood_dataset.py` writing to `data/bollywood/`, adding 20 iconic Bollywood titles (`200001..200020`, `1,424` ratings, `112` tags) and explicitly disclosing in the UI and docs that it is a curated synthetic-supplement extension alongside MovieLens.

**3. How did you prevent target leakage?**  
All splits (`80/20` random, `temporal_80_20`, `cold_user_80_20`) happen before fitting one-hot encoders, standard scalers, history statistics, or SVD factors. For Random Forest training rows, `user_history_mean` and `movie_history_mean` use leave-one-out subtraction so a row's own rating never enters its features. Test rows read frozen training stats only.

**4. What happened on the secondary temporal and cold-user splits?**  
On `temporal_80_20`, RMSE increases from `~0.87` to `~1.013–1.075` due to catalogue/preference drift over time (with Random Forest dropping to `R² = -0.0089`). On `cold_user_80_20` (completely unseen users), Random Forest falls below the Global Mean Baseline (`RMSE = 1.0459`, `R² = -0.0956`) because its splits rely heavily on `user_history_mean`/`count`, whereas Ridge (`RMSE = 0.9158`) and SVD (`RMSE = 0.9343`) degrade gracefully using movie quality biases.

**5. How does SVD power "Similar Movies" without needing user accounts?**  
`BiasedSVDRecommender` learns 20-dimensional latent item vectors `q_i` during ALS training. `similar_items()` computes cosine similarity in that 20D item space to discover structurally similar films for every query movie in the Predictor.

---

## Verified Local Benchmark Metrics (`run_id: 20261130T181632Z`)

### Primary Evaluation (`random_rating_80_20`, `seed=42`, `20,452` test rows)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| Ridge Regression | 0.6666 | 0.8676 | 0.3038 | No |
| Matrix Factorization (SVD) | 0.6655 | 0.8697 | 0.3005 | **Yes (20D ALS)** |
| Random Forest Regressor | 0.6854 | 0.8907 | 0.2663 | No |
| Global Mean Baseline | 0.8237 | 1.0398 | -0.0000 | No |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | Ridge Regression | 0.7956 | 1.0131 | 0.1031 | 20,452 |
| `temporal_80_20` | Matrix Factorization (SVD) | 0.7955 | 1.0175 | 0.0953 | 20,452 |
| `temporal_80_20` | Global Mean Baseline | 0.8483 | 1.0698 | -0.0001 | 20,452 |
| `temporal_80_20` | Random Forest Regressor | 0.8595 | 1.0745 | -0.0089 | 20,452 |
| `cold_user_80_20` | Ridge Regression | 0.7072 | 0.9158 | 0.1601 | 18,846 |
| `cold_user_80_20` | Matrix Factorization (SVD) | 0.7284 | 0.9343 | 0.1258 | 18,846 |
| `cold_user_80_20` | Global Mean Baseline | 0.8034 | 1.0068 | -0.0152 | 18,846 |
| `cold_user_80_20` | Random Forest Regressor | 0.8578 | 1.0459 | -0.0956 | 18,846 |
