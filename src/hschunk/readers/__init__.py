"""Document reader registry and format adapters."""

from __future__ import annotations

# Image OCR reader registers itself when the OCR engine module loads.
from hschunk.ocr import engine as _ocr_engine  # noqa: F401

# Import built-in readers so they self-register on package import.
from hschunk.readers import (  # noqa: F401
    code,
    csv_tsv,
    docx_reader,
    epub_reader,
    html_reader,
    json_reader,
    odf_reader,
    pdf,
    pptx_reader,
    rtf_reader,
    text,
    toml_reader,
    xlsx_reader,
    xml_reader,
    yaml_reader,
)
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import (
    get_reader,
    list_extensions,
    read_document,
    register_reader,
)

__all__ = [
    "BaseReader",
    "ReaderResult",
    "get_reader",
    "list_extensions",
    "read_document",
    "register_reader",
]
