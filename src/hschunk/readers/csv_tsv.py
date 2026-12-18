"""CSV and TSV readers."""

from __future__ import annotations

import csv
from io import StringIO

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


class DelimitedReader(BaseReader):
    name = "delimited"
    delimiter: str = ","

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        text = decode_text(data, filename=filename)
        try:
            reader = csv.reader(StringIO(text), delimiter=self.delimiter)
            rows = ["\t".join(cell.strip() for cell in row) for row in reader if row]
        except csv.Error as exc:
            raise ReaderError(f"Invalid delimited file: {exc}") from exc

        body = "\n".join(row for row in rows if row.strip())
        if not body.strip():
            raise ReaderError("Delimited file contained no extractable text")

        return ReaderResult(
            text=body,
            metadata={
                "format": "csv" if self.delimiter == "," else "tsv",
                "row_count": len(rows),
            },
        )


class CsvReader(DelimitedReader):
    extensions = ("csv",)
    name = "csv"
    delimiter = ","


class TsvReader(DelimitedReader):
    extensions = ("tsv",)
    name = "tsv"
    delimiter = "\t"


register_reader(CsvReader())
register_reader(TsvReader())
