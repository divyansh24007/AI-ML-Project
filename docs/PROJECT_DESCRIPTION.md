# CineRate — Project Description

## 1. Problem Statement
Estimating how broadly a movie resonates with audiences requires combining film-level signals (historical consensus, era, genre composition) with regularized collaborative filtering rather than raw averages that overfit sparse counts or user-biased scores that saturate at `5.00`. Meanwhile, many academic MovieLens demos suffer from target leakage, non-reproducible setups, missing regional cinema coverage (such as Bollywood), and unclear provenance between local ratings and IMDb links.

## 2. Solution Overview
**CineRate** is an end-to-end Statistical Machine Learning application built on GroupLens **MovieLens latest-small** paired with a curated **Bollywood Cinema extension** (`102,259` valid ratings across `9,762` movies including `28` Bollywood titles and `3,795` community tags). It combines a **Folio-inspired Three.js r160 3D interactive movie-poster showcase** with a modular **FastAPI** backend and **CineRate Studio** workspace so users can search Global or Bollywood films, inspect neutral audience-level predictions across multiple ML models, explore SVD cosine-similar movies, discover top-ranked titles by industry/genre/era, and audit model evaluation across random, chronological, and cold-user splits.

---

## 3. Core Platform Experience & End-to-End Flow

1. **Interactive 3D Poster Hero (`/`):**
   - Renders 32 Global Cinema & Bollywood films (including *3 Idiots*, *Dangal*, *Dilwale Dulhania Le Jayenge*, *Sholay*, *Andhadhun*, and *Zindagi Na Milegi Dobara*) as physical 3D poster cases in Three.js r160 (`BoxGeometry(1, 1.5, 0.2)`), lifting in a smooth spring wave in front of the `Libre Caslon Display` `"CineRate"` wordmark.
   - Hovering any poster reveals its industry badge, **ML Consensus** rating, and **Dataset Avg** (`count`); `/` or `Ctrl+K` opens **Spotlight Quick Search**; clicking opens the movie directly in **Movie Predictor**.
2. **Movie Predictor (Audience-Level ML Workbench):**
   - Resolves queries by title, MovieLens ID, industry (`bollywood`), tag, or normalized `tt...` IMDb ID, with live debounced autocomplete and Bollywood + Global quick picks.
   - Displays a verdict card (**Ensemble Consensus**, confidence tier, star-meter gauge, community average, tags, IMDb title lookup link), per-model comparison bars with plain-English explanations (**Ensemble Consensus**, **Matrix Factorization (SVD)**, **Ridge Regression**, **Random Forest Regressor**, **Global Mean Baseline**), and clickable **SVD Similar Movies** cards.
3. **Discover & Rank:**
   - Filters and ranks Global Cinema & Bollywood titles by **Industry**, **Genre**, **Era**, **Min ratings**, and **Model score**.
4. **Data & Insights + Model Evaluation:**
   - Highlights `Bollywood Cinema Highlights`, distribution/genre/tag charts with accessible table toggles, primary `80/20` random-split metrics (`seed=42`), secondary `temporal_80_20` & `cold_user_80_20` metrics, and 7 diagnostic Matplotlib/Seaborn plots.

---

## 4. Roadmap (Phases 1–5)
- **Phase 1 (Completed):** Clean Python 3.13 & DevSim-aligned modular codebase, MovieLens + curated Bollywood dataset extension, leak-free 4-model ML pipeline with ALS Biased SVD & neutral audience scoring, vendored Three.js 3D Poster Hero + CineRate Studio UI, automated `pytest` suite (`13` tests), and verified documentation.
- **Phase 2 (Metadata & Cold-Start Enrichment):** Optional TMDb/OMDb metadata enrichment and hybrid TF-IDF tag+genre cold-start scoring.
- **Phase 3 (Larger Regional Catalogues):** Expanded regional datasets across Hindi, Tamil, Telugu, Marathi, and global world cinema.
- **Phase 4 (Large-Scale Benchmarks):** Scale evaluation to MovieLens `ml-25m` / `ml-32m` with sparse Cython/GPU ALS and ranking metrics (`NDCG@K`, `Recall@K`).
- **Phase 5 (Deployment & Monitoring):** Containerized FastAPI deployment with automated dataset/model drift checks.
