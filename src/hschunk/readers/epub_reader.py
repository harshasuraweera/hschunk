"""EPUB ebook reader."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


class EpubReader(BaseReader):
    extensions = ("epub",)
    name = "epub"
    requires = ("ebooklib", "bs4")

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        import ebooklib
        from bs4 import BeautifulSoup
        from ebooklib import epub

        try:
            book = epub.read_epub(BytesIO(data))
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted EPUB: {exc}") from exc

        parts: list[str] = []
        for item in book.get_items():
            if item.get_type() != ebooklib.ITEM_DOCUMENT:
                continue
            try:
                content = item.get_content()
                html = (
                    content.decode("utf-8", errors="ignore")
                    if isinstance(content, (bytes, bytearray))
                    else str(content)
                )
            except Exception:
                continue
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text(separator="\n", strip=True)
            if text:
                parts.append(text)

        body = "\n\n".join(parts)
        if not body.strip():
            raise ReaderError("EPUB contained no extractable text")

        title = None
        try:
            titles = book.get_metadata("DC", "title")
            if titles:
                title = titles[0][0]
        except Exception:
            title = None

        metadata: dict[str, object] = {"format": "epub"}
        if title:
            metadata["title"] = title
        return ReaderResult(text=body, metadata=metadata)


register_reader(EpubReader())
