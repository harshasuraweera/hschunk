"""Public API tests."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest

from hschunk import (
    Chunk,
    Chunker,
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
from hschunk.exceptions import UnsupportedFormatError, ValidationError


def test_chunk_raw_text_not_path(tmp_path: Path) -> None:
    # A string that looks like a path must still be treated as text.
    fake = str(tmp_path / "missing.pdf")
    chunks = chunk_text(fake, chunk_size=500, chunk_overlap=50)
    assert isinstance(chunks[0], str)
    assert "".join(chunks) == fake


def test_default_output_is_strings(sample_text: str) -> None:
    parts = chunk_text(sample_text, chunk_size=80, chunk_overlap=10)
    assert parts
    assert all(isinstance(p, str) for p in parts)


def test_chunk_alias_matches_chunk_text(sample_text: str) -> None:
    assert chunk is chunk_text
    assert chunk(sample_text) == chunk_text(sample_text)


def test_chunk_texts_batch(sample_text: str) -> None:
    parts = chunk_texts(
        [sample_text, "Second short document."],
        chunk_size=80,
        chunk_overlap=10,
        output="chunks",
    )
    assert any(c.metadata.get("text_index") == 0 for c in parts)
    assert any(c.metadata.get("text_index") == 1 for c in parts)
    chunker = Chunker(chunk_size=80, chunk_overlap=10)
    assert all(isinstance(p, str) for p in chunker.texts([sample_text, "extra"]))


def test_chunk_deterministic(sample_text: str) -> None:
    a = chunk_text(sample_text, chunk_size=80, chunk_overlap=20)
    b = chunk_text(sample_text, chunk_size=80, chunk_overlap=20)
    assert a == b
    assert len(a) >= 1


def test_chunk_overlap_validation() -> None:
    with pytest.raises(ValidationError):
        chunk_text("hello", chunk_size=10, chunk_overlap=10)


def test_chunk_file_txt(fixtures_dir: Path) -> None:
    path = fixtures_dir / "text" / "sample.txt"
    texts = chunk_file(path, chunk_size=80, chunk_overlap=10)
    assert all(isinstance(t, str) for t in texts)
    assert "HSChunk" in "".join(texts)

    chunks = chunk_file(path, chunk_size=80, chunk_overlap=10, output="chunks")
    assert all(isinstance(c, Chunk) for c in chunks)
    assert chunks[0].metadata["extension"] == "txt"


def test_chunk_files_and_folder(fixtures_dir: Path) -> None:
    files = [
        fixtures_dir / "text" / "sample.txt",
        fixtures_dir / "text" / "sample.md",
    ]
    multi = chunk_files(files, chunk_size=100, chunk_overlap=10)
    folder = chunk_folder(fixtures_dir / "text", chunk_size=100, chunk_overlap=10)
    assert len(multi) >= 2
    assert len(folder) >= 2
    assert all(isinstance(t, str) for t in multi)


def test_chunk_bytes_and_stream(fixtures_dir: Path) -> None:
    data = (fixtures_dir / "text" / "sample.txt").read_bytes()
    from_bytes = chunk_bytes(data, filename="sample.txt", chunk_size=60, chunk_overlap=10)
    from_stream = chunk_stream(
        BytesIO(data),
        filename="sample.txt",
        chunk_size=60,
        chunk_overlap=10,
    )
    assert from_bytes == from_stream
    assert all(isinstance(t, str) for t in from_bytes)


def test_read_text(fixtures_dir: Path) -> None:
    text = read_text(fixtures_dir / "text" / "sample.txt")
    assert "plain text" in text


def test_output_modes(sample_text: str) -> None:
    texts = chunk_text(sample_text, chunk_size=40, chunk_overlap=5)
    assert all(isinstance(t, str) for t in texts)

    chunks = chunk_text(sample_text, chunk_size=40, chunk_overlap=5, output="chunks")
    assert isinstance(chunks[0], Chunk)

    dicts = chunk_text(sample_text, chunk_size=40, chunk_overlap=5, output="dicts")
    assert "text" in dicts[0] and "metadata" in dicts[0]

    docs = chunk_text(sample_text, chunk_size=40, chunk_overlap=5, output="documents")
    assert hasattr(docs[0], "page_content")
    assert docs[0].page_content == texts[0]


def test_chunker_reusable(sample_text: str, fixtures_dir: Path) -> None:
    chunker = Chunker(chunk_size=60, chunk_overlap=10)
    assert chunker.text(sample_text)
    assert chunker.file(fixtures_dir / "code" / "sample.py")


def test_unsupported_format(tmp_path: Path) -> None:
    path = tmp_path / "file.unknownext"
    path.write_text("data", encoding="utf-8")
    with pytest.raises(UnsupportedFormatError):
        chunk_file(path)
