"""JSON and JSONL readers."""

from __future__ import annotations

import json
from typing import Any

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


def _flatten(value: Any, prefix: str = "") -> list[str]:
    lines: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            lines.extend(_flatten(item, path))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            path = f"{prefix}[{index}]"
            lines.extend(_flatten(item, path))
    else:
        label = f"{prefix}: " if prefix else ""
        lines.append(f"{label}{value}")
    return lines


class JsonReader(BaseReader):
    extensions = ("json",)
    name = "json"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        raw = decode_text(data, filename=filename)
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ReaderError(f"Invalid JSON: {exc}") from exc

        text = "\n".join(_flatten(payload))
        if not text.strip():
            raise ReaderError("JSON contained no extractable text")
        return ReaderResult(text=text, metadata={"format": "json"})


class JsonlReader(BaseReader):
    extensions = ("jsonl", "ndjson")
    name = "jsonl"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        raw = decode_text(data, filename=filename)
        lines_out: list[str] = []
        for line_no, line in enumerate(raw.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ReaderError(f"Invalid JSONL at line {line_no}: {exc}") from exc
            lines_out.extend(_flatten(payload, prefix=f"row{line_no}"))

        text = "\n".join(lines_out)
        if not text.strip():
            raise ReaderError("JSONL contained no extractable text")
        return ReaderResult(
            text=text,
            metadata={"format": "jsonl", "record_count": len(lines_out)},
        )


register_reader(JsonReader())
register_reader(JsonlReader())
