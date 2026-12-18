"""Configuration and splitter tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from hschunk import Chunker, chunk_text
from hschunk.config import ChunkConfig, validate_output_mode
from hschunk.exceptions import ValidationError
from hschunk.splitting.languages import get_language_separators, resolve_language
from hschunk.splitting.recursive import build_splitter, split_text


def test_chunk_config_validation() -> None:
    with pytest.raises(ValidationError):
        ChunkConfig(chunk_size=0)
    with pytest.raises(ValidationError):
        ChunkConfig(chunk_size=100, chunk_overlap=100)
    with pytest.raises(ValidationError):
        ChunkConfig(length_unit="bytes")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        validate_output_mode("vector")


def test_default_splitter_uses_langchain() -> None:
    config = ChunkConfig(chunk_size=50, chunk_overlap=10)
    splitter = build_splitter(config)
    assert splitter.__class__.__name__ == "RecursiveCharacterTextSplitter"
    parts = split_text("A" * 120, config)
    assert len(parts) >= 2


def test_language_separators() -> None:
    assert resolve_language("py") == "python"
    assert resolve_language("si") == "sinhala"
    si = get_language_separators("sinhala")
    assert si is not None and "\n\n" in si
    zh = get_language_separators("chinese")
    assert zh is not None and "。" in zh


def test_python_language_chunking() -> None:
    code = "def a():\n    return 1\n\n\ndef b():\n    return 2\n"
    chunks = chunk_text(
        code, chunk_size=40, chunk_overlap=5, language="python", output="text"
    )
    assert chunks


def test_token_unit_with_custom_length_function() -> None:
    chunks = chunk_text(
        "one two three four five six",
        chunk_size=3,
        chunk_overlap=1,
        length_unit="tokens",
        length_function=lambda s: len(s.split()),
        output="text",
    )
    assert len(chunks) >= 2


def test_preserve_structure_infers_language_from_py(tmp_path: Path) -> None:
    path = tmp_path / "mod.py"
    path.write_text("x = 1\n\ny = 2\n\nz = 3\n", encoding="utf-8")
    chunker = Chunker(chunk_size=10, chunk_overlap=2, preserve_structure=True)
    chunks = chunker.file(path, output="chunks")
    assert chunks
    assert chunks[0].metadata.get("language") in {"python", "py"}
