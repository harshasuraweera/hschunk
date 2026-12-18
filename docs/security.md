# Security

HSChunk is a local document processor. Treat untrusted files as hostile input.

## Built-in controls

- **Path resolution** via `ensure_safe_path`, with optional `base_dir` confinement.
- **Size caps** on file reads (`MAX_FILE_BYTES`, default 100 MiB).
- **No macro execution** for XLSM (`keep_vba=False`, `data_only=True`).
- **Safe YAML** loading (`yaml.safe_load`).
- **Dependency isolation** — format extras are optional and fail closed.

## Recommendations

- Run conversion of legacy Office binaries in a sandbox; only wire them through `configure_legacy_adapter`.
- Do not point OCR or converters at attacker-controlled shell commands without sanitization.
- Cap concurrency and file sizes when exposing HSChunk behind an upload API.
- Keep `langchain-text-splitters` and format libraries updated for security patches.
