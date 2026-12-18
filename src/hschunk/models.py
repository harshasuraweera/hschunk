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

    def to_dict(self) -> dict[str, Any]:
        """Serialize the chunk to a plain dictionary."""
        return {"text": self.text, "metadata": dict(self.metadata)}

    def to_langchain(self) -> Any:
        """Convert to a LangChain ``Document`` object."""
        from langchain_core.documents import Document

        return Document(page_content=self.text, metadata=dict(self.metadata))
