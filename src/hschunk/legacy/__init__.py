"""Optional adapters for legacy DOC / XLS / PPT formats."""

from hschunk.legacy.adapters import (
    LegacyConversionAdapter,
    configure_legacy_adapter,
    convert_legacy,
)

__all__ = [
    "LegacyConversionAdapter",
    "configure_legacy_adapter",
    "convert_legacy",
]
