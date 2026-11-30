# Viva Preparation — CineRate Movie Rating Prediction

## 30-Second Project Explanation
"CineRate predicts how an anonymised MovieLens user would rate a movie and generates personalized recommendations. We validate the real MovieLens latest-small dataset (100,836 ratings, 9,742 movies, 610 users, 3,683 tags), prevent target leakage by splitting before fitting any transforms, and compare Global Mean Baseline, Ridge Regression, Random Forest Regressor, and Biased Matrix Factorization (SVD). We also run secondary temporal and cold-user splits to quantify limitations honestly, and present everything through a FastAPI web app with an interactive Three.js 3D movie-poster hero."

---

## Key Technical Questions & Answers

**1. Why use Biased Matrix Factorization (SVD) in addition to Ridge Regression?**  
Ridge Regression with one-hot `userId` and `movieId` is strictly additive ($\hat{r} = \text{user bias} + \text{movie bias} + \text{genres}$). Because there is no user×movie interaction term, Ridge ranks unseen movies in the exact same order for every user. Biased SVD learns 20 latent user and movie factors ($\mathbf{p}_u \cdot \mathbf{q}_i$) via Alternating Least Squares, allowing genuinely personalized rankings per user while keeping competitive RMSE (`0.8729` vs Ridge `0.8671`).

**2. How did you prevent target leakage?**  
All splits (`80/20` random, `temporal_80_20`, `cold_user_80_20`) occur before fitting one-hot encoders, standard scalers, history statistics, or SVD factors. For Random Forest training rows, `user_history_mean` and `movie_history_mean` use leave-one-out subtraction so a row's own rating never enters its features. Test rows only read frozen training statistics.

**3. What happened on the secondary temporal and cold-user splits?**  
On `temporal_80_20`, RMSE increases from `~0.87` to `~1.02` because user tastes and movie eras shift over time. On `cold_user_80_20` (unseen users), Random Forest degrades below the Global Mean Baseline (`RMSE = 1.0991, R² = -0.2050`) because it relies on historical user averages/counts, whereas Ridge (`RMSE = 0.9179`) and SVD (`RMSE = 0.9368`) fall back cleanly to item biases.

**4. Does the project fetch live IMDb ratings?**  
No. IMDb IDs from `links.csv` only construct external title-page lookup links (`https://www.imdb.com/title/tt.../`). All model estimates and community averages come from local MovieLens data and are clearly labeled separately.

**5. How does the 3D poster showcase work offline without API keys?**  
We packed 36 bespoke illustrated Criterion-style movie posters onto two local `2336 × 1744` `.webp` sprite sheets (`posters_sheet_a.webp` & `b.webp`) and map 32 physical `BoxGeometry` cases in Three.js r160 using exact UV cropping, `RoomEnvironment` PBR clearcoat reflections, and 4-sub-step spring wave physics (`K=70, C=12.5`).

---

## Verified Local Benchmark Metrics (`run_id: 20261130T171944Z`)

### Primary Evaluation (`random_rating_80_20`, `seed=42`, `20,168` test rows)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Personalizes Ranking? |
|---|---:|---:|---:|---|
| Ridge Regression | 0.6667 | 0.8671 | 0.3092 | No |
| Matrix Factorization (SVD) | 0.6687 | 0.8729 | 0.2998 | **Yes** |
| Random Forest Regressor | 0.6858 | 0.8954 | 0.2633 | No |
| Global Mean Baseline | 0.8253 | 1.0432 | -0.0000 | No |

### Secondary Splits (`temporal_80_20` & `cold_user_80_20`)

| Split Kind | Model | MAE ↓ | RMSE ↓ | R² ↑ | Test Rows |
|---|---|---:|---:|---:|---:|
| `temporal_80_20` | Ridge Regression | 0.7937 | 1.0157 | 0.1125 | 20,167 |
| `temporal_80_20` | Matrix Factorization (SVD) | 0.7909 | 1.0183 | 0.1079 | 20,167 |
| `temporal_80_20` | Random Forest Regressor | 0.8142 | 1.0211 | 0.1030 | 20,167 |
| `temporal_80_20` | Global Mean Baseline | 0.8540 | 1.0787 | -0.0010 | 20,167 |
| `cold_user_80_20` | Ridge Regression | 0.7087 | 0.9179 | 0.1595 | 18,572 |
| `cold_user_80_20` | Matrix Factorization (SVD) | 0.7305 | 0.9368 | 0.1246 | 18,572 |
| `cold_user_80_20` | Global Mean Baseline | 0.8062 | 1.0089 | -0.0153 | 18,572 |
| `cold_user_80_20` | Random Forest Regressor | 0.8982 | 1.0991 | -0.2050 | 18,572 |
