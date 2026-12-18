"""Language-aware separator presets for source code and multilingual text."""

from __future__ import annotations

from typing import Any

# Extra separators for scripts that do not rely on ASCII whitespace alone.
_SCRIPT_SEPARATORS: dict[str, list[str]] = {
    "sinhala": ["\n\n", "\n", "।", "෴", " ", ""],
    "tamil": ["\n\n", "\n", "।", ".", " ", ""],
    "chinese": ["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
    "japanese": ["\n\n", "\n", "。", "！", "？", "、", "　", " ", ""],
    "korean": ["\n\n", "\n", ".", "!", "?", " ", ""],
    "multilingual": [
        "\n\n",
        "\n",
        "。",
        "！",
        "？",
        "。",
        "।",
        ".",
        "!",
        "?",
        " ",
        "",
    ],
}

# Map common aliases / file extensions to LangChain Language enum names.
_LANGUAGE_ALIASES: dict[str, str] = {
    "py": "python",
    "python": "python",
    "js": "js",
    "javascript": "js",
    "jsx": "js",
    "ts": "ts",
    "typescript": "ts",
    "tsx": "ts",
    "java": "java",
    "c": "c",
    "cpp": "cpp",
    "cc": "cpp",
    "cxx": "cpp",
    "h": "c",
    "hpp": "cpp",
    "cs": "csharp",
    "csharp": "csharp",
    "go": "go",
    "rs": "rust",
    "rust": "rust",
    "php": "php",
    "kt": "kotlin",
    "kotlin": "kotlin",
    "sql": "sql",
    "sh": "bash",
    "bash": "bash",
    "shell": "bash",
    "zsh": "bash",
    "md": "markdown",
    "markdown": "markdown",
    "html": "html",
    "htm": "html",
    "si": "sinhala",
    "sinhala": "sinhala",
    "ta": "tamil",
    "tamil": "tamil",
    "zh": "chinese",
    "chinese": "chinese",
    "ja": "japanese",
    "japanese": "japanese",
    "ko": "korean",
    "korean": "korean",
    "multilingual": "multilingual",
}


def resolve_language(language: str | None) -> str | None:
    """Normalize a language / extension alias."""
    if language is None:
        return None
    key = language.strip().lower()
    if not key:
        return None
    return _LANGUAGE_ALIASES.get(key, key)


def get_language_separators(language: str | None) -> list[str] | None:
    """Return recursive-split separators for a language, if available."""
    resolved = resolve_language(language)
    if resolved is None:
        return None

    if resolved in _SCRIPT_SEPARATORS:
        return list(_SCRIPT_SEPARATORS[resolved])

    try:
        from langchain_text_splitters import Language, RecursiveCharacterTextSplitter
    except ImportError:  # pragma: no cover - dependency declared in package
        return None

    # LangChain Language enum members (uppercase names).
    try:
        lang_enum = Language(resolved) if hasattr(Language, resolved) else None
        if lang_enum is None:
            # Try matching by value / name case-insensitively.
            members = getattr(Language, "__members__", {})
            for member in members.values():
                if member.value.lower() == resolved or member.name.lower() == resolved:
                    lang_enum = member
                    break
        if lang_enum is None:
            return None
        return list(
            RecursiveCharacterTextSplitter.get_separators_for_language(lang_enum)
        )
    except (ValueError, AttributeError, TypeError):
        return None


def language_from_extension(extension: str | None) -> str | None:
    """Infer a language key from a file extension (without leading dot)."""
    if not extension:
        return None
    return resolve_language(extension.lstrip(".").lower())


def langchain_language(language: str | None) -> Any | None:
    """Return a LangChain ``Language`` enum member when available."""
    resolved = resolve_language(language)
    if resolved is None or resolved in _SCRIPT_SEPARATORS:
        return None
    try:
        from langchain_text_splitters import Language
    except ImportError:  # pragma: no cover
        return None
    members = getattr(Language, "__members__", {})
    for member in members.values():
        if member.value.lower() == resolved or member.name.lower() == resolved:
            return member
    return None
