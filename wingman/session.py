"""Session lifecycle management to mimic natural app usage patterns."""

import random
import time


class SessionManager:
    """
    Controls session length and breaks to mimic natural app usage patterns.
    Real humans use dating apps in bursts, not continuously.
    """

    def __init__(self, config: dict):
        self.config = config
        self.session_start = None
        self.session_target_seconds = 0
        self.profiles_this_session = 0
        self.total_profiles = 0
        self.total_likes = 0
        self.total_passes = 0

    def start_session(self) -> float:
        self.session_start = time.time()
        self.profiles_this_session = 0
        mean_s = self.config["session_duration_mean_min"] * 60
        std_s = self.config["session_duration_std_min"] * 60
        self.session_target_seconds = max(120, random.gauss(mean_s, std_s))
        return self.session_target_seconds

    def should_end_session(self) -> bool:
        if self.session_start is None:
            return True
        elapsed = time.time() - self.session_start
        over_time = elapsed >= self.session_target_seconds
        over_count = self.profiles_this_session >= self.config["max_profiles_per_session"]
        return over_time or over_count

    def get_break_duration(self) -> float:
        mean_s = self.config["break_duration_mean_min"] * 60
        std_s = self.config["break_duration_std_min"] * 60
        return max(120, random.gauss(mean_s, std_s))

    def record_swipe(self, liked: bool):
        self.profiles_this_session += 1
        self.total_profiles += 1
        if liked:
            self.total_likes += 1
        else:
            self.total_passes += 1
