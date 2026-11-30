from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, Mapping, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class MovieRecord:
    """Validated movie metadata entry from the local MovieLens catalogue."""

    movie_id: int
    title: str
    year: int
    genres: tuple[str, ...]
    imdb_id: str | None = None
    tmdb_id: int | None = None
    community_mean: float | None = None
    community_count: int = 0
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class UserProfileSummary:
    """Descriptive historical summary for an anonymised MovieLens user ID."""

    user_id: int
    rating_count: int
    mean_rating: float | None
    genre_affinities: Mapping[str, float]
    top_genres: tuple[str, ...] = ()
    data_scope: str = "historical MovieLens ratings"


@dataclass(frozen=True)
class PredictionResult:
    """Single user-movie prediction with explicit provenance and optional actual rating."""

    user_id: int | None
    movie_id: int
    title: str
    estimate: float | None
    model_name: str
    rating_scale: tuple[float, float] = (0.5, 5.0)
    is_fallback: bool = False
    fallback_reason: str | None = None
    actual_rating: float | None = None
    actual_rating_source: str | None = None
    predictions_by_model: Mapping[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class RecommendationItem:
    """Ranked candidate movie produced by a user-specific recommendation model."""

    movie: MovieRecord
    score: float
    score_kind: str
    model_name: str
    is_fallback: bool = False
    fallback_reason: str | None = None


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
    supports_personalization: bool = False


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
