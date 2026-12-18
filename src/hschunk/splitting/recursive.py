"""Recursive character splitting via LangChain's official implementation."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from hschunk.config import DEFAULT_SEPARATORS, ChunkConfig
from hschunk.exceptions import DependencyError, ValidationError
from hschunk.splitting.languages import get_language_separators, langchain_language


def _tiktoken_length(encoding_name: str) -> Callable[[str], int]:
    try:
        import tiktoken
    except ImportError as exc:  # pragma: no cover - optional extra
        raise DependencyError(
            "Token-aware chunking requires the 'tokens' extra: "
            "pip install 'hschunk[tokens]'"
        ) from exc

    encoding = tiktoken.get_encoding(encoding_name)

    def _len(text: str) -> int:
        return len(encoding.encode(text))

    return _len


def resolve_length_function(config: ChunkConfig) -> Callable[[str], int]:
    """Resolve the length function from config / tokenizer settings."""
    if config.length_unit == "tokens":
        if config.length_function is not len:
            return config.length_function
        encoding = config.tokenizer or config.encoding_name
        return _tiktoken_length(encoding)
    return config.length_function


def build_splitter(config: ChunkConfig) -> RecursiveCharacterTextSplitter:
    """Build an official LangChain ``RecursiveCharacterTextSplitter``."""
    length_fn = resolve_length_function(config)
    separators = config.separators

    lang = langchain_language(config.language)
    if lang is not None and separators is None:
        # Prefer LangChain's from_language for supported programming languages.
        try:
            return RecursiveCharacterTextSplitter.from_language(
                language=lang,
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap,
                keep_separator=config.keep_separator,
                is_separator_regex=config.is_separator_regex,
                length_function=length_fn,
                strip_whitespace=config.strip_whitespace,
            )
        except TypeError:
            # Older signatures may not accept every kwarg.
            return RecursiveCharacterTextSplitter.from_language(
                language=lang,
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap,
                length_function=length_fn,
            )

    if separators is None:
        language_seps = get_language_separators(config.language)
        separators = language_seps if language_seps is not None else list(DEFAULT_SEPARATORS)

    try:
        return RecursiveCharacterTextSplitter(
            separators=list(separators),
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            keep_separator=config.keep_separator,
            is_separator_regex=config.is_separator_regex,
            length_function=length_fn,
            strip_whitespace=config.strip_whitespace,
        )
    except TypeError as exc:
        raise ValidationError(f"Invalid splitter configuration: {exc}") from exc


def split_text(text: str, config: ChunkConfig) -> list[str]:
    """Split ``text`` into deterministic chunks using the configured splitter."""
    if not isinstance(text, str):
        raise ValidationError("text must be a string")
    if text == "":
        return []
    splitter = build_splitter(config)
    return splitter.split_text(text)


def split_to_documents(
    texts: list[str],
    metadatas: list[dict[str, Any]] | None,
    config: ChunkConfig,
) -> list[Any]:
    """Split texts into LangChain ``Document`` objects."""
    splitter = build_splitter(config)
    return splitter.create_documents(texts, metadatas=metadatas)
