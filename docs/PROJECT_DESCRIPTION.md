# CineRate — Project Description

## 1. Problem Statement
Movie ratings are subjective and depend on both general movie quality and individual viewer taste. Simple popularity averages ignore personal genre and style preferences, while naive additive ID regressions cannot differentiate relative rankings across users. At the same time, student ML prototypes often suffer from target leakage, non-reproducible setups, and unclear boundaries between real historical ratings and live external sources like IMDb.

## 2. Solution Overview
**CineRate** is an end-to-end Statistical Machine Learning application built on GroupLens **MovieLens latest-small** (`100,836` ratings from `610` users across `9,742` movies with `3,683` community tags). It pairs a **Folio-inspired Three.js r160 3D interactive movie-poster showcase** with a modular **FastAPI** backend and **CineRate Studio** interface so users can search titles, inspect leak-free predictions across four algorithms, browse personalized recommendations from **Biased Matrix Factorization (SVD)**, and audit model evaluation across random, chronological, and cold-user splits.

---

## 3. Core Platform Experience & End-to-End Flow

1. **Interactive 3D Poster Hero (`/`):**
   - Renders 32 iconic MovieLens titles as physical 3D hardcover poster cases in Three.js r160 (`BoxGeometry(1, 1.5, 0.2)`), lifting in a smooth pointer-driven spring wave in front of the `Libre Caslon Display` `"CineRate"` wordmark.
   - Hovering any poster reveals its MovieLens community average and live SVD rating estimate for the active profile; clicking opens the movie directly in **Movie Predictor**.
2. **Movie Predictor:**
   - Resolves queries by title, MovieLens ID, or normalized `tt...` IMDb ID.
   - Compares **Matrix Factorization (SVD)**, **Ridge Regression**, **Random Forest Regressor**, and **Global Mean Baseline** side-by-side against the MovieLens community average and (when available) the selected user's actual historical MovieLens rating.
   - Surfaces community tags (`tags.csv`) and provides a clearly labeled IMDb title lookup link.
3. **Personalized Discovery (`For You`):**
   - Uses `BiasedSVDRecommender` latent factors to score and rank unseen movies for the selected user, supporting genre and minimum-rating filters.
4. **Exploratory Insights & Honest Evaluation (`Data & Insights` & `Model Evaluation`):**
   - Displays validated dataset statistics, distribution/genre/tag charts with accessible table alternatives, primary `80/20` random-split metrics (`seed=42`), secondary `temporal_80_20` & `cold_user_80_20` metrics, and 7 diagnostic Matplotlib/Seaborn plots.

---

## 4. Roadmap (Phases 1–5)
- **Phase 1 (Completed):** Clean Python 3.13 & DevSim-aligned modular codebase, leak-free 4-model ML pipeline with ALS Biased SVD, FastAPI REST API, Folio-inspired 3D Movie Poster Hero + CineRate Studio UI, automated `pytest` suite, and verified documentation.
- **Phase 2 (Metadata & Cold-Start Enrichment):** Optional TMDb/OMDb metadata enrichment (with secure server-side API keys) and content-based hybrid cold-start scoring using TF-IDF over tags + genres.
- **Phase 3 (Interactive User Onboarding):** Persistent user accounts and live "rate 5 movies to calibrate latent vector" onboarding flow.
- **Phase 4 (Large-Scale Benchmarks):** Scale evaluation to MovieLens `ml-25m` / `ml-32m` with sparse GPU/Cython ALS or implicit-feedback ranking metrics (NDCG@K, Recall@K).
- **Phase 5 (Deployment & Monitoring):** Containerized FastAPI + CDN deployment with automated dataset/model drift checks.
