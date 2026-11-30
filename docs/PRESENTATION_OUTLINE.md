# CineRate — 12-Slide Presentation Outline

1. **Title** — *CineRate: Movie Rating Prediction & 3D Cinema Showcase*; student, course, and guide details.
2. **Problem Identification** — Predicting realistic general-audience movie ratings across Global, New Hollywood, South Indian, and Bollywood cinema without target leakage or inflated user-profile saturation.
3. **Dataset & Provenance** — MovieLens `latest-small` + curated 4-CSV extensions (`104,841` valid ratings, `9,802` movies including `20` New Hollywood, `20` South Indian, `28` Bollywood, `3,968` tags); IMDb links only.
4. **Data Validation & Preprocessing** — Schema enforcement, `0.5–5.0` filtering (`1` excluded), year parsing (`13` imputed), `industry` classification, `19` binary genres, SHA-256 dataset fingerprint.
5. **Exploratory Data Analysis** — Rating distribution, genre averages, most-rated films, community tags, and regional cinema highlight tables.
6. **System Architecture** — Modular DevSim-inspired layering (`Vendored Three.js r160 Hero + Studio -> FastAPI /api/v1 -> ML Services -> CSV/Joblib Storage`).
7. **Algorithms & Neutral Scoring** — Global Mean Baseline, Ridge Regression (`alpha=12.0`), Random Forest (leave-one-out history), Biased SVD (ALS, `K=20`), and **Ensemble Consensus**.
8. **Primary Evaluation (`80/20`, `seed=42`, `20,969` samples)** — Ridge RMSE `0.8583` (`MAE 0.6617`, `R² 0.3061`), SVD RMSE `0.8648` (`MAE 0.6645`, `R² 0.2956`), RF `0.8810`, Baseline `1.0305`.
9. **Secondary Splits & Cold-Start Findings** — `temporal_80_20` drift (`1.0126–1.0678` RMSE) & `cold_user_80_20` RF drop (`R²=-0.0365`) vs Ridge/SVD bias resilience.
10. **Live Prototype — 3D Showcase Hero** — Screenshot (`docs/screenshots/hero_3d.png`) featuring the editorial `"CineRate"` wordmark, 32 rising 3D posters, Hover HUD, and `/` Spotlight search.
11. **Live Prototype — Predictor & Discover** — Screenshots (`docs/screenshots/predictor.png`, `discover.png`) showing *Oppenheimer (2023)* (`3.99`), *RRR (2022)* (`3.99`), South Indian & New Hollywood discovery filters, and SVD Similar Movies.
12. **Conclusion, Testing & Future Scope** — `pytest` verification (`13` passed), honest scope disclosures, Phase 2 roadmap, and GroupLens citation.
