from .base import AIProvider


class OllamaProvider(AIProvider):
    """Provider for local Ollama models via its REST API."""

    DEFAULT_BASE_URL = "http://localhost:11434"

    def __init__(self, config: dict):
        super().__init__(config)
        try:
            import httpx
        except ImportError:
            raise ImportError("httpx package not installed. Run: pip install httpx")
        self._base_url = config.get("base_url", self.DEFAULT_BASE_URL).rstrip("/")
        self._httpx = httpx

    def send_message(self, messages: list[dict], system_prompt: str) -> str:
        payload = {
            "model": self.model_id,
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "stream": False,
        }
        response = self._httpx.post(
            f"{self._base_url}/api/chat",
            json=payload,
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"]
