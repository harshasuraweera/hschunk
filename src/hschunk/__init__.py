"""HSChunk — universal document and text chunking for RAG and LLM apps."""

from __future__ import annotations

from hschunk.api import (
    chunk,
    chunk_bytes,
    chunk_file,
    chunk_files,
    chunk_folder,
    chunk_stream,
    chunk_text,
    chunk_texts,
    read_text,
)
from hschunk.chunker import Chunker
from hschunk.exceptions import (
    HSChunkError,
    ReaderError,
    UnsupportedFormatError,
    ValidationError,
)
from hschunk.models import Chunk, ExtractedDocument

__all__ = [
    "Chunk",
    "Chunker",
    "ExtractedDocument",
    "HSChunkError",
    "ReaderError",
    "UnsupportedFormatError",
    "ValidationError",
    "chunk",
    "chunk_bytes",
    "chunk_file",
    "chunk_files",
    "chunk_folder",
    "chunk_stream",
    "chunk_text",
    "chunk_texts",
    "read_text",
]

__version__ = "0.1.1"
__author__ = "harshasuraweera"
__author_email__ = "hi@harshasuraweera.com"
__organization__ = "HSWorks"
