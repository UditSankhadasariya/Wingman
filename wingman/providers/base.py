"""Abstract base class for AI profile evaluation providers."""

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class DecisionResult:
    """Standardized result from any AI provider."""
    decision: str   # "LIKE" or "PASS"
    reason: str     # Human-readable explanation
    raw: str        # Raw provider output for debugging
    provider: str   # Provider name (e.g. "claude", "gemini")


class BaseDecider(ABC):
    """
    Abstract base for AI profile evaluation providers.

    Every provider must:
    1. Verify its CLI tool is installed (_verify_cli)
    2. Accept a directory of profile screenshots and return a DecisionResult
    3. Parse its own response format into the standardized DecisionResult
    """

    def __init__(self, config: dict):
        self.config = config
        self._verify_cli()

    @abstractmethod
    def _verify_cli(self) -> None:
        """
        Check that the provider's CLI tool is installed and authenticated.
        Should call sys.exit() with a helpful message if not found.
        """
        ...

    @abstractmethod
    def decide(self, profile_dir: str) -> DecisionResult:
        """
        Evaluate profile screenshots in the given directory.

        Args:
            profile_dir: Path to directory containing screenshot_0.png, screenshot_1.png, etc.

        Returns:
            DecisionResult with decision, reason, and raw response.
        """
        ...

    @staticmethod
    def _safe_parse_decision(raw: str, fallback_decision: str = "PASS") -> DecisionResult:
        """
        Shared JSON parsing logic. Providers ask the model to return:
            {"decision": "LIKE"|"PASS", "reason": "..."}

        Falls back to keyword matching if JSON extraction fails.
        """
        json_match = re.search(r'\{[^}]+\}', raw)
        if json_match:
            try:
                data = json.loads(json_match.group())
                decision = data.get("decision", fallback_decision).upper().strip()
                reason = data.get("reason", "")
                if decision not in ("LIKE", "PASS"):
                    decision = fallback_decision
                return DecisionResult(
                    decision=decision, reason=reason, raw=raw, provider="",
                )
            except json.JSONDecodeError:
                pass

        # Fallback: keyword scan
        raw_upper = raw.upper()
        if "LIKE" in raw_upper and "PASS" not in raw_upper:
            return DecisionResult(
                decision="LIKE", reason=raw[:100], raw=raw, provider="",
            )
        return DecisionResult(
            decision=fallback_decision, reason=raw[:100], raw=raw, provider="",
        )
