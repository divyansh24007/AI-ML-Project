# CineRate — Movie Rating Prediction & 3D Showcase

> Global Cinema + Bollywood rating prediction (`Ensemble Consensus`, **SVD**, **Ridge**, **Random Forest**) with a Three.js r160 3D interactive movie-poster showcase.

## Highlights
- **3D Poster Showcase (`/`):** Diagonal row of 32 interactive 3D posters (Global + Bollywood) with spring wave hover HUD, `/` Spotlight quick search, and click-to-predict.
- **Realistic ML Predictor (`src/services/`):** Neutral audience-level predictions across **Ensemble Consensus**, **Biased SVD**, **Ridge Regression**, **Random Forest**, and **Global Mean Baseline** on MovieLens `latest-small` + curated Bollywood extension (`102,259` valid ratings, `9,762` movies including `28` Bollywood titles, `3,795` tags), plus 20D SVD latent-space similar movies.
- **Discover & Rank:** Filter and rank Global & Bollywood titles by industry, genre, era, rating support, and model score.
- *Scope note: IMDb IDs link out cleanly (`tt...`) with zero live IMDb scraping; `data/bollywood/` is a curated synthetic-supplement extension.*

## Quickstart (Windows / Python 3.13)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py --train
pytest -q
python main.py --serve --open
```

Or run **`setup_windows.bat`** then **`run_app.bat`**. *(Streamlit UI: `python -m streamlit run app.py`)*

## Primary Results (`80/20` Random Split, `seed=42`, `20,452` Test Samples)

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Latent Similarity |
|---|---:|---:|---:|---|
| **Ridge Regression** | 0.6666 | 0.8676 | 0.3038 | No |
| **Matrix Factorization (SVD)** | 0.6655 | 0.8697 | 0.3005 | **Yes (20D ALS)** |
| **Random Forest Regressor** | 0.6854 | 0.8907 | 0.2663 | No |
| **Global Mean Baseline** | 0.8237 | 1.0398 | -0.0000 | No |

## Docs
[PRD](docs/PRD.md) · [Project Report](docs/PROJECT_REPORT.md) · [Viva Notes](docs/VIVA_NOTES.md) · [Architecture](docs/01_FRONTEND_ARCHITECTURE.md) · [Modeling & API](docs/02_MODELING_AND_API_SPEC.md)
