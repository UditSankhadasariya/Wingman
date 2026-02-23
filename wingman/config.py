"""Configuration loading with defaults, YAML file, and environment variable overrides."""

import os
import logging
from pathlib import Path
from typing import Any

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


DEFAULTS = {
    # --- AI Provider ---
    "provider": "claude",           # "claude" or "gemini"
    "provider_model": "sonnet",     # claude: sonnet/haiku, gemini: gemini-2.5-flash/gemini-2.5-pro
    "provider_timeout": 60,         # seconds to wait for provider response

    # --- Criteria ---
    "criteria_file": "criteria.txt",

    # --- ADB Device ---
    "device_serial": None,          # None = auto-detect; or "IP:PORT" / USB serial

    # --- Page scrolling ---
    "scroll_x_center": 540,
    "scroll_y_start_range": (1400, 1700),
    "screenshots_per_profile": 2,
    "page_scroll_net_target": (1600, 2000),
    "page_scroll_num_subswipes": (2, 4),
    "subswipe_distance_range": (400, 700),
    "correction_scroll_chance": 0.20,
    "correction_scroll_range": (100, 200),
    "subswipe_pause_range": (0.1, 0.5),
    "reading_pause_range": (0.8, 2.0),
    "fidget_scroll_chance": 0.15,
    "fidget_scroll_range": (80, 180),

    # --- Pre-swipe scroll-back ---
    "pre_swipe_no_scroll_prob": 0.80,
    "pre_swipe_partial_scroll_prob": 0.15,
    "pre_swipe_full_scroll_prob": 0.05,
    "partial_scroll_fraction_range": (0.15, 0.50),
    "scroll_back_reading_pause_chance": 0.40,
    "scroll_back_reading_pause_range": (0.8, 2.5),
    "scroll_back_settle_delay_mean": 0.6,
    "scroll_back_settle_delay_std": 0.25,

    # --- Swipe gesture (screen 1080x2400) ---
    "swipe_like_start_x_range": (250, 320),
    "swipe_pass_start_x_range": (760, 840),
    "swipe_start_y_range": (700, 900),
    "swipe_end_x_like": (920, 960),
    "swipe_end_x_pass": (120, 180),
    "swipe_arc_y_range": (-15, 15),

    # --- Timing (seconds) ---
    "read_delay_mean": 1.0,
    "read_delay_std": 0.5,
    "post_swipe_delay_mean": 2.0,
    "post_swipe_delay_std": 0.8,
    "min_action_gap": 1.5,

    # --- Session behavior ---
    "session_duration_mean_min": 10,
    "session_duration_std_min": 4,
    "break_duration_mean_min": 20,
    "break_duration_std_min": 10,
    "max_profiles_per_session": 50,
    "full_autopilot": False,

    # --- Random double-tap zoom on profile photo ---
    "photo_zoom_chance": 0.1,
    "photo_zoom_center_x_range": (300, 780),
    "photo_zoom_center_y_range": (400, 1400),
    "photo_zoom_hold_sec": (1.0, 3.0),
    "photo_zoom_tap_interval": 0.08,

    # --- Touch randomization ---
    "tap_jitter_px": 15,
    "swipe_duration_mean_ms": 450,
    "swipe_duration_std_ms": 40,

    # --- Debug ---
    "save_screenshots": True,
    "screenshot_dir": "debug_screenshots",
    "log_file": "swiper.log",
}


def load_config(config_path: str = None) -> dict:
    """
    Build configuration by merging: defaults < YAML file < env vars.

    Environment variable overrides use the WINGMAN_ prefix:
        WINGMAN_PROVIDER=gemini
        WINGMAN_DEVICE_SERIAL=192.168.1.100:5555
        WINGMAN_PROVIDER_MODEL=gemini-2.5-flash
    """
    config = dict(DEFAULTS)

    # Layer 2: YAML config file
    if config_path is None:
        config_path = os.environ.get("WINGMAN_CONFIG", "config.yaml")
    config_file = Path(config_path)
    if config_file.exists():
        if not HAS_YAML:
            logging.warning(
                f"Config file {config_file} found but PyYAML is not installed. "
                "Install with: pip install PyYAML"
            )
        else:
            with open(config_file) as f:
                file_config = yaml.safe_load(f) or {}
            config.update(file_config)
            logging.info(f"Config loaded from {config_file}")

    # Layer 3: Environment variable overrides
    for key in DEFAULTS:
        env_key = f"WINGMAN_{key.upper()}"
        env_val = os.environ.get(env_key)
        if env_val is not None:
            config[key] = _cast_env_value(env_val, DEFAULTS[key])

    # Convert lists from YAML into tuples (needed for random.randint)
    for key, val in config.items():
        if isinstance(val, list) and len(val) == 2 and key.endswith("_range"):
            config[key] = tuple(val)

    return config


def _cast_env_value(val: str, default: Any) -> Any:
    """Cast an environment variable string to the type of the default value."""
    if default is None:
        return val if val.lower() not in ("none", "null", "") else None
    if isinstance(default, bool):
        return val.lower() in ("true", "1", "yes")
    if isinstance(default, int):
        return int(val)
    if isinstance(default, float):
        return float(val)
    return val
