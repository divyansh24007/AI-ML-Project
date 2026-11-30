from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.db.catalog_repo import (
    get_user_actual_rating,
    get_user_profile_summary,
    resolve_movie_query,
)
from src.db.dataset_loader import compute_dataset_fingerprint, extract_year, load_dataset


def test_dataset_validation_excludes_out_of_range_and_tracks_counts(synthetic_dataset_dir: Path) -> None:
    ds = load_dataset(download=False, dataset_dir=synthetic_dataset_dir)
    assert ds.report.ratings_raw_rows == 50
    assert ds.report.ratings_valid_rows == 48
    assert ds.report.ratings_excluded_rows == 2
    assert ds.report.missing_year_count == 1
    assert ds.report.tags_rows == 3
    assert ds.report.tags_available is True
    assert ds.ratings["rating"].between(0.5, 5.0).all()


def test_fingerprint_changes_when_dataset_changes(synthetic_dataset_dir: Path) -> None:
    fp1 = compute_dataset_fingerprint(synthetic_dataset_dir)
    tags_path = synthetic_dataset_dir / "tags.csv"
    tags_path.write_text(tags_path.read_text(encoding="utf-8") + "1,3,mindbending,1000400\n", encoding="utf-8")
    fp2 = compute_dataset_fingerprint(synthetic_dataset_dir)
    assert fp1 != fp2


def test_extract_year_handles_missing_and_valid_titles() -> None:
    assert extract_year("Toy Story (1995)") == 1995
    assert extract_year("Untitled Mystery") == 0


def test_resolve_movie_query_title_id_and_imdb(synthetic_dataset_dir: Path) -> None:
    ds = load_dataset(download=False, dataset_dir=synthetic_dataset_dir)

    by_imdb = resolve_movie_query("tt0133093", ds.movies, ds.links)
    assert list(by_imdb["movieId"]) == [2]

    by_id = resolve_movie_query("3", ds.movies, ds.links)
    assert list(by_id["movieId"]) == [3]

    by_tokens = resolve_movie_query("blade 1982", ds.movies, ds.links)
    assert list(by_tokens["movieId"]) == [6]

    empty = resolve_movie_query("   ", ds.movies, ds.links)
    assert empty.empty


def test_user_profile_summary_and_actual_rating(synthetic_dataset_dir: Path) -> None:
    ds = load_dataset(download=False, dataset_dir=synthetic_dataset_dir)

    ok_res = get_user_profile_summary(1, ds.ratings, ds.movies)
    assert ok_res.ok and ok_res.value is not None
    assert ok_res.value.rating_count == 6
    assert "Sci-Fi" in ok_res.value.genre_affinities

    bad_res = get_user_profile_summary(9999, ds.ratings, ds.movies)
    assert not bad_res.ok
    assert bad_res.error_code == "UNKNOWN_USER_ID"

    actual, ts = get_user_actual_rating(1, 2, ds.ratings)
    assert actual == 5.0
    assert ts is not None
