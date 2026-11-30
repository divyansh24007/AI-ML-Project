# CineRate — Movie Rating Prediction & 3D Showcase

> MovieLens rating prediction, personalized Matrix Factorization (SVD) recommendations, and a Three.js 3D movie poster showcase.

## Features
- **3D Movie Poster Showcase (`/`):** Three.js r160 WebGL diagonal row of 32 movie cases with spring wave animation, hover HUD, and click-to-predict.
- **ML Pipeline (`src/services/`):** Leak-free comparison of **Ridge Regression**, **Biased Matrix Factorization (SVD)**, **Random Forest**, and **Global Mean Baseline** on MovieLens `latest-small` (`100,836` ratings, `9,742` movies, `610` users, `3,683` tags).
- **CineRate Studio:** Search by title, MovieLens ID, or IMDb ID (`tt...`), compare model predictions vs historical ratings, filter SVD recommendations (`For You`), and explore EDA & evaluation splits (`random_rating_80_20`, `temporal_80_20`, `cold_user_80_20`).
- *Note: IMDb IDs open title links only; no live IMDb scores are scraped.*

## Quickstart (Windows / Python 3.13)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\download_dataset.py
python main.py --train
pytest -q
python main.py --serve --open
```

Or double-click **`setup_windows.bat`** then **`run_app.bat`**. *(Streamlit compatibility UI: `python -m streamlit run app.py`)*

## Primary Results (`80/20` Random Split, `seed=42`)

| Model | MAE | RMSE | R² | Personalizes |
|---|---:|---:|---:|---|
| Ridge Regression | 0.6667 | 0.8671 | 0.3092 | No |
| Matrix Factorization (SVD) | 0.6687 | 0.8729 | 0.2998 | Yes |
| Random Forest Regressor | 0.6858 | 0.8954 | 0.2633 | No |
| Global Mean Baseline | 0.8253 | 1.0432 | -0.0000 | No |

## Project Structure & Docs
- `src/` (`core`, `db`, `schemas`, `services`, `api`, `frontend/web`) · `tests/` · `scripts/` · `config/` · `outputs/`
- Full specs & reports: [PRD](docs/PRD.md) · [Project Report](docs/PROJECT_REPORT.md) · [Viva Notes](docs/VIVA_NOTES.md) · [Architecture](docs/01_FRONTEND_ARCHITECTURE.md) · [Modeling & API](docs/02_MODELING_AND_API_SPEC.md)
