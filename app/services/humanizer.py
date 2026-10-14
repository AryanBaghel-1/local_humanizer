import time
from typing import Any, Dict, List

from app.config import CHUNK_OVERLAP, DEFAULT_MODEL, MAX_CHUNK_WORDS
from app.services.chunker import chunk_text
from app.services.ollama import OllamaService
from app.services.prompt_loader import PromptLoader
from app.services.validator import validate_final_output, validate_generated_chunk
from app.utils.text import count_words


class HumanizerService:
    def __init__(self, ollama_client: Any | None = None):
        self.ollama = ollama_client or OllamaService()

    def process_text(self, text: str, model: str | None = None, style: str = "natural") -> Dict[str, Any]:
        start = time.time()
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("Input text is empty. Add some content and try again.")

        selected_model = getattr(self.ollama, "verify_model", lambda candidate: candidate or DEFAULT_MODEL)(model or DEFAULT_MODEL)
        chunks = chunk_text(cleaned, max_words=MAX_CHUNK_WORDS, overlap=CHUNK_OVERLAP)
        if not chunks:
            raise ValueError("Could not prepare the text for rewriting.")

        rewritten_chunks: List[str] = []
        for chunk in chunks:
            prompt = PromptLoader.load(style, chunk)
            generated = self.ollama.generate_text(prompt, model=selected_model)
            validation = validate_generated_chunk(generated, chunk)
            if not validation["valid"]:
                raise ValueError("One of the text chunks failed validation and could not be processed.")
            rewritten_chunks.append(generated.strip())

        merged = "\n\n".join(rewritten_chunks)
        final_validation = validate_final_output(rewritten_chunks, cleaned)
        if not final_validation["valid"]:
            raise ValueError("The generated rewrite did not pass validation checks.")

        metadata = {
            "original_word_count": count_words(cleaned),
            "output_word_count": count_words(merged),
            "total_chunks": len(chunks),
            "completed_chunks": len(rewritten_chunks),
            "selected_model": selected_model,
            "selected_style": style,
            "processing_time": round(time.time() - start, 2),
            "status": "completed",
        }

        return {
            "success": True,
            "result": merged,
            "metadata": metadata,
        }
