"""OpenDocument ODT / ODS / ODP readers."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


def _odf_text(data: bytes) -> str:
    from io import BytesIO

    from odf import teletype, text
    from odf.opendocument import load

    document = load(BytesIO(data))
    paragraphs = document.getElementsByType(text.P)
    parts = [teletype.extractText(p).strip() for p in paragraphs]
    return "\n\n".join(part for part in parts if part)


class OdtReader(BaseReader):
    extensions = ("odt",)
    name = "odt"
    requires = ("odf",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        try:
            text = _odf_text(data)
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted ODT: {exc}") from exc
        if not text.strip():
            raise ReaderError("ODT contained no extractable text")
        return ReaderResult(text=text, metadata={"format": "odt"})


class OdsReader(BaseReader):
    extensions = ("ods",)
    name = "ods"
    requires = ("odf",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        from odf import teletype, text
        from odf.opendocument import load
        from odf.table import Table, TableCell, TableRow

        try:
            document = load(BytesIO(data))
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted ODS: {exc}") from exc

        sheets: list[str] = []
        for table in document.getElementsByType(Table):
            name = table.getAttribute("name") or "Sheet"
            rows_out: list[str] = []
            for row in table.getElementsByType(TableRow):
                cells: list[str] = []
                for cell in row.getElementsByType(TableCell):
                    paragraphs = cell.getElementsByType(text.P)
                    cell_text = " ".join(
                        teletype.extractText(p).strip() for p in paragraphs
                    ).strip()
                    cells.append(cell_text)
                if any(cells):
                    rows_out.append("\t".join(cells))
            if rows_out:
                sheets.append(f"[Sheet: {name}]\n" + "\n".join(rows_out))

        body = "\n\n".join(sheets)
        if not body.strip():
            raise ReaderError("ODS contained no extractable text")
        return ReaderResult(text=body, metadata={"format": "ods"})


class OdpReader(BaseReader):
    extensions = ("odp",)
    name = "odp"
    requires = ("odf",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        try:
            text = _odf_text(data)
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted ODP: {exc}") from exc
        if not text.strip():
            raise ReaderError("ODP contained no extractable text")
        return ReaderResult(text=text, metadata={"format": "odp"})


register_reader(OdtReader())
register_reader(OdsReader())
register_reader(OdpReader())
