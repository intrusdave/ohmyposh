from .base import AIProvider


class OpenAIProvider(AIProvider):
    """Provider for OpenAI models and OpenAI-compatible endpoints."""

    def __init__(self, config: dict):
        super().__init__(config)
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        api_key = config.get("api_key") or "sk-placeholder"
        base_url = config.get("base_url") or None
        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def send_message(self, messages: list[dict], system_prompt: str) -> str:
        full_messages = [{"role": "system", "content": system_prompt}] + messages
        response = self._client.chat.completions.create(
            model=self.model_id,
            messages=full_messages,
            max_tokens=2048,
        )
        return response.choices[0].message.content
