import re
from typing import List


def clean_whitespace(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def count_words(text: str) -> int:
    if not text:
        return 0
    return len(re.findall(r"\b\w+[\w'-]*\b", text))


def normalize_text(text: str) -> str:
    if not text:
        return ""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    normalized = re.sub(r"[ \t]+", " ", normalized)
    normalized = re.sub(r" *\n *", "\n", normalized)
    return normalized.strip()


def preserve_paragraphs(text: str) -> List[str]:
    if not text:
        return []
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", normalize_text(text)) if part.strip()]
    return paragraphs
