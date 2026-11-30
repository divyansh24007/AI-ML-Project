from __future__ import annotations

import pandas as pd

from src.schemas.domain import MovieRecord, ServiceResult, UserProfileSummary


def format_imdb_id(raw_imdb: object) -> str | None:
    """Normalize numeric MovieLens imdbId into canonical tt0000000 format."""
    if raw_imdb is None or pd.isna(raw_imdb):
        return None
    text = str(raw_imdb).strip()
    if not text or text in {"0", "nan", "None"}:
        return None
    if text.lower().startswith("tt") and text[2:].isdigit():
        return f"tt{int(text[2:]):07d}"
    try:
        num = int(float(text))
        return f"tt{num:07d}" if num > 0 else None
    except ValueError:
        return None


def row_to_movie_record(row: pd.Series | dict) -> MovieRecord:
    """Convert a DataFrame row or mapping into a typed MovieRecord."""
    raw_genres = str(row.get("genres", "") or "")
    genres = tuple(g for g in raw_genres.split("|") if g and g != "(no genres listed)")
    raw_tags = str(row.get("tags", "") or "")
    tags = tuple(t for t in raw_tags.split("|") if t)
    raw_tmdb = row.get("tmdbId")
    tmdb_id = int(float(raw_tmdb)) if raw_tmdb is not None and pd.notna(raw_tmdb) else None
    raw_mean = row.get("movie_mean")
    mean_val = float(raw_mean) if raw_mean is not None and pd.notna(raw_mean) else None
    return MovieRecord(
        movie_id=int(row["movieId"]),
        title=str(row["title"]),
        year=int(row.get("year", 0) or 0),
        genres=genres,
        imdb_id=format_imdb_id(row.get("imdbId")),
        tmdb_id=tmdb_id,
        community_mean=mean_val,
        community_count=int(row.get("movie_count", 0) or 0),
        tags=tags,
    )


def resolve_movie_query(
    query: str,
    movies: pd.DataFrame,
    links: pd.DataFrame,
    limit: int = 30,
) -> pd.DataFrame:
    """Search the local MovieLens catalogue by title, MovieLens ID, or linked IMDb ID."""
    text = str(query or "").strip()
    if not text:
        return movies.iloc[0:0].copy()

    if text.lower().startswith("tt") and text[2:].isdigit():
        imdb_number = int(text[2:])
        ids = links.loc[pd.to_numeric(links["imdbId"], errors="coerce") == imdb_number, "movieId"]
        return movies[movies["movieId"].isin(ids)].head(limit).copy()

    if text.isdigit():
        movie_id = int(text)
        exact_id = movies[movies["movieId"] == movie_id]
        if not exact_id.empty:
            return exact_id.head(limit).copy()

    # Exact substring match first; fallback to all whitespace tokens matching title.
    titles_lower = movies["title"].astype(str).str.lower()
    query_lower = text.lower()
    substr_mask = titles_lower.str.contains(query_lower, regex=False, na=False)
    found = movies[substr_mask].copy()
    if found.empty:
        tokens = [tok for tok in query_lower.split() if tok]
        if tokens:
            token_mask = pd.Series(True, index=movies.index)
            for tok in tokens:
                token_mask &= titles_lower.str.contains(tok, regex=False, na=False)
            found = movies[token_mask].copy()

    if not found.empty:
        found = found.assign(
            _exact=(found["title"].astype(str).str.lower() == query_lower).astype(int),
            _prefix=found["title"].astype(str).str.lower().str.startswith(query_lower).astype(int),
        ).sort_values(
            ["_exact", "_prefix", "movie_count", "movie_mean", "movieId"],
            ascending=[False, False, False, False, True],
        ).drop(columns=["_exact", "_prefix"])
    return found.head(limit)


def get_user_actual_rating(
    user_id: int,
    movie_id: int,
    ratings: pd.DataFrame,
) -> tuple[float | None, int | None]:
    """Return (rating, timestamp) if user_id has an observed historical rating for movie_id."""
    match = ratings[(ratings["userId"] == int(user_id)) & (ratings["movieId"] == int(movie_id))]
    if match.empty:
        return None, None
    row = match.iloc[-1]
    ts = int(row["timestamp"]) if "timestamp" in row and pd.notna(row["timestamp"]) else None
    return float(row["rating"]), ts


def get_user_profile_summary(
    user_id: int,
    ratings: pd.DataFrame,
    movies: pd.DataFrame,
) -> ServiceResult[UserProfileSummary]:
    """Compute a descriptive historical summary for a valid MovieLens user ID."""
    user_rows = ratings[ratings["userId"] == int(user_id)]
    if user_rows.empty:
        return ServiceResult.failure(
            "UNKNOWN_USER_ID",
            f"User ID {user_id} was not found in the loaded MovieLens ratings table.",
        )

    joined = user_rows.merge(movies[["movieId", "genres"]], on="movieId", how="left")
    exploded = joined.assign(genre=joined["genres"].fillna("").str.split("|")).explode("genre")
    exploded = exploded[(exploded["genre"] != "") & (exploded["genre"] != "(no genres listed)")]
    genre_stats = (
        exploded.groupby("genre")["rating"]
        .agg(mean="mean", count="count")
        .sort_values(["count", "mean"], ascending=[False, False])
    )
    genre_affinities = {str(g): round(float(r["mean"]), 3) for g, r in genre_stats.head(6).iterrows()}
    top_genres = tuple(str(g) for g in genre_stats.head(3).index)
    return ServiceResult.success(
        UserProfileSummary(
            user_id=int(user_id),
            rating_count=int(len(user_rows)),
            mean_rating=float(user_rows["rating"].mean()),
            genre_affinities=genre_affinities,
            top_genres=top_genres,
            data_scope="historical MovieLens ratings",
        )
    )
