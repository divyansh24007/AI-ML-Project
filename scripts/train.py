from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn  # noqa: E402

from src.core.config import APP_HOST, APP_PORT  # noqa: E402
from src.db.dataset_loader import load_dataset  # noqa: E402
from src.services.training import train_and_save  # noqa: E402


def run_check_data() -> int:
    ds = load_dataset(download=True)
    r = ds.report
    print("=" * 68)
    print("CINERATE - DATASET VALIDATION REPORT")
    print("=" * 68)
    print(f"Dataset directory        : {r.dataset_dir}")
    print(f"Dataset SHA-256          : {r.fingerprint}")
    print(f"Raw rating rows          : {r.ratings_raw_rows:,}")
    print(f"Valid rating rows        : {r.ratings_valid_rows:,}")
    print(f"Excluded rating rows     : {r.ratings_excluded_rows:,}")
    print(f"Duplicate movies removed : {r.duplicate_movies_removed:,}")
    print(f"Missing release years    : {r.missing_year_count:,}")
    print(f"Unique movies            : {r.movies_count:,} (Bollywood: {r.bollywood_movies_count:,}, Hollywood New: {r.hollywood_movies_count:,}, South Indian: {r.south_movies_count:,})")
    print(f"Unique users             : {r.users_count:,}")
    print(f"Extension rating rows    : {r.extension_ratings_count:,}")
    print(f"Tags rows available      : {r.tags_rows:,} (available={r.tags_available})")
    return 0


def run_train(force: bool = True) -> int:
    print("=" * 68)
    print("CINERATE - TRAINING AND EVALUATION")
    print("=" * 68)
    ds = load_dataset(download=True)
    print(
        f"Loaded {ds.report.ratings_valid_rows:,} ratings across {ds.report.movies_count:,} movies "
        f"(New Hollywood: {ds.report.hollywood_movies_count:,}, South Indian: {ds.report.south_movies_count:,}, Bollywood: {ds.report.bollywood_movies_count:,})."
    )
    bundle = train_and_save(force=force, dataset=ds)
    print("\nPRIMARY EVALUATION (80/20 random rating-level split, seed=42)")
    for row in sorted(bundle["metrics"], key=lambda item: item["RMSE"]):
        tag = " [Latent Similarity]" if row.get("supports_latent_similarity") else ""
        print(f"{row['Model']:<30} MAE={row['MAE']:.4f}  RMSE={row['RMSE']:.4f}  R2={row['R2']:.4f}{tag}")
    print("\nSECONDARY EVALUATION (temporal & cold-user splits)")
    for row in bundle.get("secondary_metrics", []):
        print(f"[{row['split_kind']}] {row['Model']:<28} MAE={row['MAE']:.4f}  RMSE={row['RMSE']:.4f}  R2={row['R2']:.4f}")
    print(f"\nBest overall model (RMSE): {bundle['best_model_name']}")
    print(f"Run ID                   : {bundle['run_id']}")
    print(f"Dataset SHA-256          : {bundle['dataset_fingerprint'][:16]}...")
    print("Saved model bundle       : models/movie_rating_models.joblib")
    print("Saved charts & metrics   : outputs/")
    return 0


def _find_available_port(host: str, preferred_port: int, max_offset: int = 20) -> int:
    import socket

    for port in range(preferred_port, preferred_port + max_offset + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex((host, port)) != 0:
                return port
    return preferred_port


def run_serve(host: str = APP_HOST, port: int = APP_PORT, open_browser: bool = False) -> int:
    chosen_port = _find_available_port(host, port)
    url = f"http://{host}:{chosen_port}/"
    print(f"Starting CineRate FastAPI + 3D Poster Web UI at {url}")
    if open_browser:
        import threading
        import webbrowser

        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    uvicorn.run("src.api.app:app", host=host, port=chosen_port, log_level="info")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CineRate dataset validation, training, and server CLI.")
    parser.add_argument("--check-data", action="store_true", help="Validate MovieLens CSV schemas and counts.")
    parser.add_argument("--train", action="store_true", help="Train and evaluate all models, writing artifacts.")
    parser.add_argument("--serve", action="store_true", help="Start the CineRate FastAPI web application.")
    parser.add_argument("--open", action="store_true", help="Open the browser automatically when starting the server.")
    parser.add_argument("--host", default=APP_HOST, help="Server host for --serve.")
    parser.add_argument("--port", type=int, default=APP_PORT, help="Server port for --serve.")
    args = parser.parse_args(argv)

    if args.check_data:
        return run_check_data()
    if args.serve:
        return run_serve(host=args.host, port=args.port, open_browser=args.open)
    # Default action (including bare `python main.py` or `python main.py --train`) runs training.
    return run_train(force=True)


if __name__ == "__main__":
    raise SystemExit(main())
