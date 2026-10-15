import re
from typing import Any, Dict, List

from app.utils.text import count_words


def _is_valid_text(value: str) -> bool:
    if not value or not value.strip():
        return False
    if value.strip() == "None":
        return False
    if len(re.sub(r"\s+", "", value)) < 5:
        return False
    return True


def validate_generated_chunk(chunk: str, original_chunk: str) -> Dict[str, Any]:
    issues: List[str] = []
    if not chunk or not chunk.strip():
        issues.append("empty_chunk")
    if not _is_valid_text(chunk):
        issues.append("invalid_text")
    if count_words(chunk) < 3:
        issues.append("too_short")
    if original_chunk:
        original_word_count = count_words(original_chunk)
        generated_word_count = count_words(chunk)
        if original_word_count > 0 and generated_word_count > original_word_count * 12:
            issues.append("possibly_expanded_too_much")
    return {"valid": not issues, "issues": issues}


def validate_final_output(chunks: List[str], original_text: str) -> Dict[str, Any]:
    if not chunks:
        return {"valid": False, "missing_chunks": 1, "truncated": True, "issues": ["no_chunks"]}

    merged = "\n\n".join(part.strip() for part in chunks if part and part.strip())
    original_words = count_words(original_text)
    output_words = count_words(merged)
    truncated = original_words > 20 and output_words < max(8, int(original_words * 0.15))
    issues = []
    if not merged.strip():
        issues.append("empty_output")
    if not _is_valid_text(merged):
        issues.append("invalid_output")
    if len(chunks) == 0:
        issues.append("missing_chunks")
    if truncated:
        issues.append("likely_truncated")

    return {
        "valid": not issues,
        "missing_chunks": 0 if chunks else 1,
        "truncated": truncated,
        "issues": issues,
        "original_word_count": original_words,
        "output_word_count": output_words,
    }
