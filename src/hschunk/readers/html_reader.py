"""HTML / HTM readers."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


class HtmlReader(BaseReader):
    extensions = ("html", "htm")
    name = "html"
    requires = ("bs4",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from bs4 import BeautifulSoup

        raw = decode_text(data, filename=filename)
        try:
            soup = BeautifulSoup(raw, "lxml")
        except Exception:
            soup = BeautifulSoup(raw, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        title = soup.title.string.strip() if soup.title and soup.title.string else None
        text = soup.get_text(separator="\n", strip=True)
        if not text.strip():
            raise ReaderError("HTML contained no extractable text")

        metadata: dict[str, object] = {"format": "html"}
        if title:
            metadata["title"] = title
        return ReaderResult(text=text, metadata=metadata)


register_reader(HtmlReader())
