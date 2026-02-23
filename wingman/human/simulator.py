"""Human-realistic delays, touch coordinates, and session patterns."""

import random
import time


class HumanSimulator:
    """Generates human-realistic delays, touch coordinates, and session patterns."""

    @staticmethod
    def gaussian_delay(mean: float, std: float, floor: float = 0.5, ceiling: float = 30.0) -> float:
        """Sleep for a Gaussian-distributed duration, clamped to [floor, ceiling]."""
        delay = max(floor, min(ceiling, random.gauss(mean, std)))
        # Occasionally add a longer "distraction" pause (checking notifications, etc.)
        if random.random() < 0.08:  # ~8% chance
            delay += random.uniform(3.0, 12.0)
        time.sleep(delay)
        return delay

    @staticmethod
    def jitter_point(x: int, y: int, max_offset: int = 15) -> tuple[int, int]:
        """Add Gaussian noise to a coordinate pair. 99.7% stays within max_offset."""
        sigma = max_offset / 3
        jx = int(x + random.gauss(0, sigma))
        jy = int(y + random.gauss(0, sigma))
        return (max(0, jx), max(0, jy))

    @staticmethod
    def jitter_swipe(sx: int, sy: int, ex: int, ey: int,
                     duration_mean_ms: int = 380, duration_std_ms: int = 80,
                     coord_jitter: int = 15) -> tuple[int, int, int, int, int]:
        """
        Generate a humanized swipe with:
        - Gaussian jitter on start and end points
        - Gaussian-distributed duration
        - Slight vertical drift (humans don't swipe in perfect horizontal lines)
        """
        sx, sy = HumanSimulator.jitter_point(sx, sy, coord_jitter)
        ex, ey = HumanSimulator.jitter_point(ex, ey, coord_jitter)

        # Add slight vertical drift (+/-30px)
        ey += int(random.gauss(0, 10))

        # Randomize duration
        duration = max(350, int(random.gauss(duration_mean_ms, duration_std_ms)))

        return sx, sy, ex, ey, duration

    @staticmethod
    def micro_pause():
        """Tiny pause between sub-actions (50-300ms) to avoid machine-gun timing."""
        time.sleep(random.uniform(0.05, 0.3))
