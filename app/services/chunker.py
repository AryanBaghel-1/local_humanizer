import re
from typing import List

from app.utils.text import normalize_text


def chunk_text(text: str, max_words: int = 700, overlap: int = 50) -> List[str]:
    if not text or not text.strip():
        return []

    normalized = normalize_text(text)
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", normalized) if part.strip()]
    if not paragraphs:
        return [normalized]

    chunks: List[str] = []
    current_words: List[str] = []
    carryover: List[str] = []

    def flush_current() -> None:
        nonlocal current_words, carryover
        if not current_words:
            return
        chunk = " ".join(current_words).strip()
        if chunk:
            chunks.append(chunk)
        if overlap > 0 and len(current_words) > overlap:
            carryover = current_words[-overlap:]
        else:
            carryover = current_words[:]
        current_words = []

    for paragraph in paragraphs:
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            sentence_words = sentence.split()
            if carryover:
                sentence_words = carryover + sentence_words
                carryover = []

            if len(sentence_words) > max_words:
                for index in range(0, len(sentence_words), max_words):
                    window = sentence_words[index:index + max_words]
                    if current_words and len(current_words) + len(window) > max_words:
                        flush_current()
                    current_words.extend(window)
                    if len(current_words) >= max_words:
                        flush_current()
                continue

            if current_words and len(current_words) + len(sentence_words) > max_words:
                flush_current()

            current_words.extend(sentence_words)
            if len(current_words) >= max_words:
                flush_current()

    if current_words:
        flush_current()

    if not chunks:
        return [normalized]

    return chunks
