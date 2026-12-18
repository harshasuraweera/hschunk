"""Local OCR engine backed by Tesseract (via pytesseract)."""

from __future__ import annotations

from io import BytesIO

from hschunk.exceptions import DependencyError, OCRError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader

# Default languages: English + Sinhala + Tamil when installed in Tesseract.
DEFAULT_OCR_LANG = "eng"


def _ensure_ocr_deps() -> None:
    try:
        import pytesseract  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as exc:
        raise DependencyError(
            "OCR requires the 'ocr' extra and system Tesseract. "
            "Install with: pip install 'hschunk[ocr]' "
            "and install Tesseract OCR for your OS."
        ) from exc


def ocr_image_bytes(
    data: bytes,
    *,
    lang: str = DEFAULT_OCR_LANG,
) -> str:
    """Run OCR on image bytes and return extracted text."""
    _ensure_ocr_deps()
    import pytesseract
    from PIL import Image

    try:
        image = Image.open(BytesIO(data))
    except Exception as exc:
        raise OCRError(f"Unable to open image for OCR: {exc}") from exc

    try:
        text = pytesseract.image_to_string(image, lang=lang)
    except pytesseract.TesseractNotFoundError as exc:
        raise OCRError(
            "Tesseract executable not found. Install Tesseract OCR and ensure "
            "it is on PATH. Language packs: eng, sin, tam, chi_sim, jpn, etc."
        ) from exc
    except Exception as exc:
        raise OCRError(f"OCR failed: {exc}") from exc

    return (text or "").strip()


def ocr_pdf_bytes(
    data: bytes,
    *,
    lang: str = DEFAULT_OCR_LANG,
    max_pages: int = 50,
) -> str:
    """
    OCR a PDF by rasterizing pages when possible.

    Requires ``pypdf`` plus Pillow/pytesseract. Full page rendering quality
    depends on embedded images; for complex scanned PDFs prefer converting
    pages with an external tool (e.g. pdftoppm) before calling image OCR.
    """
    _ensure_ocr_deps()
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise DependencyError("PDF OCR requires pypdf: pip install 'hschunk[ocr]'") from exc

    reader = PdfReader(BytesIO(data), strict=False)
    texts: list[str] = []

    # Best-effort: extract embedded images from pages and OCR them.
    for index, page in enumerate(reader.pages):
        if index >= max_pages:
            break
        try:
            resources = page.get("/Resources")
            if resources is None:
                continue
            resources = resources.get_object()
            xobjects = resources.get("/XObject")
            if xobjects is None:
                continue
            xobjects = xobjects.get_object()
            for name in xobjects:
                obj = xobjects[name]
                if obj.get("/Subtype") != "/Image":
                    continue
                data_bytes = obj.get_data()
                try:
                    texts.append(ocr_image_bytes(data_bytes, lang=lang))
                except OCRError:
                    continue
        except Exception:
            continue

    joined = "\n\n".join(part for part in texts if part.strip())
    if not joined.strip():
        raise OCRError(
            "Unable to OCR PDF pages. Ensure the PDF embeds images, or convert "
            "pages to PNG/TIFF first and use chunk_bytes with an image filename."
        )
    return joined


class ImageOCRReader(BaseReader):
    """Optional OCR reader for common image formats."""

    extensions = ("png", "jpg", "jpeg", "tiff", "tif", "bmp", "webp")
    name = "ocr-image"
    requires = ("PIL", "pytesseract")

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        text = ocr_image_bytes(data)
        if not text.strip():
            raise OCRError("OCR produced empty text")
        return ReaderResult(text=text, metadata={"format": "image", "ocr": True})


register_reader(ImageOCRReader())
