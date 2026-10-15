from pathlib import Path

from app.config import BASE_DIR


class PromptLoader:
    """Load style-specific rewrite instructions from prompt files."""

    PROMPT_DIRECTORY = BASE_DIR / "app" / "prompts"
    STYLES = {
        "academic": "academic.txt",
        "natural": "natural.txt",
        "professional": "professional.txt",
        "simple": "simple.txt",
    }

    @classmethod
    def load(cls, style: str, text: str) -> str:
        selected_style = (style or "natural").lower().strip()
        filename = cls.STYLES.get(selected_style, cls.STYLES["natural"])
        prompt_path = cls.PROMPT_DIRECTORY / filename
        template = prompt_path.read_text(encoding="utf-8").strip() if prompt_path.exists() else cls._default_template()
        return template.replace("{{TEXT}}", text).strip()

    @staticmethod
    def _default_template() -> str:
        return (
            "Rewrite the following text to sound natural and clear while preserving the original meaning, "
            "facts, names, dates, numbers, citations, and technical terminology. Do not add unsupported "
            "information. Return only the rewritten text.\n\n{{TEXT}}"
        )
