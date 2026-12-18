"""Base reader protocol and helpers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, BinaryIO, ClassVar

from hschunk.exceptions import DependencyError, ReaderError
from hschunk.models import ExtractedDocument


@dataclass(slots=True)
class ReaderResult:
    """Raw extraction result from a format reader."""

    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_document(self) -> ExtractedDocument:
        return ExtractedDocument(text=self.text, metadata=dict(self.metadata))


class BaseReader(ABC):
    """Abstract document reader."""

    extensions: ClassVar[tuple[str, ...]] = ()
    name: ClassVar[str] = "base"
    requires: ClassVar[tuple[str, ...]] = ()

    @abstractmethod
    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        """Extract text and metadata from raw file bytes."""

    def extract_path(self, path: str, data: bytes) -> ReaderResult:
        """Extract from a filesystem path (default: delegate to ``extract``)."""
        return self.extract(data, filename=path)

    def extract_stream(
        self, stream: BinaryIO, *, filename: str | None = None
    ) -> ReaderResult:
        """Extract from a binary file-like object."""
        data = stream.read()
        if not isinstance(data, (bytes, bytearray)):
            raise ReaderError("Stream must yield bytes")
        return self.extract(bytes(data), filename=filename)

    def ensure_dependencies(self) -> None:
        """Raise ``DependencyError`` if optional packages are missing."""
        missing: list[str] = []
        for module_name in self.requires:
            try:
                __import__(module_name)
            except ImportError:
                missing.append(module_name)
        if missing:
            extras = ", ".join(missing)
            hint = "pip install -U hschunk"
            if self.name.startswith("ocr") or "ocr" in self.name:
                hint = "pip install 'hschunk[ocr]'"
            raise DependencyError(
                f"Reader '{self.name}' requires missing packages: {extras}. "
                f"Install with: {hint}"
            )


def decode_text(data: bytes, *, filename: str | None = None) -> str:
    """Decode bytes as text with a small encoding fallback chain."""
    for encoding in ("utf-8", "utf-8-sig", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    label = filename or "input"
    raise ReaderError(f"Unable to decode text content from {label}")
