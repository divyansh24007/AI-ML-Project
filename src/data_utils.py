"""Backward-compatible wrapper around src.db dataset and catalogue helpers."""
from __future__ import annotations

from src.core.config import DATA_DIR, DATASET_DIR, DATASET_URL, PROJECT_ROOT, REQUIRED_DATASET_FILES
from src.core.errors import DatasetSetupError
from src.db.catalog_repo import resolve_movie_query
from src.db.dataset_loader import ensure_dataset, extract_year, load_dataset as _load_bundle

REQUIRED_FILES = REQUIRED_DATASET_FILES


def load_dataset(download: bool = True):
    """Return the legacy 6-tuple expected by earlier scripts and Streamlit helpers."""
    bundle = _load_bundle(download=download)
    return (
        bundle.ratings,
        bundle.movies,
        bundle.links,
        bundle.merged,
        bundle.genre_names,
        bundle.genre_cols,
    )


__all__ = [
    "DATA_DIR",
    "DATASET_DIR",
    "DATASET_URL",
    "DatasetSetupError",
    "PROJECT_ROOT",
    "REQUIRED_FILES",
    "ensure_dataset",
    "extract_year",
    "load_dataset",
    "resolve_movie_query",
]
