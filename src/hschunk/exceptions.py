"""Public exception hierarchy for HSChunk."""

from __future__ import annotations


class HSChunkError(Exception):
    """Base exception for all HSChunk errors."""


class ValidationError(HSChunkError, ValueError):
    """Raised when configuration or input values are invalid."""


class UnsupportedFormatError(HSChunkError):
    """Raised when a file format has no registered reader."""


class ReaderError(HSChunkError):
    """Raised when a document cannot be read or parsed."""


class DependencyError(HSChunkError):
    """Raised when an optional dependency required for a format is missing."""


class SecurityError(HSChunkError):
    """Raised when a path or input fails security checks."""


class OCRError(HSChunkError):
    """Raised when OCR extraction fails or is unavailable."""
