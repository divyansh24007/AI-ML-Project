# CineRate — Infrastructure, Environment & Operations Guide

> Covers VS Code terminal launch workflow, dataset verification, model artifact lifecycle, testing, and troubleshooting on Windows / Python 3.13.

---

## 1. Environment & VS Code Terminal Commands

- **Target Interpreter:** Standard **Python 3.13** (`py -3.13 -m venv .venv`).
- **Batch Automation:**
  - `scripts/setup_windows.bat` (invoked by root `setup_windows.bat`): detects/rebuilds `.venv` cleanly for Python 3.13, installs `requirements.txt`, ensures MovieLens files exist, and executes `python main.py --train`.
  - `scripts/run_app.bat` (invoked by root `run_app.bat`): activates `.venv`, opens browser, and runs `python main.py --serve`.
- **Direct VS Code Terminal Run (PowerShell):**
  ```powershell
  .\.venv\Scripts\python.exe main.py --serve --host 127.0.0.1 --port 8011 --open
  ```
- **Zero Secrets & Offline Assets:** `config/app.env.example` documents optional host/port/log overrides (`CINERATE_HOST`, `CINERATE_PORT`). Three.js r160 and all 36 poster illustrations live locally under `src/frontend/web/`.

---

## 2. Artifact Lifecycle & Reproducibility

| Path | Role | Rebuild Command |
|---|---|---|
| `data/ml-latest-small/` | Local MovieLens CSVs (`ratings.csv`, `movies.csv`, `links.csv`, `tags.csv`) | `python scripts/download_dataset.py` |
| `data/extensions/` | Curated 4 CSV extension tables (`movies.csv`, `links.csv`, `ratings.csv`, `tags.csv`) adding 20 New Hollywood (`2019–2024`), 20 South Indian, and 25 Bollywood entries (`4,006` ratings, `285` tags) | `python scripts/build_catalog_extensions.py` |
| `models/movie_rating_models.joblib` | Compressed (`compress=3`) schema-v3 bundle containing Ridge, RF, BiasedSVD, neutral priors, stats, and metadata | `python main.py --train` |
| `outputs/model_metrics.csv` & `secondary_metrics.csv` | Primary `80/20` random split and secondary temporal/cold-user metrics | `python main.py --train` |
| `outputs/*.png` | 7 diagnostic & EDA figures generated headlessly via Matplotlib `Agg` | `python main.py --train` |
| `src/frontend/web/assets/posters_sheet_*.webp` | Local `2336 × 1744` poster texture sheets + `posters_manifest.json` | `python scripts/build_poster_sheets.py` |

---

## 3. Verification & Release Commands

```powershell
# 1. Validate MovieLens + extensions CSV schemas and SHA-256 fingerprint
.\.venv\Scripts\python.exe main.py --check-data

# 2. Train all 4 models, run secondary benchmarks, and regenerate outputs
.\.venv\Scripts\python.exe main.py --train

# 3. Execute automated unit and FastAPI integration test suite (13 tests)
.\.venv\Scripts\python.exe -m pytest -v

# 4. Serve primary 3D Poster Hero + CineRate Studio
.\.venv\Scripts\python.exe main.py --serve --host 127.0.0.1 --port 8011
```
