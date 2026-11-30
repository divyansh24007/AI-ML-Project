from __future__ import annotations

from pathlib import Path

from src.db.catalog_repo import format_imdb_id, resolve_movie_query, row_to_movie_record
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


def test_resolve_movie_query_title_id_tag_and_imdb(synthetic_dataset_dir: Path) -> None:
    ds = load_dataset(download=False, dataset_dir=synthetic_dataset_dir)

    by_imdb = resolve_movie_query("tt0133093", ds.movies, ds.links)
    assert list(by_imdb["movieId"]) == [2]

    by_id = resolve_movie_query("3", ds.movies, ds.links)
    assert list(by_id["movieId"]) == [3]

    by_tokens = resolve_movie_query("blade 1982", ds.movies, ds.links)
    assert list(by_tokens["movieId"]) == [6]

    by_tag = resolve_movie_query("cyberpunk", ds.movies, ds.links)
    assert list(by_tag["movieId"]) == [2]

    empty = resolve_movie_query("   ", ds.movies, ds.links)
    assert empty.empty


def test_row_to_movie_record_and_bollywood_catalog_integration(synthetic_dataset_dir: Path) -> None:
    assert format_imdb_id("114709") == "tt0114709"
    assert format_imdb_id("tt1187043") == "tt1187043"
    assert format_imdb_id(None) is None

    ds_synth = load_dataset(download=False, dataset_dir=synthetic_dataset_dir)
    row = ds_synth.movies[ds_synth.movies["movieId"] == 1].iloc[0]
    rec = row_to_movie_record(row)
    assert rec.movie_id == 1
    assert rec.imdb_id == "tt0114709"
    assert rec.industry == "Global"
    assert "Animation" in rec.genres

    # Verify full local dataset includes Bollywood, New Hollywood, and South Indian extensions cleanly
    ds_full = load_dataset(download=False)
    assert ds_full.report.bollywood_movies_count >= 25
    assert ds_full.report.hollywood_movies_count >= 20
    assert ds_full.report.south_movies_count >= 20
    assert ds_full.report.extension_ratings_count >= 3500

    for keyword, expected_ind in [
        ("bollywood", "Bollywood"),
        ("hollywood", "Hollywood"),
        ("south", "South Indian"),
    ]:
        hits = resolve_movie_query(keyword, ds_full.movies, ds_full.links, limit=15)
        assert not hits.empty
        assert (hits["industry"] == expected_ind).all()
