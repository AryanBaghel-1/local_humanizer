from __future__ import annotations

import os
from pathlib import Path
from typing import Union

from docx import Document

from app.config import BASE_DIR, INPUT_DIRECTORY, OUTPUT_DIRECTORY

ALLOWED_EXTENSIONS = {".txt", ".docx"}


def _safe_project_path(target: Union[str, Path], base_dir: Path) -> Path:
    candidate = Path(target).expanduser().resolve()
    base = base_dir.resolve()
    if base not in candidate.parents and candidate != base:
        raise ValueError("Unsupported file path.")
    return candidate


def save_uploaded_file(filename: str, content: bytes, target_dir: Path = INPUT_DIRECTORY) -> Path:
    safe_name = Path(filename).name
    if not safe_name:
        raise ValueError("Invalid file name.")
    suffix = Path(safe_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type. Upload a .txt or .docx file.")

    target_dir.mkdir(parents=True, exist_ok=True)
    destination = (target_dir / safe_name).resolve()
    if target_dir.resolve() not in destination.parents and destination != target_dir.resolve():
        raise ValueError("Unsupported file location.")

    with open(destination, "wb") as handle:
        handle.write(content)
    return destination


def read_text_file(path: Union[str, Path]) -> str:
    safe_path = _safe_project_path(path, BASE_DIR)
    with open(safe_path, "r", encoding="utf-8") as handle:
        return handle.read()


def write_text_file(path: Union[str, Path], content: str) -> Path:
    safe_path = _safe_project_path(path, BASE_DIR)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    with open(safe_path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return safe_path


def read_docx_file(path: Union[str, Path]) -> str:
    safe_path = _safe_project_path(path, BASE_DIR)
    try:
        document = Document(str(safe_path))
    except Exception as exc:  # pragma: no cover - invalid docx handling
        raise ValueError("The DOCX file appears to be corrupted or unreadable.") from exc

    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text and paragraph.text.strip()]
    return "\n\n".join(paragraphs)


def write_docx_file(path: Union[str, Path], content: str) -> Path:
    safe_path = _safe_project_path(path, BASE_DIR)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    for paragraph in content.split("\n\n"):
        clean = paragraph.strip()
        if clean:
            document.add_paragraph(clean)
    document.save(str(safe_path))
    return safe_path
