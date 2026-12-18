"""YAML / YML readers."""

from __future__ import annotations

from typing import Any

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.json_reader import _flatten
from hschunk.readers.registry import register_reader


class YamlReader(BaseReader):
    extensions = ("yaml", "yml")
    name = "yaml"
    requires = ("yaml",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        import yaml

        raw = decode_text(data, filename=filename)
        try:
            payload: Any = yaml.safe_load(raw)
        except yaml.YAMLError as exc:
            raise ReaderError(f"Invalid YAML: {exc}") from exc

        if payload is None:
            raise ReaderError("YAML document was empty")

        text = "\n".join(_flatten(payload))
        if not text.strip():
            raise ReaderError("YAML contained no extractable text")
        return ReaderResult(text=text, metadata={"format": "yaml"})


register_reader(YamlReader())
