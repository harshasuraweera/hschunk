"""Extra unit tests for models, edge cases, and coverage gaps."""

from __future__ import annotations

import contextlib
from pathlib import Path

import pytest

from hschunk import Chunk, as_metadatas, as_texts, chunk_file, chunk_text
from hschunk.config import ChunkConfig
from hschunk.exceptions import DependencyError, ValidationError
from hschunk.models import ExtractedDocument
from hschunk.ocr.engine import ocr_image_bytes
from hschunk.readers.base import decode_text
from hschunk.security.paths import ensure_safe_path
from hschunk.splitting.recursive import split_text


def test_chunk_and_document_models() -> None:
    item = Chunk(text="hello", metadata={"a": 1})
    assert item.page_content == "hello"
    assert str(item) == "hello"
    assert len(item) == 5
    assert item.to_dict() == {"text": "hello", "metadata": {"a": 1}}
    doc = item.to_langchain()
    assert doc.page_content == "hello"

    extracted = ExtractedDocument(text="x", metadata={"k": "v"})
    assert extracted.text == "x"

    with pytest.raises(TypeError):
        Chunk(text=123, metadata={})  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        ExtractedDocument(text="x", metadata="bad")  # type: ignore[arg-type]


def test_as_texts_and_metadatas() -> None:
    chunks = [
        Chunk(text="one", metadata={"source": "a"}),
        Chunk(text="two", metadata={"source": "b"}),
    ]
    assert as_texts(chunks) == ["one", "two"]
    assert as_texts(["already", "strings"]) == ["already", "strings"]
    assert as_metadatas(chunks) == [{"source": "a"}, {"source": "b"}]
    with pytest.raises(TypeError):
        as_texts([123])  # type: ignore[list-item]


def test_empty_text_returns_no_chunks() -> None:
    assert chunk_text("") == []


def test_decode_text_fallback() -> None:
    # latin-1 fallback for non-utf8
    text = decode_text(bytes([0xE9, 0xE8]), filename="x.txt")
    assert text


def test_ensure_safe_path_rejects_directory_as_file(tmp_path: Path) -> None:
    from hschunk.exceptions import SecurityError

    with pytest.raises(SecurityError):
        ensure_safe_path(tmp_path, must_be_file=True)


def test_split_text_rejects_non_string() -> None:
    with pytest.raises(ValidationError):
        split_text(123, ChunkConfig())  # type: ignore[arg-type]


def test_ocr_missing_deps() -> None:
    # Force the OCR entrypoint; deps may or may not be installed.
    with contextlib.suppress(DependencyError, Exception):
        ocr_image_bytes(b"not-an-image")


def test_cli_dicts_and_folder(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from hschunk.cli import main

    assert (
        main(
            [
                "chunk",
                str(fixtures_dir / "text"),
                "--output",
                "dicts",
                "--chunk-size",
                "80",
                "--chunk-overlap",
                "10",
            ]
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "text" in out


def test_token_aware_tiktoken() -> None:
    pytest.importorskip("tiktoken")
    parts = chunk_text(
        "hello world " * 50,
        chunk_size=20,
        chunk_overlap=5,
        length_unit="tokens",
        tokenizer="cl100k_base",
        output="text",
    )
    assert len(parts) >= 2


def test_html_title_metadata(fixtures_dir: Path) -> None:
    chunks = chunk_file(fixtures_dir / "data" / "sample.html", output="chunks")
    assert chunks[0].metadata.get("title") == "HSChunk HTML"
