"""CLI entry point: python -m wingman"""

import argparse
import sys

from .config import load_config
from .runner import run


def main():
    parser = argparse.ArgumentParser(
        prog="wingman",
        description="AI-powered dating app auto-swiper that reads profiles like a human and swipes via ADB",
    )
    parser.add_argument(
        "--config", "-c",
        default=None,
        help="Path to config YAML file (default: config.yaml)",
    )
    parser.add_argument(
        "--provider", "-p",
        choices=["claude", "gemini"],
        default=None,
        help="AI provider to use (overrides config file)",
    )
    parser.add_argument(
        "--model", "-m",
        default=None,
        help="Provider model name (overrides config file)",
    )
    parser.add_argument(
        "--device", "-d",
        default=None,
        help="ADB device serial (e.g. 192.168.1.100:5555 or USB serial)",
    )

    args = parser.parse_args()

    config = load_config(args.config)

    # CLI overrides
    if args.provider:
        config["provider"] = args.provider
    if args.model:
        config["provider_model"] = args.model
    if args.device:
        config["device_serial"] = args.device

    try:
        run(config)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
