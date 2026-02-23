"""AI provider registry and factory."""

from .base import BaseDecider, DecisionResult
from .claude import ClaudeDecider
from .gemini import GeminiDecider

_PROVIDERS = {
    "claude": ClaudeDecider,
    "gemini": GeminiDecider,
}

__all__ = ["BaseDecider", "DecisionResult", "get_provider"]


def get_provider(config: dict) -> BaseDecider:
    """Instantiate the AI provider specified in config["provider"]."""
    name = config.get("provider", "claude").lower()
    if name not in _PROVIDERS:
        available = ", ".join(sorted(_PROVIDERS.keys()))
        raise ValueError(f"Unknown provider '{name}'. Available: {available}")
    return _PROVIDERS[name](config)
