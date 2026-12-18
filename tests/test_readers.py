"""Reader integration tests for standard formats."""

from __future__ import annotations

from pathlib import Path

import pytest

from hschunk import chunk_file, read_text
from hschunk.exceptions import DependencyError, ReaderError, UnsupportedFormatError
from hschunk.readers.registry import list_extensions, read_document


def test_registered_extensions_include_core() -> None:
    exts = set(list_extensions())
    for required in ("txt", "md", "json", "csv", "py", "html", "xml", "pdf", "docx"):
        assert required in exts


@pytest.mark.integration
@pytest.mark.parametrize(
    "relative",
    [
        "text/sample.txt",
        "text/sample.md",
        "code/sample.py",
        "data/sample.json",
        "data/sample.jsonl",
        "data/sample.yaml",
        "data/sample.toml",
        "data/sample.csv",
        "data/sample.tsv",
        "data/sample.html",
        "data/sample.xml",
    ],
)
def test_fixture_readers(fixtures_dir: Path, relative: str) -> None:
    path = fixtures_dir / relative
    text = read_text(path)
    assert text.strip()
    chunks = chunk_file(path, chunk_size=80, chunk_overlap=10)
    assert chunks


def test_corrupted_json(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{not-json", encoding="utf-8")
    with pytest.raises(ReaderError):
        read_text(path)


def test_legacy_without_adapter(tmp_path: Path) -> None:
    path = tmp_path / "legacy.doc"
    path.write_bytes(b"\xd0\xcf\x11\xe0")
    with pytest.raises(UnsupportedFormatError):
        read_text(path)


def test_missing_optional_dependency_message() -> None:
    from hschunk.readers.pdf import PDFReader

    class Broken(PDFReader):
        requires = ("definitely_missing_module_xyz",)

    with pytest.raises(DependencyError):
        Broken().ensure_dependencies()


def test_read_document_metadata() -> None:
    doc = read_document(b"hello world", filename="notes.txt")
    assert doc.metadata["extension"] == "txt"
    assert doc.metadata["filename"] == "notes.txt"
    assert doc.text == "hello world"
