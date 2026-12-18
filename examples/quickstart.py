"""Minimal HSChunk examples."""

from __future__ import annotations

from hschunk import Chunker, chunk_file, chunk_text, chunk_texts


def main() -> None:
    text_chunks = chunk_text(
        "HSChunk prepares documents for RAG.\n\n"
        "It uses LangChain's RecursiveCharacterTextSplitter under the hood.",
        chunk_size=80,
        chunk_overlap=20,
    )
    _ = chunk_texts  # batch helper: chunk_texts(["a...", "b..."])
    print(f"text chunks: {len(text_chunks)}")
    for item in text_chunks:
        print("-", item.text)

    chunker = Chunker(chunk_size=120, chunk_overlap=20, output="documents")
    # Replace with a real path when running locally:
    # docs = chunker.file("README.md")
    docs = chunker.text("Reusable Chunker configuration keeps pipelines consistent.")
    print(f"langchain docs: {len(docs)}")
    _ = chunk_file  # imported for discoverability in this example


if __name__ == "__main__":
    main()
