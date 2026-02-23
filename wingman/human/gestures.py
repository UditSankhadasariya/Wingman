"""Swipe gesture generation and photo zoom simulation."""

import logging
import random
import time

from .simulator import HumanSimulator


def generate_swipe_gesture(config: dict, direction: str) -> tuple[int, int, int, int]:
    """
    Generate a swipe with direction-dependent start/end positions,
    matched to the parameters proven in test_swipe.py (100% success rate).

    LIKE: start left side (~280), end right side (~960) — max rightward travel
    PASS: start right side (~800), end left side (~120) — max leftward travel

    The returned tuple (sx, sy, ex, ey) gets further jittered by jitter_swipe().
    """
    sy = random.randint(*config["swipe_start_y_range"])
    arc_y = random.randint(*config["swipe_arc_y_range"])
    ey = sy + arc_y

    if direction == "LIKE":
        sx = random.randint(*config["swipe_like_start_x_range"])
        ex = random.randint(*config["swipe_end_x_like"])
    else:
        sx = random.randint(*config["swipe_pass_start_x_range"])
        ex = random.randint(*config["swipe_end_x_pass"])

    # Clamp ey to safe vertical zone (Y=700-900 worked in tests)
    ey = max(650, min(950, ey))

    return sx, sy, ex, ey


def maybe_zoom_photo(adb, config: dict, human: HumanSimulator) -> bool:
    """
    Random chance to double-tap zoom on the profile photo, hold, then zoom back out.
    Targets the center of the photo where the person is most likely positioned.
    Returns True if zoom was performed.
    """
    if random.random() >= config["photo_zoom_chance"]:
        return False

    x = random.randint(*config["photo_zoom_center_x_range"])
    y = random.randint(*config["photo_zoom_center_y_range"])
    x, y = human.jitter_point(x, y, config["tap_jitter_px"])

    # Double-tap to zoom in
    interval = config["photo_zoom_tap_interval"]
    adb.double_tap(x, y, interval=interval)
    logging.info(f"  Zoom in on photo at ({x},{y})")

    # Hold zoomed view
    hold = random.uniform(*config["photo_zoom_hold_sec"])
    time.sleep(hold)

    # Double-tap to zoom back out (slightly offset — human-like)
    x2, y2 = human.jitter_point(x, y, config["tap_jitter_px"])
    adb.double_tap(x2, y2, interval=interval)
    logging.info(f"  Zoom out after {hold:.1f}s")

    human.micro_pause()
    return True
