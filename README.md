# HSChunk

**Universal document and text chunking for RAG, agents, and semantic search.**

[![CI](https://github.com/harshasuraweera/hschunk/actions/workflows/ci.yml/badge.svg)](https://github.com/harshasuraweera/hschunk/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/hschunk.svg)](https://pypi.org/project/hschunk/)
[![Python](https://img.shields.io/pypi/pyversions/hschunk.svg)](https://pypi.org/project/hschunk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

HSChunk extracts text from many document formats and splits it with LangChain’s official [`RecursiveCharacterTextSplitter`](https://reference.langchain.com/python/langchain-text-splitters/character/RecursiveCharacterTextSplitter). No LLM, API key, embedding model, or network is required for document processing.

Maintained under the **HSWorks** ecosystem by **harshasuraweera** (`hi@harshasuraweera.com`).

| | |
|---|---|
| Package | [`hschunk`](https://pypi.org/project/hschunk/) |
| Repository | [github.com/harshasuraweera/hschunk](https://github.com/harshasuraweera/hschunk) |
| Import | `import hschunk` |
| License | MIT |
| Python | 3.10+ |
| Platforms | Windows, macOS, Linux |

## Install

```bash
pip install hschunk
```

The **default** install includes document readers (PDF, DOCX, PPTX, XLSX, ODF, EPUB, RTF, HTML, YAML, and more) plus LangChain text splitters — enough for `chunk_file("document.pdf")` with no extra extras.

Optional extras:

```bash
pip install "hschunk[ocr]"       # image / scanned-PDF OCR (needs system Tesseract)
pip install "hschunk[tokens]"    # tiktoken-based token lengths
pip install "hschunk[all]"       # ocr + tokens + dev tools
```

`hschunk[docs]` remains as a no-op compatibility alias (document deps are already included by default).

PyPI: [pypi.org/project/hschunk](https://pypi.org/project/hschunk/)

Publishing uses PyPI **Trusted Publishing** (OIDC) from GitHub Actions. Push a version tag to release:

```bash
git tag v0.2.0
git push origin v0.2.0
```

The `publish to PyPI` job in `.github/workflows/ci.yml` uploads the package.

## Quick start

```python
from hschunk import chunk_text, chunk_file

# Raw text — always treated as text, never as a path
# Default return type is list[str] (ready for Chroma / embeddings)
texts = chunk_text("Your long text goes here.")

# Documents
texts = chunk_file("document.pdf")
texts = chunk_file("document.pdf", chunk_size=1000, chunk_overlap=200)
```

### Multiple texts, files, and folders

```python
from hschunk import chunk_texts, chunk_files, chunk_folder

chunks = chunk_texts(["First document text...", "Second document text..."])
chunks = chunk_files(["policy.pdf", "guide.docx", "notes.txt"])
chunks = chunk_folder("./documents", recursive=True)
```

`chunk` remains available as an alias of `chunk_text` for compatibility.

### In-memory bytes and streams

```python
from io import BytesIO
from hschunk import chunk_bytes, chunk_stream

chunks = chunk_bytes(file_bytes, filename="document.pdf")
chunks = chunk_stream(BytesIO(file_bytes), filename="document.pdf")
```

### Extract without chunking

```python
from hschunk import read_text

text = read_text("document.pdf")
```

### Output modes

```python
# Plain strings (default) — ready for Chroma / embeddings
texts = chunk_file("document.pdf")

# Structured Chunk objects (text + metadata)
chunks = chunk_file("document.pdf", output="chunks")
print(chunks[0].text)
print(chunks[0].metadata)

# LangChain Document objects
docs = chunk_file("document.pdf", output="documents")

# Dicts
dicts = chunk_file("document.pdf", output="dicts")
```

### Vector databases (Chroma, etc.)

Default output is already strings:

```python
from hschunk import chunk_file

texts = chunk_file("document.pdf")
Chroma.from_texts(texts=texts, embedding=embeddings)
```

Need source metadata for citations?

```python
from hschunk import as_metadatas, chunk_file

chunks = chunk_file("document.pdf", output="chunks")
Chroma.from_texts(
    texts=[c.text for c in chunks],
    metadatas=as_metadatas(chunks),
    embedding=embeddings,
)
```

### Reusable configuration

```python
from hschunk import Chunker

chunker = Chunker(chunk_size=500, chunk_overlap=100)
chunks = chunker.file("document.pdf")
chunks = chunker.text("Some text...")
```

All module-level helpers delegate to the same `Chunker` implementation.

## Chunking engine

HSChunk uses LangChain’s recursive splitter — it does **not** reimplement the algorithm.

Defaults:

| Parameter | Default |
|---|---|
| `chunk_size` | `500` |
| `chunk_overlap` | `100` |
| `separators` | `["\n\n", "\n", " ", ""]` |
| `length_function` | `len` |
| `length_unit` | `"characters"` |

Configurable: `chunk_size`, `chunk_overlap`, `separators`, `keep_separator`, `strip_whitespace`, `is_separator_regex`, `length_function`, `length_unit`, `tokenizer` / `encoding_name`, `language`, `preserve_structure`, `metadata`.

Token-aware lengths (optional):

```python
chunks = chunk_text(text, length_unit="tokens", tokenizer="cl100k_base")
# requires: pip install "hschunk[tokens]"
```

Language-aware separators cover source code (via LangChain `Language` presets) and multilingual scripts including Sinhala, Tamil, Chinese, and Japanese.

Chunking is deterministic for the same text and configuration.

## Supported formats

| Category | Formats |
|---|---|
| Documents | PDF, DOCX, TXT, Markdown, RTF, ODT, EPUB |
| Presentations | PPTX, ODP |
| Spreadsheets | XLSX, XLSM *(macros never executed)*, CSV, TSV, ODS |
| Web / structured | HTML, HTM, XML, JSON, JSONL, YAML, YML, TOML |
| Code / logs | Python, Java, JS/TS/JSX/TSX, C/C++, C#, Go, Rust, PHP, Kotlin, SQL, shell, logs, common config files |
| OCR (optional) | PNG, JPG/JPEG, TIFF, BMP, WebP, scanned PDFs |
| Legacy (optional adapter) | DOC, XLS, PPT via explicitly configured converters only |

Unsupported or corrupted files raise clear errors (`UnsupportedFormatError`, `ReaderError`). A format is only listed once its reader has tests.

### OCR requirements

```bash
pip install "hschunk[ocr]"
```

Also install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for your OS and desired language packs (`eng`, `sin`, `tam`, `chi_sim`, `jpn`, …). OCR runs locally; quality depends on image resolution and installed languages. Scanned PDFs without embedded images may need page rasterization (e.g. `pdftoppm`) before image OCR.

### Legacy DOC / XLS / PPT

Native support is **not** claimed. Configure an explicit conversion adapter in trusted environments (for example LibreOffice headless):

```python
from hschunk.legacy import configure_legacy_adapter

def convert(data: bytes, ext: str) -> tuple[bytes, str]:
    # return (modern_bytes, "docx" | "xlsx" | "pptx" | "pdf" | "txt")
    ...

configure_legacy_adapter(convert)
```

## Security notes

- Path resolution helpers can enforce a base directory to block traversal.
- Single-file reads are capped (default 100 MiB) to limit resource exhaustion.
- Spreadsheet macros are never executed (`keep_vba=False`).
- Optional dependencies fail closed with install hints (`DependencyError`).

## CLI

```bash
hschunk read document.pdf
hschunk chunk document.pdf --chunk-size 500 --chunk-overlap 100
hschunk chunk ./docs --recursive
```

## Development

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[all]"
pytest
ruff check src tests
mypy src/hschunk
```

## Project layout

```
src/hschunk/
  api.py           # chunk_text, chunk_texts, chunk_file, chunk_files, ...
  chunker.py       # Chunker class
  models.py        # Chunk, ExtractedDocument
  readers/         # modular format readers
  splitting/       # LangChain recursive splitter wrappers
  ocr/             # optional Tesseract integration
  legacy/          # optional DOC/XLS/PPT adapters
  security/        # path and size guards
```

## License

MIT © 2026 Harsha Suraweera / HSWorks
