# CineRate — 12-Slide Presentation Outline

1. **Title** — *CineRate: Movie Rating Prediction & 3D Cinema Showcase*; student, course, and guide details.
2. **Problem Identification** — Predicting realistic general-audience movie ratings across Global & Bollywood cinema without target leakage or inflated user-profile saturation.
3. **Dataset & Provenance** — MovieLens `latest-small` + curated Bollywood extension (`102,259` valid ratings, `9,762` movies including `28` Bollywood titles, `3,795` tags); IMDb links only (zero scraping).
4. **Data Validation & Preprocessing** — Schema enforcement, `0.5–5.0` filtering (`1` excluded), year parsing (`13` imputed), `industry` flag, `19` binary genres, SHA-256 dataset fingerprint.
5. **Exploratory Data Analysis** — Rating distribution, genre averages, most-rated films, community tags, and `Bollywood Cinema Highlights`.
6. **System Architecture** — Modular DevSim-inspired layering (`Vendored Three.js r160 Hero + Studio -> FastAPI /api/v1 -> ML Services -> CSV/Joblib Storage`).
7. **Algorithms & Neutral Scoring** — Global Mean Baseline, Ridge Regression (`alpha=12.0`), Random Forest (leave-one-out history), Biased SVD (ALS, `K=20`), and **Ensemble Consensus**.
8. **Primary Evaluation (`80/20`, `seed=42`, `20,452` samples)** — Ridge RMSE `0.8676` (MAE `0.6666`, R² `0.3038`), SVD RMSE `0.8697` (MAE `0.6655`, R² `0.3005`), RF `0.8907`, Baseline `1.0398`.
9. **Secondary Splits & Cold-Start Findings** — `temporal_80_20` drift (~`1.013–1.075` RMSE) & `cold_user_80_20` RF drop (`R²=-0.0956`) vs Ridge/SVD bias resilience.
10. **Live Prototype — 3D Showcase Hero** — Screenshot (`docs/screenshots/hero_3d.png`) featuring Global & Bollywood 3D posters (*3 Idiots*, *Dangal*, *DDLJ*), Hover HUD, and Spotlight `/` search.
11. **Live Prototype — Predictor & Discover Bollywood** — Screenshots (`docs/screenshots/predictor.png`, `discover.png`) showing realistic predictions (*Dangal* `4.02`, *Shawshank* `4.20`), explanations, and SVD Similar Movies.
12. **Conclusion, Testing & Future Scope** — `pytest` verification (`13` passed), honest scope disclosures, Phase 2 roadmap, and GroupLens citation.

## Evidence Checklist Before Presenting
- [x] `python main.py --check-data` and `python main.py --train` executed locally (`run_id: 20261130T181632Z`).
- [x] `outputs/model_metrics.csv`, `outputs/secondary_metrics.csv`, and all 7 PNG charts generated.
- [x] `pytest` suite (`13` tests) passes cleanly.
- [x] Fresh screenshots verified in `docs/screenshots/` (`hero_3d.png`, `predictor.png`, `discover.png`, `evaluation.png`, `hero_mobile.png`).
- [ ] Add your Name, Roll Number, Section, and Faculty Guide to Slide 1 before presenting.
