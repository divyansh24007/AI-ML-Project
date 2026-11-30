# CineRate — Infrastructure, Environment & Operations Guide

> Covers local environment setup, dataset verification (MovieLens + curated Bollywood extension), model artifact lifecycle, testing, and troubleshooting on Windows / Python 3.13.

---

## 1. Environment & Dependency Management

- **Target Interpreter:** Standard **Python 3.13** (`py -3.13 -m venv .venv`).
- **Batch Automation:**
  - `scripts/setup_windows.bat` (invoked by root `setup_windows.bat`): detects and removes stale/incompatible `.venv` folders, builds a clean Python 3.13 `.venv`, installs `requirements.txt`, verifies MovieLens + Bollywood CSVs, and executes `python main.py --train`.
  - `scripts/run_app.bat` (invoked by root `run_app.bat`): activates `.venv`, opens the browser, and launches FastAPI (`python main.py --serve` with automatic fallback port selection if port `8000` is busy).
- **Zero Secrets & Offline Assets:** `config/app.env.example` and `.env.example` document optional host/port/log overrides (`CINERATE_HOST`, `CINERATE_PORT`). Three.js r160 and all 36 poster illustrations live locally under `src/frontend/web/`.

---

## 2. Artifact Lifecycle & Reproducibility

| Path | Role | Rebuild Command |
|---|---|---|
| `data/ml-latest-small/` | Local MovieLens CSVs (`ratings.csv`, `movies.csv`, `links.csv`, `tags.csv`) | `python scripts/download_dataset.py` |
| `data/bollywood/` | Curated Bollywood CSV supplement (`bollywood_movies.csv`, `ratings.csv`, `links.csv`, `tags.csv`) adding 20 iconic Bollywood titles + enriching 5 MovieLens Bollywood classics (`1,424` ratings, `112` tags) | `python scripts/create_bollywood_dataset.py` |
| `models/movie_rating_models.joblib` | Compressed (`compress=3`) schema-v3 bundle containing Ridge, RF, BiasedSVD, neutral priors, stats, and metadata | `python main.py --train` |
| `outputs/model_metrics.csv` & `secondary_metrics.csv` | Primary `80/20` random split and secondary temporal/cold-user metrics | `python main.py --train` |
| `outputs/*.png` | 7 diagnostic & EDA figures generated headlessly via Matplotlib `Agg` | `python main.py --train` |
| `src/frontend/web/assets/posters_sheet_*.webp` | Local `2336 × 1744` Global + Bollywood poster texture sheets + `posters_manifest.json` | `python scripts/build_poster_sheets.py` |

---

## 3. Verification & Release Commands

```powershell
# 1. Validate local MovieLens + Bollywood CSV schemas and SHA-256 fingerprint
.\.venv\Scripts\python.exe main.py --check-data

# 2. Train all 4 models, run secondary benchmarks, and regenerate outputs
.\.venv\Scripts\python.exe main.py --train

# 3. Execute automated unit and FastAPI integration test suite (13 tests)
.\.venv\Scripts\python.exe -m pytest -v

# 4. Serve primary 3D Poster Hero + CineRate Studio
.\.venv\Scripts\python.exe main.py --serve --host 127.0.0.1 --port 8011
```

---

## 4. Troubleshooting

- **`did not find executable at 'C:\Python314\python.exe'`:** Delete `.venv` and run `setup_windows.bat` so a fresh `.venv` is built using your local Python 3.13 interpreter.
- **Bundle compatibility error on startup:** Dataset CSVs changed or an older schema bundle is present. Run `python main.py --train` to regenerate `models/movie_rating_models.joblib` (`SCHEMA_VERSION = 3`).
- **Port already in use on `8000`:** `main.py --serve` automatically finds an open port (e.g. `8011`) when `--port` is unspecified or busy, or specify `--port 8011` explicitly.
- **Three.js 3D posters do not render:** Ensure WebGL is enabled in your browser and access the app via `http://127.0.0.1:8011/` (not `file://`). Local vendored Three.js files eliminate external CDN blocking.
