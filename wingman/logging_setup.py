"""Logging configuration for dual output (console + file)."""

import logging


def setup_logging(config: dict):
    """Configure logging to both console and log file."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(config["log_file"], encoding="utf-8"),
        ],
        force=True,  # replace any handlers auto-created before this call
    )
