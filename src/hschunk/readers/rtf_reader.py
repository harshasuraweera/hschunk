"""Rich Text Format (RTF) reader."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


class RtfReader(BaseReader):
    extensions = ("rtf",)
    name = "rtf"
    requires = ("striprtf",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from striprtf.striprtf import rtf_to_text

        raw = decode_text(data, filename=filename)
        try:
            text = rtf_to_text(raw)  # type: ignore[no-untyped-call]
        except Exception as exc:
            raise ReaderError(f"Invalid RTF: {exc}") from exc

        if not text or not text.strip():
            raise ReaderError("RTF contained no extractable text")
        return ReaderResult(text=text.strip(), metadata={"format": "rtf"})


register_reader(RtfReader())
