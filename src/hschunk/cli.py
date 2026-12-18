"""Minimal CLI for HSChunk."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from hschunk import __version__, chunk_file, chunk_folder, read_text
from hschunk.exceptions import HSChunkError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hschunk",
        description="Extract and chunk documents for RAG and LLM pipelines.",
    )
    parser.add_argument("--version", action="version", version=f"hschunk {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    chunk_p = sub.add_parser("chunk", help="Chunk a file or folder")
    chunk_p.add_argument("path", type=str, help="File or directory path")
    chunk_p.add_argument("--recursive", action="store_true")
    chunk_p.add_argument("--chunk-size", type=int, default=500)
    chunk_p.add_argument("--chunk-overlap", type=int, default=100)
    chunk_p.add_argument(
        "--output",
        choices=("text", "chunks", "dicts"),
        default="text",
        help="Output mode (default: text lines)",
    )

    read_p = sub.add_parser("read", help="Extract text without chunking")
    read_p.add_argument("path", type=str)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "read":
            sys.stdout.write(read_text(args.path))
            if not args.path.endswith("\n"):
                sys.stdout.write("\n")
            return 0

        path = Path(args.path)
        if path.is_dir():
            chunks = chunk_folder(
                path,
                recursive=args.recursive,
                chunk_size=args.chunk_size,
                chunk_overlap=args.chunk_overlap,
                output="chunks",
            )
        else:
            chunks = chunk_file(
                path,
                chunk_size=args.chunk_size,
                chunk_overlap=args.chunk_overlap,
                output="chunks",
            )

        if args.output == "text":
            for item in chunks:
                sys.stdout.write(item.text)
                sys.stdout.write("\n---\n")
        elif args.output == "dicts":
            payload = [c.to_dict() for c in chunks]
            json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
        else:
            for item in chunks:
                meta = json.dumps(item.metadata, ensure_ascii=False)
                sys.stdout.write(f"# {meta}\n{item.text}\n---\n")
        return 0
    except HSChunkError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1
    except FileNotFoundError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
