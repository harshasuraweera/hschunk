# Changelog

All notable changes to this project will be documented in this file.

## [0.2.0] — 2026-12-18

### Changed

- **Breaking:** default `output` is now `"text"` (`list[str]`) instead of
  `"chunks"`. Use `output="chunks"` when you need `Chunk` objects with metadata.
  This matches common vector-DB APIs such as `Chroma.from_texts()`.

## [0.1.4] — 2026-12-18

### Added

- `as_texts()` / `as_metadatas()` helpers for vector DB APIs (e.g. Chroma).
- `Chunk.__str__` / `Chunk.__len__` for clearer logging and sizing.
- README example showing how to pass chunk text + metadata into Chroma.

## [0.1.3] — 2026-12-18

### Fixed

- Widened LangChain dependency caps to `langchain-core>=0.3.0,<2.0.0` and
  `langchain-text-splitters>=0.3.0,<2.0.0` so installing HSChunk no longer
  forces a downgrade from LangChain 1.x ecosystems.

## [0.1.2] — 2026-12-18

### Changed

- Default `pip install hschunk` now includes document format dependencies (PDF, DOCX, PPTX, XLSX, ODF, EPUB, RTF, HTML, YAML, …).
- `hschunk[docs]` is a compatibility no-op; optional extras remain `ocr`, `tokens`, and `all`.
- Dependency error hints point to `pip install -U hschunk` (or `hschunk[ocr]` for OCR).

## [0.1.1] — 2026-12-18

### Added

- `chunk_text` as the preferred raw-text API (alongside existing `chunk` alias).
- `chunk_texts` / `Chunker.texts()` for batching multiple raw strings.

## [0.1.0] — 2026-12-18

### Added

- Initial public release of **HSChunk** (`hschunk`).
- Minimal API: `chunk` / `chunk_text`, `chunk_file`, `chunk_files`, `chunk_folder`, `chunk_bytes`, `chunk_stream`, `read_text`, and `Chunker`.
- Recursive chunking via LangChain `RecursiveCharacterTextSplitter`.
- Modular readers for documents, presentations, spreadsheets, web/structured data, source code, and optional OCR images.
- Output modes: `chunks`, `text`, `dicts`, `documents` (LangChain).
- Optional extras: `docs`, `ocr`, `tokens`, `all`.
- Explicit legacy DOC/XLS/PPT conversion adapter hooks.
- CLI entry point `hschunk`.
- Path safety and file-size guards.
- Test suite and documentation.
