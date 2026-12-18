"""Microsoft Word DOCX reader."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


class DocxReader(BaseReader):
    extensions = ("docx",)
    name = "docx"
    requires = ("docx",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        from docx import Document

        try:
            document = Document(BytesIO(data))
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted DOCX: {exc}") from exc

        parts: list[str] = []
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()
            if text:
                parts.append(text)

        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))

        text = "\n\n".join(parts)
        if not text.strip():
            raise ReaderError("DOCX contained no extractable text")

        return ReaderResult(
            text=text,
            metadata={
                "format": "docx",
                "paragraph_count": len(document.paragraphs),
                "table_count": len(document.tables),
            },
        )


register_reader(DocxReader())
