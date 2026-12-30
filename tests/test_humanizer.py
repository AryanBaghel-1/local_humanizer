from app.services.humanizer import HumanizerService


class DummyOllama:
    def __init__(self):
        self.calls = []

    def generate_text(self, prompt, model, **kwargs):
        self.calls.append((prompt, model, kwargs))
        return "Rewritten chunk text with clear meaning."

    def is_healthy(self):
        return True


def test_humanizer_process_text_returns_metadata():
    service = HumanizerService(ollama_client=DummyOllama())
    text = "Alpha beta gamma. Delta epsilon zeta. Eta theta iota."

    response = service.process_text(text, model="mistral:latest", style="simple")

    assert response["success"] is True
    assert response["result"]
    assert response["metadata"]["selected_model"] == "mistral:latest"
    assert response["metadata"]["selected_style"] == "simple"
    assert response["metadata"]["total_chunks"] >= 1


def test_humanizer_uses_deterministic_quality_options():
    client = DummyOllama()
    service = HumanizerService(ollama_client=client)

    service.process_text("Alpha beta gamma. Delta epsilon zeta.", model="mistral:latest")

    options = client.calls[0][2]
    assert options["temperature"] == 0.2
    assert options["options"]["repeat_penalty"] == 1.12
    assert options["num_predict"] >= 256
