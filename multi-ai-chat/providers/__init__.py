from .base import AIProvider
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider
from .ollama_provider import OllamaProvider

PROVIDER_MAP = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "ollama": OllamaProvider,
}

def create_provider(config: dict) -> AIProvider:
    provider_type = config.get("provider", "").lower()
    cls = PROVIDER_MAP.get(provider_type)
    if cls is None:
        raise ValueError(f"Unknown provider '{provider_type}'. Choose from: {list(PROVIDER_MAP)}")
    return cls(config)
