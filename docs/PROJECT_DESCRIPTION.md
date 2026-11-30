# CineRate — Project Description

## 1. Problem Statement
Estimating how broadly a film resonates across audiences requires combining film-level consensus, era, and genre appeal with regularized collaborative filtering rather than naive unweighted averages or skewed single-user biases that saturate at `5.00 / 5.0`. Meanwhile, classic MovieLens `latest-small` stops in 2018 and lacks modern Hollywood releases alongside South Indian and Bollywood cinema.

## 2. Solution Overview
**CineRate** is an end-to-end Statistical Machine Learning application built on GroupLens **MovieLens latest-small** merged cleanly with curated regional and modern extensions (`data/extensions/`): **`104,841` valid ratings** across **`9,802` movies** (`20` New Hollywood `2019–2024`, `20` South Indian, `28` Bollywood titles) and **`3,968` community tags**. It pairs a **vendored Three.js r160 3D interactive movie-poster showcase** with a modular **FastAPI** backend and **CineRate Studio** interface so users can search across Hollywood, South Indian, Bollywood, and World Cinema, inspect neutral audience-level predictions (`Ensemble Consensus`, **SVD**, **Ridge**, **Random Forest**, **Baseline**), explore SVD cosine-similar movies, and audit random, temporal, and cold-user splits.

---

## 3. Core Platform Experience

1. **Interactive 3D Poster Hero (`/`):**
   - Renders 32 hardcover movie poster cases in Three.js r160 (`BoxGeometry(1, 1.5, 0.2)`), lifting smoothly in a spring wave before the `Libre Caslon Display` `"CineRate"` wordmark.
   - Hovering any poster reveals its Industry badge, **ML Consensus**, and **Dataset Avg**; `/` or `Ctrl+K` opens **Spotlight Quick Search**; clicking opens the title in **Movie Predictor**.
2. **Movie Predictor (Audience-Level ML Workbench):**
   - Resolves queries by title, MovieLens ID, industry (`hollywood`, `south`, `bollywood`), language/tag, or `tt...` IMDb ID, with curated quick picks for **Hollywood**, **South Indian**, and **Bollywood**.
   - Displays a verdict gauge (**Ensemble Consensus**), 5-model breakdown bars with plain-English explanations, community tags, IMDb title lookup link, and clickable **SVD Similar Movies**.
3. **Discover & Rank:**
   - Filters and ranks titles across `New Hollywood (2019–2024)`, `South Indian Cinema`, `Bollywood`, and `Global Classics` by Genre, Era, Min ratings, and Model score.
4. **Data & Insights + Model Evaluation:**
   - Displays **New Hollywood**, **South Indian Cinema**, and **Bollywood Cinema** highlight tables alongside distribution/genre/tag charts, primary `80/20` random-split metrics (`seed=42`), secondary `temporal_80_20` & `cold_user_80_20` metrics, and 7 diagnostic Matplotlib/Seaborn plots.
