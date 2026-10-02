import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "mistral:latest")
MAX_CHUNK_WORDS = int(os.getenv("MAX_CHUNK_WORDS", "700"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "300"))
OUTPUT_DIRECTORY = Path(os.getenv("OUTPUT_DIRECTORY", str(BASE_DIR / "output"))).resolve()
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
FRONTEND_DIR = BASE_DIR / "frontend"
INPUT_DIRECTORY = BASE_DIR / "input"
OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
INPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

__all__ = [
    "BASE_DIR",
    "OLLAMA_BASE_URL",
    "DEFAULT_MODEL",
    "MAX_CHUNK_WORDS",
    "CHUNK_OVERLAP",
    "REQUEST_TIMEOUT",
    "OUTPUT_DIRECTORY",
    "MAX_UPLOAD_SIZE_BYTES",
    "FRONTEND_DIR",
    "INPUT_DIRECTORY",
]
