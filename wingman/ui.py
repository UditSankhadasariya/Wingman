"""Terminal UI helpers for human-in-the-loop confirmation."""

import subprocess


def beep():
    """Play a short macOS system beep to get the user's attention."""
    try:
        subprocess.Popen(
            ["afplay", "/System/Library/Sounds/Tink.aiff"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass  # silently ignore if sound fails


def prompt_human_decision(provider_decision: str, reason: str) -> str:
    """
    Show the AI provider's recommendation in the terminal and wait for human confirmation.

    Returns: "LIKE", "PASS", or "SKIP"
    """
    emoji = "Y" if provider_decision == "LIKE" else "X"
    print(
        f"\n+---------------------------------------------\n"
        f"| AI recommends: {emoji} {provider_decision}\n"
        f"|    Reason: {reason}\n"
        f"|\n"
        f"| Press Enter to accept, or type: like / pass / skip\n"
        f"+---------------------------------------------"
    )

    while True:
        try:
            user_input = input("> ").strip().lower()
        except EOFError:
            # Non-interactive context — accept recommendation
            return provider_decision

        if user_input == "":
            return provider_decision
        elif user_input in ("like", "l"):
            return "LIKE"
        elif user_input in ("pass", "p"):
            return "PASS"
        elif user_input in ("skip", "s"):
            return "SKIP"
        else:
            print("  Invalid input. Type: like / pass / skip  (or Enter to accept)")
