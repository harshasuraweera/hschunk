"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def sample_text() -> str:
    return (
        "HSChunk is a universal document chunking library.\n\n"
        "It extracts text from many formats and splits content with "
        "LangChain's RecursiveCharacterTextSplitter.\n\n"
        "Use it for RAG, agents, and semantic search pipelines."
    )
