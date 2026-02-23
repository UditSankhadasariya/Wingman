"""Google Gemini CLI provider for profile evaluation."""

import json
import logging
import os
import shlex
import shutil
import subprocess
import sys

from .base import BaseDecider, DecisionResult


class GeminiDecider(BaseDecider):
    """
    Sends profile screenshots to Gemini CLI for swipe decisions.

    CLI command structure:
        gemini -p "prompt text" -m {model} --sandbox=false {profile_dir}
    Prompt is passed as the -p argument value (NOT stdin).
    """

    PROVIDER_NAME = "gemini"

    def _verify_cli(self) -> None:
        gemini_path = shutil.which("gemini")
        if not gemini_path:
            sys.exit(
                "ERROR: Gemini CLI not found.\n"
                "  Install: npm install -g @anthropic-ai/gemini-cli\n"
                "  Or visit: https://github.com/google-gemini/gemini-cli\n"
                "  Then authenticate: gemini auth login"
            )
        result = subprocess.run(
            ["gemini", "--version"], capture_output=True, text=True, timeout=5,
        )
        logging.info(f"Gemini CLI: {result.stdout.strip()}")

    def decide(self, profile_dir: str) -> DecisionResult:
        abs_dir = os.path.abspath(profile_dir)
        model = self.config.get("provider_model", "gemini-2.5-flash")
        timeout = self.config.get("provider_timeout", 60)

        prompt = self._build_prompt(abs_dir)
        cmd = [
            "gemini",
            "-p", prompt,
            "-m", model,
            "--sandbox=false",
            abs_dir,
        ]

        self._log_request(cmd, prompt, abs_dir)

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=abs_dir,
            )
            raw = result.stdout.strip()
            logging.info(f"Gemini raw response: {raw}")

            if result.returncode != 0:
                logging.error(f"Gemini CLI error: {result.stderr.strip()}")
                return DecisionResult("PASS", "Gemini CLI error", result.stderr, self.PROVIDER_NAME)

            # Gemini may wrap response in a JSON envelope
            inner_text = self._extract_from_json_envelope(raw)
            parsed = self._safe_parse_decision(inner_text)
            parsed.provider = self.PROVIDER_NAME
            return parsed

        except subprocess.TimeoutExpired:
            logging.error(f"Gemini CLI timed out after {timeout}s")
            return DecisionResult("PASS", "timeout", "", self.PROVIDER_NAME)

        except Exception as e:
            logging.error(f"Gemini CLI exception: {e}")
            return DecisionResult("PASS", str(e), "", self.PROVIDER_NAME)

    @staticmethod
    def _extract_from_json_envelope(raw: str) -> str:
        """
        Gemini may return a JSON envelope like {"response": "...", "stats": {...}}.
        Extract the inner "response" text. Falls back to raw string if not an envelope.
        """
        try:
            envelope = json.loads(raw)
            if isinstance(envelope, dict) and "response" in envelope:
                return envelope["response"]
        except (json.JSONDecodeError, TypeError):
            pass
        return raw

    def _build_prompt(self, abs_dir: str) -> str:
        return (
            f"{self.config['criteria']}\n\n"
            f"The directory {abs_dir} contains screenshots of a single dating profile, "
            f"captured while scrolling down progressively (screenshot_0.png is the top, "
            f"screenshot_1.png is after one scroll, etc.).\n\n"
            f"Read every .png image file in that directory. Then respond with EXACTLY this "
            f"JSON and nothing else:\n"
            f'{{"decision": "LIKE" or "PASS", "reason": "one short sentence explaining why"}}'
        )

    @staticmethod
    def _log_request(cmd, prompt, abs_dir):
        logging.info(
            f"Gemini request for profile in {abs_dir}\n"
            f"  Command: {shlex.join(cmd)}\n"
            f"  Prompt (first 200 chars): {prompt[:200]}..."
        )
