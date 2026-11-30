from __future__ import annotations

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    user_id: int = Field(..., ge=1)
    movie_id: int = Field(..., ge=1)
    model_name: str | None = None


class MovieSummaryOut(BaseModel):
    movie_id: int
    title: str
    year: int
    genres: list[str]
    imdb_id: str | None = None
    tmdb_id: int | None = None
    community_mean: float | None = None
    community_count: int = 0
    tags: list[str] = Field(default_factory=list)


class PosterCardOut(BaseModel):
    slot: int
    sheet: str
    box: list[int]
    spine_color: str
    movie: MovieSummaryOut
    predicted_rating: float | None = None
    actual_rating: float | None = None


class UserProfileOut(BaseModel):
    user_id: int
    rating_count: int
    mean_rating: float | None
    top_genres: list[str]
    genre_affinities: dict[str, float]
    data_scope: str
    recent_ratings: list[dict] = Field(default_factory=list)


class PredictionOut(BaseModel):
    user_id: int
    movie: MovieSummaryOut
    selected_model: str
    estimate: float
    rating_scale: list[float]
    is_fallback: bool
    fallback_reason: str | None = None
    actual_rating: float | None = None
    actual_rating_source: str | None = None
    predictions_by_model: dict[str, float]


class RecommendationOut(BaseModel):
    user_id: int
    model_name: str
    is_fallback: bool
    fallback_reason: str | None = None
    total_candidates: int
    items: list[dict]
