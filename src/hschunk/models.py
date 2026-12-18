"""Core data models for extracted documents and chunks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class ExtractedDocument:
    """Text extracted from a document before chunking."""

    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.text, str):
            raise TypeError("ExtractedDocument.text must be a string")
        if not isinstance(self.metadata, dict):
            raise TypeError("ExtractedDocument.metadata must be a dict")


@dataclass(frozen=True, slots=True)
class Chunk:
    """A single text chunk with provenance metadata."""

    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.text, str):
            raise TypeError("Chunk.text must be a string")
        if not isinstance(self.metadata, dict):
            raise TypeError("Chunk.metadata must be a dict")

    @property
    def page_content(self) -> str:
        """LangChain Document-compatible alias for ``text``."""
        return self.text

    def __str__(self) -> str:
        """Return the chunk text (for display / logging)."""
        return self.text

    def __len__(self) -> int:
        return len(self.text)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the chunk to a plain dictionary."""
        return {"text": self.text, "metadata": dict(self.metadata)}

    def to_langchain(self) -> Any:
        """Convert to a LangChain ``Document`` object."""
        from langchain_core.documents import Document

        return Document(page_content=self.text, metadata=dict(self.metadata))


def as_texts(chunks: list[Chunk] | list[str]) -> list[str]:
    """Normalize chunk results to plain strings for vector DB APIs."""
    texts: list[str] = []
    for item in chunks:
        if isinstance(item, Chunk):
            texts.append(item.text)
        elif isinstance(item, str):
            texts.append(item)
        else:
            raise TypeError(f"Expected Chunk or str, got {type(item)!r}")
    return texts


def as_metadatas(chunks: list[Chunk]) -> list[dict[str, Any]]:
    """Extract metadata dicts from ``Chunk`` results (for citations)."""
    return [dict(chunk.metadata) for chunk in chunks]
