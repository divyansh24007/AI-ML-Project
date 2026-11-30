from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.db.dataset_loader import load_dataset
from src.services.training import train_and_save


def _create_synthetic_dir(base: Path) -> Path:
    ds_dir = base / "ml-latest-small"
    ds_dir.mkdir(parents=True, exist_ok=True)

    movies = pd.DataFrame([
        {"movieId": 1, "title": "Toy Story (1995)", "genres": "Adventure|Animation|Comedy"},
        {"movieId": 2, "title": "Matrix, The (1999)", "genres": "Action|Sci-Fi"},
        {"movieId": 3, "title": "Inception (2010)", "genres": "Action|Sci-Fi|Thriller"},
        {"movieId": 4, "title": "Notebook, The (2004)", "genres": "Drama|Romance"},
        {"movieId": 5, "title": "Pride & Prejudice (2005)", "genres": "Drama|Romance"},
        {"movieId": 6, "title": "Blade Runner (1982)", "genres": "Sci-Fi|Thriller"},
        {"movieId": 7, "title": "Casablanca (1942)", "genres": "Drama|Romance"},
        {"movieId": 8, "title": "Untitled Mystery", "genres": "(no genres listed)"},
    ])
    links = pd.DataFrame([
        {"movieId": 1, "imdbId": "0114709", "tmdbId": 862},
        {"movieId": 2, "imdbId": "0133093", "tmdbId": 603},
        {"movieId": 3, "imdbId": "1375666", "tmdbId": 27205},
        {"movieId": 4, "imdbId": "0332280", "tmdbId": 11036},
        {"movieId": 5, "imdbId": "0414387", "tmdbId": 4348},
        {"movieId": 6, "imdbId": "0083658", "tmdbId": 78},
        {"movieId": 7, "imdbId": "0034583", "tmdbId": 289},
        {"movieId": 8, "imdbId": pd.NA, "tmdbId": pd.NA},
    ])

    rows = []
    ts = 1000000
    for uid in range(1, 5):
        for mid, r in [(1, 4.0), (2, 5.0), (3, 5.0), (4, 1.5), (5, 1.0), (6, 4.5)]:
            ts += 100
            rows.append({"userId": uid, "movieId": mid, "rating": r, "timestamp": ts})
    for uid in range(5, 9):
        for mid, r in [(1, 3.5), (2, 1.5), (3, 1.0), (4, 5.0), (5, 5.0), (7, 4.5)]:
            ts += 100
            rows.append({"userId": uid, "movieId": mid, "rating": r, "timestamp": ts})
    rows.append({"userId": 1, "movieId": 7, "rating": 9.5, "timestamp": ts + 1})
    rows.append({"userId": 2, "movieId": 7, "rating": 0.0, "timestamp": ts + 2})

    tags = pd.DataFrame([
        {"userId": 1, "movieId": 2, "tag": "cyberpunk", "timestamp": 1000100},
        {"userId": 2, "movieId": 2, "tag": "philosophical", "timestamp": 1000200},
        {"userId": 5, "movieId": 4, "tag": "classic romance", "timestamp": 1000300},
    ])

    pd.DataFrame(rows).to_csv(ds_dir / "ratings.csv", index=False)
    movies.to_csv(ds_dir / "movies.csv", index=False)
    links.to_csv(ds_dir / "links.csv", index=False)
    tags.to_csv(ds_dir / "tags.csv", index=False)
    return ds_dir


@pytest.fixture()
def synthetic_dataset_dir(tmp_path: Path) -> Path:
    """Create a deterministic offline MovieLens-schema dataset fixture."""
    return _create_synthetic_dir(tmp_path)


@pytest.fixture(scope="module")
def synthetic_bundle(tmp_path_factory: pytest.TempPathFactory):
    root = tmp_path_factory.mktemp("synth_bundle")
    ds_dir = _create_synthetic_dir(root)
    ds = load_dataset(download=False, dataset_dir=ds_dir)
    bundle = train_and_save(
        force=True,
        dataset=ds,
        bundle_path=root / "models" / "test_bundle.joblib",
        output_dir=root / "outputs",
    )
    return ds, bundle
