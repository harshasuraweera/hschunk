"""PDF text extraction (with optional OCR fallback for scanned pages)."""

from __future__ import annotations

from hschunk.exceptions import DependencyError, OCRError, ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


class PDFReader(BaseReader):
    extensions = ("pdf",)
    name = "pdf"
    requires = ("pypdf",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        from pypdf import PdfReader

        try:
            reader = PdfReader(BytesIO(data), strict=False)
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted PDF: {exc}") from exc

        pages: list[str] = []
        empty_pages = 0
        for page in reader.pages:
            try:
                page_text = page.extract_text() or ""
            except Exception:
                page_text = ""
            if page_text.strip():
                pages.append(page_text)
            else:
                empty_pages += 1
                pages.append("")

        text = "\n\n".join(pages)
        metadata: dict[str, object] = {
            "format": "pdf",
            "page_count": len(reader.pages),
            "empty_pages": empty_pages,
        }

        if not text.strip() and len(reader.pages) > 0:
            ocr_text = self._try_ocr(data)
            if ocr_text:
                text = ocr_text
                metadata["ocr"] = True

        if not text.strip():
            raise ReaderError(
                "PDF contained no extractable text. "
                "For scanned PDFs install OCR support: pip install 'hschunk[ocr]' "
                "and ensure Tesseract is installed on the system."
            )

        return ReaderResult(text=text, metadata=metadata)

    def _try_ocr(self, data: bytes) -> str | None:
        try:
            from hschunk.ocr.engine import ocr_pdf_bytes
        except ImportError:
            return None
        try:
            return ocr_pdf_bytes(data)
        except (OCRError, DependencyError, ImportError, RuntimeError, OSError):
            return None


register_reader(PDFReader())
