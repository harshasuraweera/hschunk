"""Path traversal and size guards for document inputs."""

from __future__ import annotations

import os
from pathlib import Path

from hschunk.exceptions import SecurityError

# 100 MiB default cap for a single document read.
MAX_FILE_BYTES = 100 * 1024 * 1024


def ensure_safe_path(
    path: str | os.PathLike[str],
    *,
    must_exist: bool = True,
    must_be_file: bool = True,
    base_dir: str | os.PathLike[str] | None = None,
) -> Path:
    """Resolve ``path`` and reject traversal outside ``base_dir`` when set."""
    candidate = Path(path).expanduser()
    try:
        resolved = candidate.resolve(strict=False)
    except OSError as exc:
        raise SecurityError(f"Unable to resolve path: {path}") from exc

    if base_dir is not None:
        base = Path(base_dir).expanduser().resolve(strict=False)
        try:
            resolved.relative_to(base)
        except ValueError as exc:
            raise SecurityError(
                f"Path escapes allowed base directory: {path}"
            ) from exc

    if must_exist and not resolved.exists():
        raise FileNotFoundError(f"File not found: {resolved}")

    if must_be_file and resolved.exists() and not resolved.is_file():
        raise SecurityError(f"Expected a file, got: {resolved}")

    return resolved


def read_bytes_capped(
    path: Path,
    *,
    max_bytes: int = MAX_FILE_BYTES,
) -> bytes:
    """Read a file with a hard size limit to mitigate resource exhaustion."""
    if max_bytes <= 0:
        raise SecurityError("max_bytes must be positive")

    size = path.stat().st_size
    if size > max_bytes:
        raise SecurityError(
            f"File exceeds maximum allowed size of {max_bytes} bytes: {path}"
        )

    data = path.read_bytes()
    if len(data) > max_bytes:
        raise SecurityError(
            f"File content exceeds maximum allowed size of {max_bytes} bytes: {path}"
        )
    return data
