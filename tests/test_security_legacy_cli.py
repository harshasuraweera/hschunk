"""Security, legacy adapter, and CLI tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from hschunk.cli import main
from hschunk.exceptions import SecurityError, UnsupportedFormatError
from hschunk.legacy import configure_legacy_adapter, convert_legacy
from hschunk.security.paths import ensure_safe_path, read_bytes_capped


def test_base_dir_traversal_rejected(tmp_path: Path) -> None:
    base = tmp_path / "safe"
    base.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("nope", encoding="utf-8")
    with pytest.raises(SecurityError):
        ensure_safe_path(outside, base_dir=base)


def test_read_bytes_capped(tmp_path: Path) -> None:
    path = tmp_path / "big.bin"
    path.write_bytes(b"abc")
    assert read_bytes_capped(path, max_bytes=10) == b"abc"
    with pytest.raises(SecurityError):
        read_bytes_capped(path, max_bytes=2)


def test_legacy_adapter_roundtrip(tmp_path: Path) -> None:
    def converter(data: bytes, ext: str) -> tuple[bytes, str]:
        assert ext == "doc"
        return b"converted text from legacy", "txt"

    configure_legacy_adapter(converter)
    try:
        modern, modern_ext = convert_legacy(b"ole", "doc")
        assert modern_ext == "txt"
        assert b"converted" in modern

        from hschunk import chunk_bytes

        chunks = chunk_bytes(b"ole", filename="old.doc", chunk_size=50, chunk_overlap=5)
        assert "converted" in chunks[0].text
    finally:
        configure_legacy_adapter(None)


def test_legacy_without_config() -> None:
    configure_legacy_adapter(None)
    with pytest.raises(UnsupportedFormatError):
        convert_legacy(b"x", "ppt")


def test_cli_read_and_chunk(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = fixtures_dir / "text" / "sample.txt"
    assert main(["read", str(path)]) == 0
    out = capsys.readouterr().out
    assert "HSChunk" in out

    assert main(["chunk", str(path), "--chunk-size", "80", "--chunk-overlap", "10"]) == 0
    out = capsys.readouterr().out
    assert "HSChunk" in out or "---" in out
