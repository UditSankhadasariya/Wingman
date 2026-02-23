"""Human-like scrolling and pre-swipe scroll-back behavior."""

import logging
import random
import time

from .simulator import HumanSimulator


def human_scroll_sequence(adb, config: dict, page_from: int, page_to: int) -> int:
    """
    Scroll from one 'page' to the next with human-like sub-swipes, corrections, and fidgets.

    Returns the net downward pixels actually scrolled.
    """
    net_target = random.randint(*config["page_scroll_net_target"])
    num_subswipes = random.randint(*config["page_scroll_num_subswipes"])
    scroll_x = config["scroll_x_center"]

    logging.info(f"  Page {page_from}->{page_to}: scrolling ~{net_target}px in {num_subswipes} sub-swipes")

    net_scrolled = 0

    for s in range(num_subswipes):
        # Sub-swipe down
        distance = random.randint(*config["subswipe_distance_range"])
        y_start = random.randint(*config["scroll_y_start_range"])
        y_end = y_start - distance  # swipe up on screen = scroll down

        sx, sy, ex, ey, dur = HumanSimulator.jitter_swipe(
            scroll_x, y_start, scroll_x, max(200, y_end),
            duration_mean_ms=config["swipe_duration_mean_ms"],
            duration_std_ms=config["swipe_duration_std_ms"],
        )
        adb.swipe(sx, sy, ex, ey, dur)
        net_scrolled += distance

        pause = random.uniform(*config["subswipe_pause_range"])
        logging.info(f"    down Sub-swipe {s+1}/{num_subswipes}: {distance}px down (paused {pause:.1f}s)")
        time.sleep(pause)

        # Correction scroll-back (20% chance)
        if random.random() < config["correction_scroll_chance"]:
            corr = random.randint(*config["correction_scroll_range"])
            y_start_c = random.randint(600, 1000)
            y_end_c = y_start_c + corr  # swipe down on screen = scroll up

            sx, sy, ex, ey, dur = HumanSimulator.jitter_swipe(
                scroll_x, y_start_c, scroll_x, min(2200, y_end_c),
                duration_mean_ms=config["swipe_duration_mean_ms"],
                duration_std_ms=config["swipe_duration_std_ms"],
            )
            adb.swipe(sx, sy, ex, ey, dur)
            net_scrolled -= corr
            logging.info(f"    up Correction: {corr}px back up (re-reading)")
            time.sleep(random.uniform(0.2, 0.6))

    # Fidget scroll (15% chance): scroll up a bit, then back down — net zero
    if random.random() < config["fidget_scroll_chance"]:
        fidget_dist = random.randint(*config["fidget_scroll_range"])

        # Scroll up
        y_start_f = random.randint(600, 1000)
        sx, sy, ex, ey, dur = HumanSimulator.jitter_swipe(
            scroll_x, y_start_f, scroll_x, min(2200, y_start_f + fidget_dist),
            duration_mean_ms=config["swipe_duration_mean_ms"],
            duration_std_ms=config["swipe_duration_std_ms"],
        )
        adb.swipe(sx, sy, ex, ey, dur)
        time.sleep(random.uniform(0.3, 0.8))

        # Scroll back down
        y_start_f2 = random.randint(*config["scroll_y_start_range"])
        sx, sy, ex, ey, dur = HumanSimulator.jitter_swipe(
            scroll_x, y_start_f2, scroll_x, max(200, y_start_f2 - fidget_dist),
            duration_mean_ms=config["swipe_duration_mean_ms"],
            duration_std_ms=config["swipe_duration_std_ms"],
        )
        adb.swipe(sx, sy, ex, ey, dur)
        logging.info(f"    ~ Fidget: scrolled {fidget_dist}px up, then back down")
        time.sleep(random.uniform(0.2, 0.5))

    # Reading pause at the new page
    reading_pause = random.uniform(*config["reading_pause_range"])
    logging.info(f"    Pause Reading pause: {reading_pause:.1f}s")
    time.sleep(reading_pause)

    logging.info(f"    Done Page {page_from}->{page_to} done: target={net_target}px, achieved={net_scrolled}px")
    return net_scrolled


