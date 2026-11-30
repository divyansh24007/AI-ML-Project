from __future__ import annotations

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    movie_id: int = Field(..., ge=1)
    model_name: str | None = None


class MovieSummaryOut(BaseModel):
    movie_id: int
    title: str
    year: int
    genres: list[str]
    industry: str = "Global"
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


class SimilarMovieOut(BaseModel):
    movie: MovieSummaryOut
    similarity: float
    predicted_rating: float


class PredictionOut(BaseModel):
    movie: MovieSummaryOut
    selected_model: str
    estimate: float
    consensus_rating: float
    rating_scale: list[float]
    is_fallback: bool
    fallback_reason: str | None = None
    confidence_label: str
    verdict_tier: str
    predictions_by_model: dict[str, float]
    model_explanations: dict[str, str]
    similar_movies: list[SimilarMovieOut] = Field(default_factory=list)


class DiscoveryOut(BaseModel):
    model_name: str
    industry: str
    genre: str
    era: str
    count: int
    items: list[dict]
