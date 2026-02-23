"""Claude Code CLI provider for profile evaluation."""

import logging
import os
import shlex
import shutil
import subprocess
import sys

from .base import BaseDecider, DecisionResult


class ClaudeDecider(BaseDecider):
    """
    Sends profile screenshots to Claude Code CLI for swipe decisions.
    Uses Claude Code Max subscription — no separate API costs.

    CLI command structure:
        claude -p --model {model} --output-format text
               --no-session-persistence --allowedTools "Read Glob"
               --add-dir {profile_dir}
    Prompt is passed via stdin.
    """

    PROVIDER_NAME = "claude"

    def _verify_cli(self) -> None:
        claude_path = shutil.which("claude")
        if not claude_path:
            sys.exit(
                "ERROR: Claude Code CLI not found.\n"
                "  Install: https://docs.anthropic.com/en/docs/claude-code\n"
                "  Then run: claude auth login"
            )
        result = subprocess.run(
            ["claude", "--version"], capture_output=True, text=True, timeout=5,
        )
        logging.info(f"Claude CLI: {result.stdout.strip()}")

    def decide(self, profile_dir: str) -> DecisionResult:
        abs_dir = os.path.abspath(profile_dir)
        model = self.config.get("provider_model", "sonnet")
        timeout = self.config.get("provider_timeout", 60)

        prompt = self._build_prompt(abs_dir)
        cmd = [
            "claude", "-p",
            "--model", model,
            "--output-format", "text",
            "--no-session-persistence",
            "--allowedTools", "Read Glob",
            "--add-dir", abs_dir,
        ]

        self._log_request(cmd, prompt, abs_dir)

        try:
            result = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=abs_dir,
            )
            raw = result.stdout.strip()
            logging.info(f"Claude raw response: {raw}")

            if result.returncode != 0:
                logging.error(f"Claude CLI error: {result.stderr.strip()}")
                return DecisionResult("PASS", "Claude CLI error", result.stderr, self.PROVIDER_NAME)

            parsed = self._safe_parse_decision(raw)
            parsed.provider = self.PROVIDER_NAME
            return parsed

        except subprocess.TimeoutExpired:
            logging.error(f"Claude CLI timed out after {timeout}s")
            return DecisionResult("PASS", "timeout", "", self.PROVIDER_NAME)

        except Exception as e:
            logging.error(f"Claude CLI exception: {e}")
            return DecisionResult("PASS", str(e), "", self.PROVIDER_NAME)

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
        prompt_lines = "\n".join(f"  | {line}" for line in prompt.splitlines())
        logging.info(
            f"Claude request for profile in {abs_dir}\n"
            f"  Command: {shlex.join(cmd)}\n"
            f"  Prompt (stdin):\n{prompt_lines}"
        )