def _execute_scroll_back(adb, config: dict, human: HumanSimulator, target_px: int) -> int:
    """
    Scroll upward by approximately target_px pixels, with human-like sub-swipes
    and optional reading pauses (simulating re-reading content while scrolling back).

    Returns the number of scroll-up swipes executed.
    """
    scroll_x = config["scroll_x_center"]
    remaining = target_px
    swipe_count = 0

    while remaining > 0:
        back_dist = random.randint(400, 800)
        back_dist = min(back_dist, remaining)

        y_start = random.randint(400, 800)
        y_end = y_start + back_dist  # swipe down on screen = scroll up in content

        sx, sy, ex, ey, dur = human.jitter_swipe(
            scroll_x, y_start, scroll_x, min(2200, y_end),
            duration_mean_ms=config["swipe_duration_mean_ms"],
            duration_std_ms=config["swipe_duration_std_ms"],
        )
        adb.swipe(sx, sy, ex, ey, dur)
        remaining -= back_dist
        swipe_count += 1

        # Reading pause — human re-reads content while scrolling back
        if random.random() < config["scroll_back_reading_pause_chance"]:
            pause = random.uniform(*config["scroll_back_reading_pause_range"])
            logging.info(f"    up Scroll-back swipe {swipe_count}: {back_dist}px up "
                         f"(re-reading pause {pause:.1f}s)")
            time.sleep(pause)
        else:
            human.micro_pause()
            logging.info(f"    up Scroll-back swipe {swipe_count}: {back_dist}px up")

    logging.info(f"    Done Scroll-back complete: {swipe_count} swipes, ~{target_px}px total")
    return swipe_count


def pre_swipe_scroll_behavior(adb, config: dict, human: HumanSimulator, total_net_scrolled: int) -> str:
    """
    Simulate human-like pre-swipe behavior after the LLM decision.

    Randomly chooses:
      - "no_scroll"      (80%): Swipe from current position.
      - "partial_scroll"  (15%): Scroll up a partial amount, then swipe.
      - "full_scroll"     (5%): Scroll all the way back to top, then swipe.

    Returns the behavior name chosen for logging.
    """
    if total_net_scrolled <= 0:
        logging.info("  Pre-swipe: no scroll needed (already at top)")
        return "no_scroll"

    roll = random.random()
    no_scroll_threshold = config["pre_swipe_no_scroll_prob"]
    partial_threshold = no_scroll_threshold + config["pre_swipe_partial_scroll_prob"]

    if roll < no_scroll_threshold:
        logging.info("  Pre-swipe: no scroll (swiping from current position)")
        return "no_scroll"

    elif roll < partial_threshold:
        fraction = random.uniform(*config["partial_scroll_fraction_range"])
        scroll_back_px = int(total_net_scrolled * fraction)
        logging.info(f"  Pre-swipe: partial scroll-back ~{scroll_back_px}px "
                     f"({fraction:.0%} of {total_net_scrolled}px)")

        _execute_scroll_back(adb, config, human, scroll_back_px)

        human.gaussian_delay(
            mean=config["scroll_back_settle_delay_mean"],
            std=config["scroll_back_settle_delay_std"],
            floor=0.2, ceiling=2.0,
        )
        return "partial_scroll"

    else:
        logging.info(f"  Pre-swipe: full scroll-back to top ~{total_net_scrolled}px")

        _execute_scroll_back(adb, config, human, total_net_scrolled)

        human.gaussian_delay(
            mean=config["scroll_back_settle_delay_mean"],
            std=config["scroll_back_settle_delay_std"],
            floor=0.3, ceiling=2.0,
        )
        return "full_scroll"
