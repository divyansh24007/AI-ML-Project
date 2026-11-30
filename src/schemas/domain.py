from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, Mapping, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class MovieRecord:
    """Validated movie metadata entry from MovieLens + Bollywood catalogue."""

    movie_id: int
    title: str
    year: int
    genres: tuple[str, ...]
    industry: str = "Global"
    imdb_id: str | None = None
    tmdb_id: int | None = None
    community_mean: float | None = None
    community_count: int = 0
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class PredictionResult:
    """Movie-level ML prediction across models with confidence, explanations, and neighbors."""

    movie_id: int
    title: str
    estimate: float
    model_name: str
    consensus_rating: float
    rating_scale: tuple[float, float] = (0.5, 5.0)
    is_fallback: bool = False
    fallback_reason: str | None = None
    confidence_label: str = "Moderate Support"
    verdict_tier: str = "Well-Received"
    predictions_by_model: Mapping[str, float] = field(default_factory=dict)
    model_explanations: Mapping[str, str] = field(default_factory=dict)
    similar_movies: tuple[tuple[MovieRecord, float, float], ...] = ()


@dataclass(frozen=True)
class DiscoveryItem:
    """Ranked movie returned by genre/industry/era discovery."""

    movie: MovieRecord
    score: float
    consensus_score: float
    model_name: str
    is_fallback: bool = False


@dataclass(frozen=True)
class ModelMetricRow:
    """Single evaluation metric record tied to a named split and run."""

    model_name: str
    split_kind: str
    seed: int
    sample_count: int
    mae: float
    rmse: float
    r2: float
    run_id: str
    supports_latent_similarity: bool = False


@dataclass(frozen=True)
class TrainingBundle:
    """Versioned metadata summary for a trained CineRate model bundle."""

    schema_version: int
    dataset_fingerprint: str
    created_at_utc: str
    split_kind: str
    seed: int
    metrics: tuple[ModelMetricRow, ...]
    model_artifacts: Mapping[str, object]
    config: Mapping[str, object]
    library_versions: Mapping[str, str]


@dataclass(frozen=True)
class ServiceResult(Generic[T]):
    """Discriminated service result separating domain errors from unexpected faults."""

    ok: bool
    value: T | None = None
    error_code: str | None = None
    user_message: str | None = None
    diagnostic_id: str | None = None

    @classmethod
    def success(cls, value: T) -> "ServiceResult[T]":
        return cls(ok=True, value=value)

    @classmethod
    def failure(
        cls,
        error_code: str,
        user_message: str,
        diagnostic_id: str | None = None,
    ) -> "ServiceResult[T]":
        return cls(
            ok=False,
            value=None,
            error_code=error_code,
            user_message=user_message,
            diagnostic_id=diagnostic_id,
        )
