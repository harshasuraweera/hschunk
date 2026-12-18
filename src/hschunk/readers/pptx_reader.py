"""Microsoft PowerPoint PPTX reader."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


class PptxReader(BaseReader):
    extensions = ("pptx",)
    name = "pptx"
    requires = ("pptx",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        from pptx import Presentation

        try:
            presentation = Presentation(BytesIO(data))
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted PPTX: {exc}") from exc

        slides: list[str] = []
        for index, slide in enumerate(presentation.slides, start=1):
            parts: list[str] = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text and shape.text.strip():
                    parts.append(shape.text.strip())
            if parts:
                slides.append(f"[Slide {index}]\n" + "\n".join(parts))

        text = "\n\n".join(slides)
        if not text.strip():
            raise ReaderError("PPTX contained no extractable text")

        return ReaderResult(
            text=text,
            metadata={"format": "pptx", "slide_count": len(presentation.slides)},
        )


register_reader(PptxReader())
