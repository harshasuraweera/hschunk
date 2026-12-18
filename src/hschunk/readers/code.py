"""Source-code and shell-script readers (UTF-8 text with language metadata)."""

from __future__ import annotations

from hschunk.readers.base import BaseReader, ReaderResult, decode_text
from hschunk.readers.registry import register_reader
from hschunk.splitting.languages import language_from_extension

_CODE_EXTENSIONS = (
    "py",
    "java",
    "js",
    "mjs",
    "cjs",
    "ts",
    "jsx",
    "tsx",
    "c",
    "cc",
    "cpp",
    "cxx",
    "h",
    "hpp",
    "cs",
    "go",
    "rs",
    "php",
    "kt",
    "kts",
    "sql",
    "sh",
    "bash",
    "zsh",
    "ps1",
)


class CodeReader(BaseReader):
    extensions = _CODE_EXTENSIONS
    name = "code"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        text = decode_text(data, filename=filename)
        ext = None
        if filename and "." in filename:
            ext = filename.rsplit(".", 1)[-1].lower()
        language = language_from_extension(ext) if ext else None
        return ReaderResult(
            text=text,
            metadata={"format": "code", "language": language or ext or "unknown"},
        )


register_reader(CodeReader())
