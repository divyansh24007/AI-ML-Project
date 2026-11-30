# CineRate — Movie Rating Prediction & 3D Showcase

> Global Cinema, New Hollywood (`2019–2024`), South Indian Cinema, and Bollywood rating prediction with a Three.js r160 3D movie-poster hero.

## Features
- **3D Movie Poster Showcase (`/`):** Diagonal row of 32 interactive 3D posters with spring wave hover HUD, `/` Spotlight quick search, and click-to-predict.
- **Realistic ML Pipeline (`src/services/`):** Leak-free comparison of **Ensemble Consensus**, **Biased Matrix Factorization (SVD)**, **Ridge Regression**, **Random Forest**, and **Global Mean Baseline** across MovieLens `latest-small` + curated `data/extensions/` (`104,841` valid ratings across `9,802` movies, `3,968` tags), plus 20D SVD cosine-similar movies.
- **CineRate Studio:** Search by title, MovieLens ID, language/tag, or IMDb ID (`tt...`); browse New Hollywood, South Indian, and Bollywood quick picks; rank movies in **Discover & Rank**; and inspect splits/charts.
- *Scope note: IMDb IDs link out cleanly with zero live IMDb scraping; `data/extensions/` (`movies.csv`, `links.csv`, `ratings.csv`, `tags.csv`) is a curated regional & modern supplement.*

## Run from VS Code Terminal (Windows / Python 3.13)

```powershell
# 1. Activate the local Python 3.13 environment
.\.venv\Scripts\Activate.ps1

# 2. (First time only or after data edits) Train & build outputs
python main.py --train

# 3. Start the FastAPI app + 3D Poster Hero on localhost
python main.py --serve --host 127.0.0.1 --port 8011 --open
```

Fresh clone setup: `.\setup_windows.bat` (creates `.venv`, installs dependencies, downloads MovieLens, trains models), then `.\run_app.bat` (or `.\.venv\Scripts\python.exe main.py --serve --port 8011`).

## Primary Results (`80/20` Random Split, `seed=42`, `20,969` Test Samples)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| **Ridge Regression** | 0.6617 | 0.8583 | 0.3061 | No |
| **Matrix Factorization (SVD)** | 0.6645 | 0.8648 | 0.2956 | **Yes (20D ALS)** |
| **Random Forest Regressor** | 0.6787 | 0.8810 | 0.2690 | No |
| **Global Mean Baseline** | 0.8192 | 1.0305 | -0.0001 | No |

## Docs
[PRD](docs/PRD.md) · [Project Report](docs/PROJECT_REPORT.md) · [Viva Notes](docs/VIVA_NOTES.md) · [Architecture](docs/01_FRONTEND_ARCHITECTURE.md) · [Modeling & API](docs/02_MODELING_AND_API_SPEC.md) · [Operations](docs/03_INFRASTRUCTURE_AND_OPERATIONS.md)
