"""Reader registration and format dispatch."""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

from hschunk.exceptions import ReaderError, UnsupportedFormatError
from hschunk.models import ExtractedDocument
from hschunk.readers.base import BaseReader

_REGISTRY: dict[str, BaseReader] = {}


def register_reader(reader: BaseReader, *, overwrite: bool = False) -> BaseReader:
    """Register a reader for each of its declared extensions."""
    for ext in reader.extensions:
        key = ext.lower().lstrip(".")
        if key in _REGISTRY and not overwrite:
            continue
        _REGISTRY[key] = reader
    return reader


def get_reader(extension: str) -> BaseReader:
    """Return the reader for an extension (with or without a leading dot)."""
    key = extension.lower().lstrip(".")
    if key not in _REGISTRY:
        raise UnsupportedFormatError(
            f"No reader registered for '.{key}'. "
            f"Supported extensions: {', '.join(list_extensions())}"
        )
    return _REGISTRY[key]


def list_extensions() -> list[str]:
    """Return sorted registered extensions."""
    return sorted(_REGISTRY.keys())


def extension_from_filename(filename: str | None) -> str:
    """Extract a lowercase extension from a filename."""
    if not filename:
        raise UnsupportedFormatError("filename is required to detect document format")
    suffix = Path(filename).suffix.lower().lstrip(".")
    if not suffix:
        raise UnsupportedFormatError(
            f"Unable to detect format from filename without extension: {filename}"
        )
    return suffix


def read_document(
    data: bytes,
    *,
    filename: str,
    extra_metadata: dict[str, object] | None = None,
) -> ExtractedDocument:
    """Dispatch bytes to the appropriate reader and return an extracted document."""
    if not isinstance(data, (bytes, bytearray)):
        raise ReaderError("document data must be bytes")
    ext = extension_from_filename(filename)
    reader = get_reader(ext)
    reader.ensure_dependencies()
    try:
        result = reader.extract(bytes(data), filename=filename)
    except UnsupportedFormatError:
        raise
    except Exception as exc:
        raise ReaderError(f"Failed to read '{filename}': {exc}") from exc

    metadata: dict[str, object] = {
        "source": filename,
        "filename": Path(filename).name,
        "extension": ext,
        "reader": reader.name,
        **result.metadata,
    }
    if extra_metadata:
        metadata.update(extra_metadata)
    return ExtractedDocument(text=result.text, metadata=metadata)


def read_stream(
    stream: BinaryIO,
    *,
    filename: str,
    extra_metadata: dict[str, object] | None = None,
) -> ExtractedDocument:
    """Read a binary file-like object."""
    data = stream.read()
    if not isinstance(data, (bytes, bytearray)):
        raise ReaderError("stream must yield bytes")
    return read_document(bytes(data), filename=filename, extra_metadata=extra_metadata)
