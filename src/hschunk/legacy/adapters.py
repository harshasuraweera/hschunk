"""
Explicit conversion adapters for legacy binary Office formats.

HSChunk does **not** claim native DOC/XLS/PPT support. These formats are only
handled when a conversion callable is configured by the application, for
example wrapping LibreOffice headless conversion in a trusted environment.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from hschunk.exceptions import UnsupportedFormatError

LegacyConverter = Callable[[bytes, str], tuple[bytes, str]]
"""Convert legacy bytes + extension -> (modern_bytes, modern_extension)."""


@dataclass
class LegacyConversionAdapter:
    """Holds an optional user-supplied converter for DOC/XLS/PPT."""

    converter: LegacyConverter | None = None
    enabled_extensions: tuple[str, ...] = ("doc", "xls", "ppt")


_ADAPTER = LegacyConversionAdapter()


def configure_legacy_adapter(
    converter: LegacyConverter | None,
    *,
    enabled_extensions: tuple[str, ...] = ("doc", "xls", "ppt"),
) -> None:
    """
    Configure (or clear) the legacy conversion adapter.

    Example::

        def libreoffice_convert(data: bytes, ext: str) -> tuple[bytes, str]:
            # run soffice --headless --convert-to ... in a sandbox
            ...

        configure_legacy_adapter(libreoffice_convert)
    """
    global _ADAPTER
    _ADAPTER = LegacyConversionAdapter(
        converter=converter,
        enabled_extensions=tuple(e.lower().lstrip(".") for e in enabled_extensions),
    )


def convert_legacy(data: bytes, extension: str) -> tuple[bytes, str]:
    """Convert legacy bytes using the configured adapter, if any."""
    ext = extension.lower().lstrip(".")
    if _ADAPTER.converter is None or ext not in _ADAPTER.enabled_extensions:
        raise UnsupportedFormatError(
            f"Legacy format '.{ext}' is not supported natively. "
            "Configure an explicit conversion adapter via "
            "hschunk.legacy.configure_legacy_adapter(...)."
        )
    return _ADAPTER.converter(data, ext)


def is_legacy_extension(extension: str) -> bool:
    return extension.lower().lstrip(".") in {"doc", "xls", "ppt"}


def maybe_convert_legacy(data: bytes, filename: str) -> tuple[bytes, str]:
    """Return converted payload and updated filename when legacy conversion applies."""
    ext = Path(filename).suffix.lower().lstrip(".")
    if not is_legacy_extension(ext):
        return data, filename
    modern_bytes, modern_ext = convert_legacy(data, ext)
    stem = Path(filename).stem
    return modern_bytes, f"{stem}.{modern_ext.lstrip('.')}"
