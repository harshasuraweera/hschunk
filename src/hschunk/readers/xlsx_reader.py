"""Excel XLSX / XLSM readers (macros are never executed)."""

from __future__ import annotations

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader


class XlsxReader(BaseReader):
    extensions = ("xlsx", "xlsm")
    name = "xlsx"
    requires = ("openpyxl",)

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        self.ensure_dependencies()
        from io import BytesIO

        from openpyxl import load_workbook

        # keep_vba=False ensures macros are not loaded/executed.
        try:
            workbook = load_workbook(
                BytesIO(data),
                read_only=True,
                data_only=True,
                keep_vba=False,
            )
        except Exception as exc:
            raise ReaderError(f"Invalid or corrupted spreadsheet: {exc}") from exc

        sheets: list[str] = []
        try:
            for sheet in workbook.worksheets:
                rows: list[str] = []
                for row in sheet.iter_rows(values_only=True):
                    values = [
                        "" if cell is None else str(cell).strip() for cell in row
                    ]
                    if any(values):
                        rows.append("\t".join(values))
                if rows:
                    sheets.append(f"[Sheet: {sheet.title}]\n" + "\n".join(rows))
        finally:
            workbook.close()

        text = "\n\n".join(sheets)
        if not text.strip():
            raise ReaderError("Spreadsheet contained no extractable text")

        return ReaderResult(
            text=text,
            metadata={
                "format": "xlsx",
                "sheet_count": len(sheets),
                "macros_executed": False,
            },
        )


register_reader(XlsxReader())
