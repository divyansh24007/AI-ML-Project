from __future__ import annotations

import hashlib
import re
import urllib.request
import zipfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.core.config import (
    BOLLYWOOD_DIR,
    DATA_DIR,
    DATASET_DIR,
    DATASET_URL,
    RATING_MAX,
    RATING_MIN,
    REQUIRED_DATASET_FILES,
)
from src.core.errors import DatasetSetupError
from src.core.logging import get_logger

logger = get_logger(__name__)

BOLLYWOOD_MOVIELENS_IDS = {668, 670, 5135, 6776, 57183, 73881, 120138, 171751}


@dataclass(frozen=True)
class DatasetValidationReport:
    """Explicit record of loaded files, exclusions, Bollywood supplement, and fingerprint."""

    dataset_dir: str
    fingerprint: str
    ratings_raw_rows: int
    ratings_valid_rows: int
    ratings_excluded_rows: int
    duplicate_movies_removed: int
    missing_year_count: int
    movies_count: int
    bollywood_movies_count: int
    bollywood_ratings_count: int
    users_count: int
    tags_rows: int
    tags_available: bool


@dataclass(frozen=True)
class DatasetBundle:
    """Validated in-memory MovieLens + Bollywood tables and derived genre indicators."""

    ratings: pd.DataFrame
    movies: pd.DataFrame
    links: pd.DataFrame
    tags: pd.DataFrame
    merged: pd.DataFrame
    genre_names: list[str]
    genre_cols: list[str]
    report: DatasetValidationReport


def ensure_dataset(refresh: bool = False) -> Path:
    """Ensure MovieLens latest-small is present locally; download once if needed."""
    if not refresh and all((DATASET_DIR / name).exists() for name in REQUIRED_DATASET_FILES):
        return DATASET_DIR

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    archive = DATA_DIR / "ml-latest-small.zip"
    try:
        request = urllib.request.Request(
            DATASET_URL,
            headers={"User-Agent": "CineRateAcademicMLProject/3.0"},
        )
        with urllib.request.urlopen(request, timeout=40) as response, archive.open("wb") as out:
            out.write(response.read())
        with zipfile.ZipFile(archive, "r") as zf:
            root = DATA_DIR.resolve()
            for member in zf.infolist():
                target = (DATA_DIR / member.filename).resolve()
                if root not in target.parents and target != root:
                    raise DatasetSetupError("The downloaded dataset archive contains an unsafe path.")
            zf.extractall(DATA_DIR)
    except DatasetSetupError:
        raise
    except Exception as exc:
        raise DatasetSetupError(
            "The MovieLens dataset could not be downloaded automatically.\n\n"
            "Download ml-latest-small.zip from https://grouplens.org/datasets/movielens/latest/ "
            f"and extract 'ml-latest-small' into '{DATA_DIR}'.\n\nTechnical details: {exc}"
        ) from exc
    finally:
        if archive.exists():
            archive.unlink()

    if not all((DATASET_DIR / name).exists() for name in REQUIRED_DATASET_FILES):
        raise DatasetSetupError(
            f"Dataset files are missing. Expected {', '.join(REQUIRED_DATASET_FILES)} inside {DATASET_DIR}."
        )
    return DATASET_DIR


