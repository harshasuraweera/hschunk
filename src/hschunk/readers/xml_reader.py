"""XML reader."""

from __future__ import annotations

import xml.etree.ElementTree as ET

from hschunk.exceptions import ReaderError
from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader


class XmlReader(BaseReader):
    extensions = ("xml",)
    name = "xml"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        raw = decode_text(data, filename=filename)
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            raise ReaderError(f"Invalid XML: {exc}") from exc

        parts: list[str] = []

        def walk(node: ET.Element) -> None:
            if node.text and node.text.strip():
                parts.append(node.text.strip())
            for child in list(node):
                walk(child)
            if node.tail and node.tail.strip():
                parts.append(node.tail.strip())

        walk(root)
        text = "\n".join(parts)
        if not text.strip():
            raise ReaderError("XML contained no extractable text")

        return ReaderResult(
            text=text,
            metadata={"format": "xml", "root_tag": root.tag},
        )


register_reader(XmlReader())
