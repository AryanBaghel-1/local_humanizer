import json
from typing import Any, List

import httpx

from app.config import DEFAULT_MODEL, OLLAMA_BASE_URL, REQUEST_TIMEOUT


class OllamaService:
    """Small wrapper around the local Ollama HTTP API."""

    def __init__(self, base_url: str | None = None, timeout: int | None = None):
        self.base_url = (base_url or OLLAMA_BASE_URL).rstrip("/")
        self.timeout = timeout or REQUEST_TIMEOUT

    def is_healthy(self) -> bool:
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            return response.status_code == 200
        except (httpx.HTTPError, OSError):
            return False

    def list_models(self) -> List[str]:
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
            models = payload.get("models", [])
            return [model.get("name") for model in models if model.get("name")]
        except (httpx.HTTPError, OSError, ValueError):
            return []

    def verify_model(self, model_name: str | None) -> str:
        selected = (model_name or DEFAULT_MODEL).strip()
        available = self.list_models()
        if not available:
            return selected
        if selected not in available:
            raise ValueError(f"Model '{selected}' is not available locally. Start Ollama or choose a listed model.")
        return selected

    def generate_text(self, prompt: str, model: str | None = None, **kwargs: Any) -> str:
        selected_model = self.verify_model(model)
        payload = {
            "model": selected_model,
            "prompt": prompt,
            "stream": False,
            "options": kwargs.get("options") or {},
        }
        if kwargs.get("temperature") is not None:
            payload["options"]["temperature"] = kwargs["temperature"]
        if kwargs.get("num_predict") is not None:
            payload["options"]["num_predict"] = kwargs["num_predict"]

        try:
            response = httpx.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            if isinstance(data, dict):
                if data.get("response"):
                    return data["response"].strip()
                if data.get("content"):
                    return data["content"]
            return ""
        except httpx.ConnectError as exc:
            raise RuntimeError("Ollama is not running. Start Ollama and try again.") from exc
        except httpx.TimeoutException as exc:
            raise RuntimeError("The Ollama request timed out. Please try again with a smaller chunk or a slower model.") from exc
        except httpx.HTTPStatusError as exc:
            raise RuntimeError("Ollama could not process the request. Please try again.") from exc
        except Exception as exc:  # pragma: no cover - protects frontend
            raise RuntimeError("The local AI service is unavailable right now.") from exc

    def __call__(self, prompt: str, model: str | None = None, **kwargs: Any) -> str:
        return self.generate_text(prompt, model=model, **kwargs)
