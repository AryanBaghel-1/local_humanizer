from fastapi import APIRouter

from app.services.ollama import OllamaService

router = APIRouter()


@router.get("/api/health")
def health_check():
    ollama = OllamaService()
    healthy = ollama.is_healthy()
    return {"status": "ok" if healthy else "degraded", "ollama": healthy}
