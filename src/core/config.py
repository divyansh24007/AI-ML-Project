from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("CINERATE_DATA_DIR", str(PROJECT_ROOT / "data")))
DATASET_DIR = DATA_DIR / "ml-latest-small"
EXTENSIONS_DIR = DATA_DIR / "extensions"
MODEL_DIR = Path(os.getenv("CINERATE_MODEL_DIR", str(PROJECT_ROOT / "models")))
OUTPUT_DIR = Path(os.getenv("CINERATE_OUTPUT_DIR", str(PROJECT_ROOT / "outputs")))
DOCS_DIR = PROJECT_ROOT / "docs"
FRONTEND_WEB_DIR = PROJECT_ROOT / "src" / "frontend" / "web"

DATASET_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
REQUIRED_DATASET_FILES = ("ratings.csv", "movies.csv", "links.csv")
OPTIONAL_DATASET_FILES = ("tags.csv",)

BUNDLE_FILENAME = "movie_rating_models.joblib"
BUNDLE_PATH = MODEL_DIR / BUNDLE_FILENAME

SCHEMA_VERSION = 3
RANDOM_STATE = 42
TEST_SIZE = 0.20
RATING_MIN = 0.5
RATING_MAX = 5.0

APP_HOST = os.getenv("CINERATE_HOST", "127.0.0.1")
APP_PORT = int(os.getenv("CINERATE_PORT", "8000"))
LOG_LEVEL = os.getenv("CINERATE_LOG_LEVEL", "INFO")
