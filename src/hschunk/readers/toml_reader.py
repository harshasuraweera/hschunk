"""TOML reader."""

from __future__ import annotations

import sys
from typing import Any

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.json_reader import _flatten
from hschunk.readers.registry import register_reader


class TomlReader(BaseReader):
    extensions = ("toml",)
    name = "toml"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        raw = decode_text(data, filename=filename)
        try:
            if sys.version_info >= (3, 11):
                import tomllib

                payload: Any = tomllib.loads(raw)
            else:
                import tomli  # type: ignore[import-not-found]

                payload = tomli.loads(raw)
        except Exception as exc:
            raise ReaderError(f"Invalid TOML: {exc}") from exc

        text = "\n".join(_flatten(payload))
        if not text.strip():
            raise ReaderError("TOML contained no extractable text")
        return ReaderResult(text=text, metadata={"format": "toml"})


register_reader(TomlReader())
