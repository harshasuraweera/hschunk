"""Configuration validation for the recursive chunking engine."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any, Literal

from hschunk.exceptions import ValidationError

LengthUnit = Literal["characters", "tokens"]
OutputMode = Literal["text", "chunks", "documents", "dicts"]
KeepSeparator = bool | Literal["start", "end"]

DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_SEPARATORS: list[str] = ["\n\n", "\n", " ", ""]
DEFAULT_OUTPUT: OutputMode = "text"


@dataclass(frozen=True, slots=True)
class ChunkConfig:
    """Validated configuration for :class:`~hschunk.chunker.Chunker`."""

    chunk_size: int = DEFAULT_CHUNK_SIZE
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP
    separators: list[str] | None = None
    keep_separator: KeepSeparator = True
    strip_whitespace: bool = True
    is_separator_regex: bool = False
    length_function: Callable[[str], int] = len
    length_unit: LengthUnit = "characters"
    tokenizer: str | None = None
    language: str | None = None
    preserve_structure: bool = True
    metadata: Mapping[str, Any] = field(default_factory=dict)
    encoding_name: str = "cl100k_base"

    def __post_init__(self) -> None:
        validate_chunk_config(self)

    def with_overrides(self, **overrides: Any) -> ChunkConfig:
        """Return a new config with selected fields replaced."""
        cleaned = {k: v for k, v in overrides.items() if v is not None or k in overrides}
        # Only apply keys that exist on ChunkConfig
        allowed = {f.name for f in self.__dataclass_fields__.values()}
        payload = {k: v for k, v in cleaned.items() if k in allowed}
        return replace(self, **payload)


def validate_chunk_config(config: ChunkConfig) -> None:
    """Validate chunking configuration values."""
    if not isinstance(config.chunk_size, int) or isinstance(config.chunk_size, bool):
        raise ValidationError("chunk_size must be an integer")
    if config.chunk_size <= 0:
        raise ValidationError("chunk_size must be a positive integer")

    if not isinstance(config.chunk_overlap, int) or isinstance(config.chunk_overlap, bool):
        raise ValidationError("chunk_overlap must be an integer")
    if config.chunk_overlap < 0:
        raise ValidationError("chunk_overlap must be >= 0")
    if config.chunk_overlap >= config.chunk_size:
        raise ValidationError("chunk_overlap must be smaller than chunk_size")

    if config.separators is not None:
        if not isinstance(config.separators, Sequence) or isinstance(config.separators, (str, bytes)):
            raise ValidationError("separators must be a sequence of strings")
        if not all(isinstance(item, str) for item in config.separators):
            raise ValidationError("each separator must be a string")

    if config.keep_separator not in (True, False, "start", "end"):
        raise ValidationError("keep_separator must be bool, 'start', or 'end'")

    if not callable(config.length_function):
        raise ValidationError("length_function must be callable")

    if config.length_unit not in ("characters", "tokens"):
        raise ValidationError("length_unit must be 'characters' or 'tokens'")

    if config.length_unit == "tokens" and config.tokenizer is None and config.length_function is len:
        # tokenizer may be resolved later; allow explicit length_function override
        pass

    if config.tokenizer is not None and not isinstance(config.tokenizer, str):
        raise ValidationError("tokenizer must be a string name when provided")

    if config.language is not None and not isinstance(config.language, str):
        raise ValidationError("language must be a string when provided")

    if not isinstance(config.preserve_structure, bool):
        raise ValidationError("preserve_structure must be a boolean")

    if not isinstance(config.metadata, Mapping):
        raise ValidationError("metadata must be a mapping")

    if not isinstance(config.encoding_name, str) or not config.encoding_name:
        raise ValidationError("encoding_name must be a non-empty string")


def validate_output_mode(output: str) -> OutputMode:
    """Validate and normalize an output mode string."""
    if output not in ("text", "chunks", "documents", "dicts"):
        raise ValidationError(
            "output must be one of: 'text', 'chunks', 'documents', 'dicts'"
        )
    return output  # type: ignore[return-value]
