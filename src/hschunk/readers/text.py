"""Plain text and markdown readers."""

from __future__ import annotations

from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


class TextReader(BaseReader):
    extensions = ("txt", "text", "log", "cfg", "conf", "ini", "env", "properties")
    name = "text"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        text = decode_text(data, filename=filename)
        return ReaderResult(text=text, metadata={"format": "text"})


class MarkdownReader(BaseReader):
    extensions = ("md", "markdown", "mdown", "mkd")
    name = "markdown"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        text = decode_text(data, filename=filename)
        return ReaderResult(text=text, metadata={"format": "markdown"})


register_reader(TextReader())
register_reader(MarkdownReader())
