"""Reusable Chunker that owns validated configuration."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any, BinaryIO, Literal, overload

from hschunk.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_OUTPUT,
    ChunkConfig,
    KeepSeparator,
    LengthUnit,
    OutputMode,
    validate_output_mode,
)
from hschunk.exceptions import ValidationError
from hschunk.legacy.adapters import maybe_convert_legacy
from hschunk.models import Chunk, ExtractedDocument
from hschunk.readers.registry import read_document, read_stream
from hschunk.security.paths import ensure_safe_path, read_bytes_capped
from hschunk.splitting.languages import language_from_extension
from hschunk.splitting.recursive import split_text

DEFAULT_EXTENSIONS = (
    "pdf",
    "docx",
    "txt",
    "md",
    "markdown",
    "rtf",
    "odt",
    "epub",
    "pptx",
    "odp",
    "xlsx",
    "xlsm",
    "csv",
    "tsv",
    "ods",
    "html",
    "htm",
    "xml",
    "json",
    "jsonl",
    "ndjson",
    "yaml",
    "yml",
    "toml",
    "py",
    "java",
    "js",
    "ts",
    "jsx",
    "tsx",
    "c",
    "cpp",
    "h",
    "hpp",
    "cs",
    "go",
    "rs",
    "php",
    "kt",
    "sql",
    "sh",
    "bash",
    "log",
    "cfg",
    "conf",
    "ini",
    "png",
    "jpg",
    "jpeg",
    "tiff",
    "tif",
    "bmp",
    "webp",
)


class Chunker:
    """Configurable document/text chunker with a minimal method surface."""

    def __init__(
        self,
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
        encoding_name: str = "cl100k_base",
        output: OutputMode = DEFAULT_OUTPUT,
    ) -> None:
        self._config = ChunkConfig(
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
            metadata=dict(metadata or {}),
            encoding_name=encoding_name,
        )
        self._output = validate_output_mode(output)

    @property
    def config(self) -> ChunkConfig:
        return self._config

    def _merged_config(self, **overrides: Any) -> ChunkConfig:
        # Filter Nones that mean "use default from instance"
        cleaned = {k: v for k, v in overrides.items() if v is not None}
        if not cleaned:
            return self._config
        return self._config.with_overrides(**cleaned)

    def _format(
        self,
        chunks: list[Chunk],
        output: OutputMode | None,
    ) -> list[Any]:
        mode = validate_output_mode(output or self._output)
        if mode == "chunks":
            return chunks
        if mode == "text":
            return [c.text for c in chunks]
        if mode == "dicts":
            return [c.to_dict() for c in chunks]
        if mode == "documents":
            return [c.to_langchain() for c in chunks]
        raise ValidationError(f"Unsupported output mode: {mode}")

    def _build_chunks(
        self,
        document: ExtractedDocument,
        config: ChunkConfig,
    ) -> list[Chunk]:
        # Auto language from source code extension when not set.
        effective = config
        if effective.language is None and effective.preserve_structure:
            ext = str(document.metadata.get("extension") or "")
            inferred = language_from_extension(ext)
            if inferred:
                effective = effective.with_overrides(language=inferred)
            elif document.metadata.get("language"):
                effective = effective.with_overrides(
                    language=str(document.metadata["language"])
                )

        parts = split_text(document.text, effective)
        base_meta = {
            **dict(document.metadata),
            **dict(effective.metadata),
            "chunk_size": effective.chunk_size,
            "chunk_overlap": effective.chunk_overlap,
            "length_unit": effective.length_unit,
        }
        chunks: list[Chunk] = []
        for index, part in enumerate(parts):
            meta = {
                **base_meta,
                "chunk_index": index,
                "chunk_count": len(parts),
            }
            chunks.append(Chunk(text=part, metadata=meta))
        return chunks

    @overload
    def text(
        self,
        value: str,
        *,
        output: Literal["text"] = "text",
        **overrides: Any,
    ) -> list[str]: ...

    @overload
    def text(self, value: str, *, output: OutputMode, **overrides: Any) -> list[Any]: ...

    def text(
        self,
        value: str,
        *,
        output: OutputMode | None = None,
        metadata: Mapping[str, Any] | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk raw text. ``value`` is never treated as a filesystem path."""
        if not isinstance(value, str):
            raise ValidationError("chunk_text()/Chunker.text() requires a string")
        config = self._merged_config(**overrides)
        doc_meta = {"source": "text", "reader": "raw", **dict(config.metadata)}
        if metadata:
            doc_meta.update(metadata)
        document = ExtractedDocument(text=value, metadata=doc_meta)
        return self._format(self._build_chunks(document, config), output)

    def texts(
        self,
        values: Sequence[str],
        *,
        output: OutputMode | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk multiple raw text strings, concatenating results in order."""
        if not isinstance(values, Sequence) or isinstance(values, (str, bytes)):
            raise ValidationError("texts must be a sequence of strings")
        results: list[Any] = []
        for index, value in enumerate(values):
            if not isinstance(value, str):
                raise ValidationError(f"texts[{index}] must be a string")
            kwargs: dict[str, Any] = {
                "metadata": {"text_index": index, "text_count": len(values)},
                **overrides,
            }
            if output is not None:
                kwargs["output"] = output
            results.extend(self.text(value, **kwargs))
        return results

    def file(
        self,
        path: str | os.PathLike[str],
        *,
        output: OutputMode | None = None,
        metadata: Mapping[str, Any] | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Extract text from a file and chunk it."""
        resolved = ensure_safe_path(path)
        data = read_bytes_capped(resolved)
        data, filename = maybe_convert_legacy(data, str(resolved))
        document = read_document(
            data,
            filename=filename,
            extra_metadata=dict(metadata or {}),
        )
        config = self._merged_config(**overrides)
        return self._format(self._build_chunks(document, config), output)

    def files(
        self,
        paths: Sequence[str | os.PathLike[str]],
        *,
        output: OutputMode | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk multiple files, concatenating results in input order."""
        results: list[Any] = []
        for path in paths:
            results.extend(self.file(path, output=output, **overrides))
        return results

    def folder(
        self,
        path: str | os.PathLike[str],
        *,
        recursive: bool = False,
        extensions: Iterable[str] | None = None,
        output: OutputMode | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk all supported documents under a directory."""
        root = ensure_safe_path(path, must_be_file=False)
        if not root.is_dir():
            raise ValidationError(f"Not a directory: {root}")

        allowed = {
            e.lower().lstrip(".")
            for e in (extensions if extensions is not None else DEFAULT_EXTENSIONS)
        }
        pattern = "**/*" if recursive else "*"
        files = sorted(
            p
            for p in root.glob(pattern)
            if p.is_file() and p.suffix.lower().lstrip(".") in allowed
        )
        return self.files(files, output=output, **overrides)

    def bytes(
        self,
        data: bytes,
        *,
        filename: str,
        output: OutputMode | None = None,
        metadata: Mapping[str, Any] | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk an in-memory document given raw bytes and a filename."""
        if not isinstance(data, (bytes, bytearray)):
            raise ValidationError("data must be bytes")
        if not filename:
            raise ValidationError("filename is required for format detection")
        payload, name = maybe_convert_legacy(bytes(data), filename)
        document = read_document(
            payload,
            filename=name,
            extra_metadata=dict(metadata or {}),
        )
        config = self._merged_config(**overrides)
        return self._format(self._build_chunks(document, config), output)

    def stream(
        self,
        stream: BinaryIO,
        *,
        filename: str,
        output: OutputMode | None = None,
        metadata: Mapping[str, Any] | None = None,
        **overrides: Any,
    ) -> list[Any]:
        """Chunk a binary file-like object (e.g. ``BytesIO``)."""
        if not filename:
            raise ValidationError("filename is required for format detection")
        document = read_stream(
            stream,
            filename=filename,
            extra_metadata=dict(metadata or {}),
        )
        # Legacy conversion for streams: re-read via bytes path.
        ext = Path(filename).suffix.lower().lstrip(".")
        if ext in {"doc", "xls", "ppt"}:
            stream.seek(0)
            data = stream.read()
            return self.bytes(
                data,
                filename=filename,
                output=output,
                metadata=metadata,
                **overrides,
            )
        config = self._merged_config(**overrides)
        return self._format(self._build_chunks(document, config), output)

    def read_text(self, path: str | os.PathLike[str]) -> str:
        """Extract text from a document without chunking."""
        resolved = ensure_safe_path(path)
        data = read_bytes_capped(resolved)
        data, filename = maybe_convert_legacy(data, str(resolved))
        document = read_document(data, filename=filename)
        return document.text
