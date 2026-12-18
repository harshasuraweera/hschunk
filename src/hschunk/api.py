"""Module-level convenience functions that delegate to :class:`Chunker`."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any, BinaryIO

from hschunk.chunker import Chunker
from hschunk.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_OUTPUT,
    KeepSeparator,
    LengthUnit,
    OutputMode,
)
from hschunk.models import Chunk


def _default_chunker(**kwargs: Any) -> Chunker:
    return Chunker(**kwargs)


def chunk_text(
    text: str,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    separators: list[str] | None = None,
    keep_separator: KeepSeparator = True,
    strip_whitespace: bool = True,
    is_separator_regex: bool = False,
    length_function: Callable[[str], int] = len,
    length_unit: LengthUnit = "characters",
    tokenizer: str | None = None,
    language: str | None = None,
    preserve_structure: bool = True,
    metadata: Mapping[str, Any] | None = None,
    output: OutputMode = DEFAULT_OUTPUT,
) -> list[Any]:
    """
    Chunk raw text.

    The ``text`` argument is always treated as content, never as a file path.
    """
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=separators,
        keep_separator=keep_separator,
        strip_whitespace=strip_whitespace,
        is_separator_regex=is_separator_regex,
        length_function=length_function,
        length_unit=length_unit,
        tokenizer=tokenizer,
        language=language,
        preserve_structure=preserve_structure,
        metadata=metadata,
        output=output,
    ).text(text)


# Backward-compatible alias — prefer ``chunk_text``.
chunk = chunk_text


def chunk_texts(
    texts: Sequence[str],
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    output: OutputMode = DEFAULT_OUTPUT,
    **kwargs: Any,
) -> list[Any]:
    """
    Chunk multiple raw text strings.

    Results are concatenated in input order. Each source string gets its own
    ``text_index`` in chunk metadata.
    """
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        output=output,
        **kwargs,
    ).texts(texts)


def chunk_file(
    path: str | os.PathLike[str],
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    separators: list[str] | None = None,
    keep_separator: KeepSeparator = True,
    strip_whitespace: bool = True,
    is_separator_regex: bool = False,
    length_function: Callable[[str], int] = len,
    length_unit: LengthUnit = "characters",
    tokenizer: str | None = None,
    language: str | None = None,
    preserve_structure: bool = True,
    metadata: Mapping[str, Any] | None = None,
    output: OutputMode = DEFAULT_OUTPUT,
) -> list[Any]:
    """Extract and chunk a single document from a filesystem path."""
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=separators,
        keep_separator=keep_separator,
        strip_whitespace=strip_whitespace,
        is_separator_regex=is_separator_regex,
        length_function=length_function,
        length_unit=length_unit,
        tokenizer=tokenizer,
        language=language,
        preserve_structure=preserve_structure,
        metadata=metadata,
        output=output,
    ).file(path)


def chunk_files(
    paths: Sequence[str | os.PathLike[str]],
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    output: OutputMode = DEFAULT_OUTPUT,
    **kwargs: Any,
) -> list[Any]:
    """Extract and chunk multiple documents."""
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        output=output,
        **kwargs,
    ).files(paths)


def chunk_folder(
    path: str | os.PathLike[str],
    *,
    recursive: bool = False,
    extensions: Iterable[str] | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    output: OutputMode = DEFAULT_OUTPUT,
    **kwargs: Any,
) -> list[Any]:
    """Extract and chunk documents under a directory."""
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        output=output,
        **kwargs,
    ).folder(path, recursive=recursive, extensions=extensions)


def chunk_bytes(
    data: bytes,
    *,
    filename: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    output: OutputMode = DEFAULT_OUTPUT,
    **kwargs: Any,
) -> list[Any]:
    """Extract and chunk an in-memory document."""
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        output=output,
        **kwargs,
    ).bytes(data, filename=filename)


def chunk_stream(
    stream: BinaryIO,
    *,
    filename: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    output: OutputMode = DEFAULT_OUTPUT,
    **kwargs: Any,
) -> list[Any]:
    """
    Extract and chunk a binary file-like object such as ``BytesIO``.

    Example::

        from io import BytesIO
        from hschunk import chunk_stream

        chunks = chunk_stream(BytesIO(data), filename="report.pdf")
    """
    return _default_chunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        output=output,
        **kwargs,
    ).stream(stream, filename=filename)


def read_text(path: str | os.PathLike[str]) -> str:
    """Extract document text without chunking."""
    return _default_chunker().read_text(path)


# Re-export Chunk for type hints in consumer code.
__all__ = [
    "Chunk",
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
