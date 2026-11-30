# CineRate — 12-Slide Presentation Outline

1. **Title** — *CineRate: Movie Rating Prediction & Personalized Recommendation System*; student, course, and guide details.
2. **Problem Identification** — Why rating prediction requires balancing movie quality with individual user taste; pitfalls of additive-only models and target leakage.
3. **Dataset & Provenance** — MovieLens `latest-small` (`100,836` ratings, `9,742` movies, `610` users, `3,683` tags); IMDb IDs as links only (no live IMDb scraping).
4. **Data Validation & Preprocessing** — Schema enforcement, `0.5–5.0` filtering, duplicate handling, release year extraction (`13` imputed), 19 binary genre columns, SHA-256 dataset fingerprinting.
5. **Exploratory Data Analysis** — Rating distribution (`rating_distribution.png`), genre averages (`average_rating_by_genre.png`), most-rated titles (`most_rated_movies.png`), and community tags (`tags.csv`).
6. **System Architecture** — Modular DevSim-inspired layering (`UI WebGL Hero + Studio -> FastAPI /api/v1 -> ML Services -> Local CSV/Joblib Storage`).
7. **Algorithms** — Global Mean Baseline, Ridge Regression (`alpha=12.0`), Random Forest Regressor (leave-one-out history), and Biased Matrix Factorization / SVD (ALS, `K=20`).
8. **Primary Evaluation (`80/20`, `seed=42`)** — Ridge RMSE `0.8671`, SVD RMSE `0.8729`, Random Forest RMSE `0.8954`, Baseline RMSE `1.0432`; actual-vs-predicted & residual charts.
9. **Personalization & Secondary Splits** — Why SVD solves Ridge's uniform ranking limitation; `temporal_80_20` & `cold_user_80_20` findings (including RF cold-start drop to `R²=-0.2050`).
10. **Live Prototype — 3D Poster Hero** — Screenshot of the Folio-inspired Three.js r160 32-poster wave hero (`docs/screenshots/hero_3d.png`) and click-to-predict HUD.
11. **Live Prototype — Predictor & For You** — Screenshots of Movie Predictor (showing model estimates vs actual rating vs community average) and SVD `For You` recommendations.
12. **Conclusion, Testing & Future Scope** — `pytest` verification (`tests/`), honest limitations, Phase 2 roadmap (hybrid content+CF, live metadata APIs), and GroupLens citation.

## Evidence Checklist Before Presenting
- [x] `python main.py --check-data` and `python main.py --train` executed locally.
- [x] `outputs/model_metrics.csv`, `outputs/secondary_metrics.csv`, and all 7 PNG charts generated.
- [x] `pytest` suite passes cleanly.
- [ ] Verify screenshots in `docs/screenshots/` and add your Name, Roll Number, Section, and Guide to Slide 1.
