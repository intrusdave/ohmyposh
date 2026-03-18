from abc import ABC, abstractmethod


class AIProvider(ABC):
    """Abstract base class for AI model providers."""

    def __init__(self, config: dict):
        self.name: str = config["name"]
        self.model_id: str = config["model_id"]
        self.provider_type: str = config["provider"]

    @abstractmethod
    def send_message(self, messages: list[dict], system_prompt: str) -> str:
        """Send messages and return the model's text response."""
        ...

    def __repr__(self) -> str:
        return f"{self.name} ({self.provider_type}/{self.model_id})"
