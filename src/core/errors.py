from __future__ import annotations


class CineRateError(RuntimeError):
    """Base error for recoverable CineRate domain and infrastructure failures."""

    def __init__(self, message: str, error_code: str = "CINERATE_ERROR") -> None:
        super().__init__(message)
        self.error_code = error_code


class DatasetSetupError(CineRateError):
    """Raised when the MovieLens dataset is unavailable, malformed, or incomplete."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="DATASET_SETUP_ERROR")


class BundleIncompatibleError(CineRateError):
    """Raised when a saved model bundle is missing, corrupt, or schema-mismatched."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="BUNDLE_INCOMPATIBLE")


class ValidationError(CineRateError):
    """Raised when caller inputs violate domain boundaries."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="VALIDATION_ERROR")
