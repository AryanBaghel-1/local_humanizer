import logging
from pathlib import Path

from app.config import BASE_DIR

LOG_DIR = BASE_DIR / "output"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("local_humanizer")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.FileHandler(LOG_DIR / "application.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)

__all__ = ["logger"]

