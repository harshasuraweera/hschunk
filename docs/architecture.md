# Architecture

HSChunk keeps a tiny public surface and a modular interior.

## Call flow

1. **API / Chunker** accepts text, paths, bytes, or streams.
2. **Readers** turn bytes into `ExtractedDocument` (text + metadata).
3. **Splitter** builds LangChain `RecursiveCharacterTextSplitter` from validated `ChunkConfig`.
4. **Formatter** returns `Chunk` objects, plain strings, dicts, or LangChain `Document`s.

```
chunk_file(path)
    → security.ensure_safe_path / read_bytes_capped
    → legacy.maybe_convert_legacy (optional)
    → readers.read_document
    → splitting.split_text (RecursiveCharacterTextSplitter)
    → list[Chunk] / documents / text / dicts
```

## Design rules

- `chunk_text(str)` / `chunk(str)` is always raw text — never auto-path detection.
- Prefer `chunk_text` / `chunk_texts` next to `chunk_file` / `chunk_files`.
- Format detection for files uses the filename extension only.
- Readers register themselves by extension in `readers.registry`.
- Optional extras fail with `DependencyError` and an install hint.
- Configuration is validated up front (`ValidationError`).

## Extending

```python
from hschunk.readers.base import BaseReader, ReaderResult
from hschunk.readers.registry import register_reader

class MyReader(BaseReader):
    extensions = ("myfmt",)
    name = "myfmt"

    def extract(self, data: bytes, *, filename: str | None = None) -> ReaderResult:
        return ReaderResult(text=data.decode("utf-8"), metadata={"format": "myfmt"})

register_reader(MyReader())
```