def compute_dataset_fingerprint(folder: Path, bollywood_dir: Path | None = None) -> str:
    """Compute a deterministic SHA-256 fingerprint across MovieLens and optional Bollywood CSVs."""
    digest = hashlib.sha256()
    for name in ("ratings.csv", "movies.csv", "links.csv", "tags.csv"):
        path = folder / name
        if path.exists():
            digest.update(name.encode("utf-8"))
            with path.open("rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    digest.update(chunk)
    if bollywood_dir and bollywood_dir.exists():
        for name in ("bollywood_movies.csv", "bollywood_links.csv", "bollywood_ratings.csv", "bollywood_tags.csv"):
            path = bollywood_dir / name
            if path.exists():
                digest.update(f"bollywood/{name}".encode("utf-8"))
                with path.open("rb") as fh:
                    for chunk in iter(lambda: fh.read(65536), b""):
                        digest.update(chunk)
    return digest.hexdigest()


def extract_year(title: str) -> int:
    """Extract a four-digit release year from a MovieLens title."""
    match = re.search(r"\((\d{4})\)\s*$", str(title))
    return int(match.group(1)) if match else 0


def _validate_columns(df: pd.DataFrame, required: set[str], filename: str) -> None:
    if not required.issubset(df.columns):
        raise DatasetSetupError(f"{filename} must contain columns: {sorted(required)}")


def _load_dataset_uncached(folder: Path, bollywood_folder: Path | None, fingerprint: str) -> DatasetBundle:
    if not all((folder / name).exists() for name in REQUIRED_DATASET_FILES):
        raise DatasetSetupError(f"Dataset files not found in {folder}")

    ratings_raw = pd.read_csv(folder / "ratings.csv")
    movies_raw = pd.read_csv(folder / "movies.csv")
    links_raw = pd.read_csv(folder / "links.csv")

    _validate_columns(ratings_raw, {"userId", "movieId", "rating"}, "ratings.csv")
    _validate_columns(movies_raw, {"movieId", "title", "genres"}, "movies.csv")
    _validate_columns(links_raw, {"movieId"}, "links.csv")

    bollywood_ids = set(BOLLYWOOD_MOVIELENS_IDS)
    bollywood_ratings_count = 0

    if bollywood_folder and bollywood_folder.exists():
        bm_path = bollywood_folder / "bollywood_movies.csv"
        bl_path = bollywood_folder / "bollywood_links.csv"
        br_path = bollywood_folder / "bollywood_ratings.csv"
        if bm_path.exists():
            bm_df = pd.read_csv(bm_path)
            _validate_columns(bm_df, {"movieId", "title", "genres"}, "bollywood_movies.csv")
            bollywood_ids.update(int(x) for x in bm_df["movieId"].dropna())
            movies_raw = pd.concat([movies_raw, bm_df], ignore_index=True)
        if bl_path.exists():
            bl_df = pd.read_csv(bl_path)
            links_raw = pd.concat([links_raw, bl_df], ignore_index=True)
        if br_path.exists():
            br_df = pd.read_csv(br_path)
            _validate_columns(br_df, {"userId", "movieId", "rating"}, "bollywood_ratings.csv")
            bollywood_ratings_count = int(len(br_df))
            ratings_raw = pd.concat([ratings_raw, br_df], ignore_index=True)

    raw_count = int(len(ratings_raw))
    ratings = ratings_raw.dropna(subset=["userId", "movieId", "rating"]).copy()
    ratings["userId"] = pd.to_numeric(ratings["userId"], errors="coerce")
    ratings["movieId"] = pd.to_numeric(ratings["movieId"], errors="coerce")
    ratings["rating"] = pd.to_numeric(ratings["rating"], errors="coerce")
    ratings = ratings.dropna(subset=["userId", "movieId", "rating"]).copy()
    ratings = ratings[ratings["rating"].between(RATING_MIN, RATING_MAX)].copy()
    ratings["userId"] = ratings["userId"].astype(int)
    ratings["movieId"] = ratings["movieId"].astype(int)
    if "timestamp" in ratings.columns:
        ratings["timestamp"] = pd.to_numeric(ratings["timestamp"], errors="coerce").fillna(0).astype(int)
    else:
        ratings["timestamp"] = 0

    ratings = ratings[(ratings["userId"] > 0) & (ratings["movieId"] > 0)].copy()
    ratings = ratings.sort_values("timestamp").drop_duplicates(["userId", "movieId"], keep="last").reset_index(drop=True)
    valid_count = int(len(ratings))
    excluded_count = raw_count - valid_count

    movies_before_dedup = int(len(movies_raw))
    movies = movies_raw.dropna(subset=["movieId", "title"]).copy()
    movies["movieId"] = pd.to_numeric(movies["movieId"], errors="coerce")
    movies = movies.dropna(subset=["movieId"]).copy()
    movies["movieId"] = movies["movieId"].astype(int)
    movies = movies.drop_duplicates("movieId", keep="last").copy()
    dup_movies_removed = movies_before_dedup - int(len(movies))

    movies["title"] = movies["title"].astype(str)
    movies["genres"] = movies["genres"].fillna("(no genres listed)").astype(str)
    movies["industry"] = movies["movieId"].apply(lambda mid: "Bollywood" if int(mid) in bollywood_ids else "Global")
    raw_years = movies["title"].apply(extract_year).replace(0, pd.NA)
    missing_year_count = int(raw_years.isna().sum())
    median_year = int(raw_years.dropna().median()) if raw_years.notna().any() else 2000
    movies["year"] = raw_years.fillna(median_year).astype(int)

    links = links_raw.dropna(subset=["movieId"]).drop_duplicates("movieId", keep="last").copy()
    links["movieId"] = pd.to_numeric(links["movieId"], errors="coerce")
    links = links.dropna(subset=["movieId"]).copy()
    links["movieId"] = links["movieId"].astype(int)
    if "imdbId" not in links.columns:
        links["imdbId"] = pd.NA
    if "tmdbId" not in links.columns:
        links["tmdbId"] = pd.NA

    tags_frames = []
    tags_path = folder / "tags.csv"
    if tags_path.exists():
        tags_frames.append(pd.read_csv(tags_path))
    if bollywood_folder and (bollywood_folder / "bollywood_tags.csv").exists():
        tags_frames.append(pd.read_csv(bollywood_folder / "bollywood_tags.csv"))

    if tags_frames:
        tags = pd.concat(tags_frames, ignore_index=True)
        if {"userId", "movieId", "tag"}.issubset(tags.columns):
            tags = tags.dropna(subset=["movieId", "tag"]).copy()
            tags["movieId"] = pd.to_numeric(tags["movieId"], errors="coerce")
            tags = tags.dropna(subset=["movieId"]).copy()
            tags["movieId"] = tags["movieId"].astype(int)
            tags["tag_clean"] = tags["tag"].astype(str).str.strip()
            tags = tags[tags["tag_clean"] != ""].copy()
            tags_available = True
        else:
            tags = pd.DataFrame(columns=["userId", "movieId", "tag", "timestamp", "tag_clean"])
            tags_available = False
    else:
        tags = pd.DataFrame(columns=["userId", "movieId", "tag", "timestamp", "tag_clean"])
        tags_available = False

    genre_names = sorted({
        genre
        for raw in movies["genres"]
        for genre in raw.split("|")
        if genre and genre != "(no genres listed)"
    })
    genre_cols = [f"genre__{name}" for name in genre_names]
    genre_dummies = movies["genres"].str.get_dummies(sep="|")
    for genre, col in zip(genre_names, genre_cols):
        movies[col] = genre_dummies[genre].astype(int) if genre in genre_dummies.columns else 0

    movie_stats = ratings.groupby("movieId")["rating"].agg(movie_mean="mean", movie_count="count").reset_index()
    movies = movies.merge(movie_stats, on="movieId", how="left")
    movies["movie_mean"] = movies["movie_mean"].fillna(float(ratings["rating"].mean()) if len(ratings) else 3.5)
    movies["movie_count"] = movies["movie_count"].fillna(0).astype(int)
    movies = movies.merge(links[["movieId", "imdbId", "tmdbId"]], on="movieId", how="left")

    if not tags.empty:
        top_movie_tags = (
            tags.assign(tag_lower=tags["tag_clean"].str.lower())
            .groupby(["movieId", "tag_lower"])["tag_clean"]
            .agg(count="count", label="first")
            .reset_index()
            .sort_values(["movieId", "count", "label"], ascending=[True, False, True])
        )
        tag_map = (
            top_movie_tags.groupby("movieId")["label"]
            .apply(lambda s: "|".join(s.head(6)))
            .to_dict()
        )
        movies["tags"] = movies["movieId"].map(tag_map).fillna("")
    else:
        movies["tags"] = ""

    merged_cols = ["movieId", "title", "genres", "year", "industry"] + genre_cols
    merged = ratings.merge(movies[merged_cols], on="movieId", how="inner")
    merged = merged.merge(links[["movieId", "imdbId"]], on="movieId", how="left")
    merged["year"] = merged["year"].astype(int)

    bollywood_movies_count = int((movies["industry"] == "Bollywood").sum())
    report = DatasetValidationReport(
        dataset_dir=str(folder),
        fingerprint=fingerprint,
        ratings_raw_rows=raw_count,
        ratings_valid_rows=valid_count,
        ratings_excluded_rows=excluded_count,
        duplicate_movies_removed=dup_movies_removed,
        missing_year_count=missing_year_count,
        movies_count=int(movies["movieId"].nunique()),
        bollywood_movies_count=bollywood_movies_count,
        bollywood_ratings_count=bollywood_ratings_count,
        users_count=int(ratings["userId"].nunique()),
        tags_rows=int(len(tags)),
        tags_available=tags_available,
    )
    logger.info(
        "Loaded dataset: ratings=%d (excluded=%d), movies=%d (bollywood=%d), tags=%d, fp=%s",
        valid_count,
        excluded_count,
        report.movies_count,
        bollywood_movies_count,
        report.tags_rows,
        fingerprint[:12],
    )
    return DatasetBundle(
        ratings=ratings,
        movies=movies,
        links=links,
        tags=tags,
        merged=merged,
        genre_names=genre_names,
        genre_cols=genre_cols,
        report=report,
    )


@lru_cache(maxsize=4)
def _cached_load(folder_str: str, bollywood_str: str, fingerprint: str) -> DatasetBundle:
    b_dir = Path(bollywood_str) if bollywood_str else None
    return _load_dataset_uncached(Path(folder_str), b_dir, fingerprint)


def load_dataset(
    download: bool = True,
    dataset_dir: Path | None = None,
    include_bollywood: bool | None = None,
) -> DatasetBundle:
    """Load, validate, and cache MovieLens + Bollywood tables keyed by directory + fingerprint."""
    folder = dataset_dir if dataset_dir is not None else (ensure_dataset() if download else DATASET_DIR)
    if not all((folder / name).exists() for name in REQUIRED_DATASET_FILES):
        raise DatasetSetupError(f"Dataset files not found in {folder}")

    if include_bollywood is None:
        use_bolly = dataset_dir is None and BOLLYWOOD_DIR.exists()
    else:
        use_bolly = include_bollywood and BOLLYWOOD_DIR.exists()

    b_dir = BOLLYWOOD_DIR.resolve() if use_bolly else None
    fingerprint = compute_dataset_fingerprint(folder, b_dir)
    return _cached_load(str(folder.resolve()), str(b_dir) if b_dir else "", fingerprint)
