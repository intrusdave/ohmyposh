from .base import AIProvider


class AnthropicProvider(AIProvider):
    """Provider for Anthropic Claude models."""

    def __init__(self, config: dict):
        super().__init__(config)
        try:
            import anthropic
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")
        api_key = config.get("api_key") or None
        self._client = anthropic.Anthropic(api_key=api_key)

    def send_message(self, messages: list[dict], system_prompt: str) -> str:
        response = self._client.messages.create(
            model=self.model_id,
            max_tokens=2048,
            system=system_prompt,
            messages=messages,
        )
        return response.content[0].text
