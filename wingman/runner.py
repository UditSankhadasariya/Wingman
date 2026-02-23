"""Main automation loop: scroll profiles, get AI decisions, and swipe."""

import logging
import os
import time
from datetime import datetime
from pathlib import Path

from .adb import ADBController
from .human import (
    HumanSimulator,
    generate_swipe_gesture,
    human_scroll_sequence,
    maybe_zoom_photo,
    pre_swipe_scroll_behavior,
)
from .logging_setup import setup_logging
from .providers import get_provider
from .session import SessionManager
from .ui import beep, prompt_human_decision


def run(config: dict):
    """Run the main automation loop with the given configuration."""

    # Load criteria from file
    criteria_path = Path(config["criteria_file"])
    if not criteria_path.is_absolute():
        criteria_path = Path(__file__).parent.parent / criteria_path
    if not criteria_path.exists():
        raise FileNotFoundError(
            f"Criteria file not found: {criteria_path}\n"
            f"  Create it with your swiping preferences in plain text.\n"
            f"  Example:\n"
            f"    SWIPE RIGHT if the person speaks Hindi or Punjabi.\n"
            f"    SWIPE LEFT otherwise."
        )
    config["criteria"] = criteria_path.read_text(encoding="utf-8").strip()

    # Setup
    setup_logging(config)
    logging.info("=" * 50)
    logging.info("  Wingman — AI-Powered Auto-Swiper")
    logging.info("=" * 50)
    logging.info(f"Criteria file: {criteria_path}")
    logging.info(f"Provider: {config.get('provider', 'claude')}")
    logging.info(f"Model: {config.get('provider_model', 'sonnet')}")
    logging.info(f"Screenshots per profile: {config['screenshots_per_profile']}")
    logging.info(f"Mode: {'full autopilot' if config['full_autopilot'] else 'human-in-the-loop'}")

    adb = ADBController(device_serial=config.get("device_serial"))
    decider = get_provider(config)
    human = HumanSimulator()
    session = SessionManager(config)

    if config["save_screenshots"]:
        os.makedirs(config["screenshot_dir"], exist_ok=True)

    # Outer loop: sessions with breaks
    try:
        session_count = 0
        while True:
            session_count += 1
            target = session.start_session()
            logging.info(f"\n{'=' * 50}")
            logging.info(f"SESSION {session_count} started — target: {target/60:.1f} min")
            logging.info(f"{'=' * 50}")

            # Inner loop: profile-by-profile
            while not session.should_end_session():
                profile_start = time.time()
                profile_num = session.profiles_this_session + 1

                try:
                    # 1. Simulate reading the top of the profile
                    delay = human.gaussian_delay(
                        config["read_delay_mean"],
                        config["read_delay_std"],
                        floor=config["min_action_gap"],
                    )
                    logging.info(f"Profile #{profile_num} — paused {delay:.1f}s (reading)")

                    # 1b. Maybe zoom on the first photo
                    maybe_zoom_photo(adb, config, human)

                    # 2. Create a directory for this profile's screenshots
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    profile_dir = os.path.join(
                        config["screenshot_dir"],
                        f"profile_{timestamp}",
                    )
                    os.makedirs(profile_dir, exist_ok=True)

                    # 3. Collect screenshots with human-like page scrolling
                    num_screenshots = config["screenshots_per_profile"]
                    total_net_scrolled = 0

                    for i in range(num_screenshots):
                        ss_path = os.path.join(profile_dir, f"screenshot_{i}.png")
                        adb.screenshot(save_path=ss_path)
                        logging.info(f"Screenshot {i+1}/{num_screenshots}: {ss_path}")

                        # Human-like page scroll to next section (skip after last screenshot)
                        if i < num_screenshots - 1:
                            scrolled = human_scroll_sequence(
                                adb, config,
                                page_from=i + 1, page_to=i + 2,
                            )
                            total_net_scrolled += scrolled

                    logging.info(f"  Total scrolled: ~{total_net_scrolled}px across "
                                 f"{num_screenshots - 1} page transition(s)")

                    # 4. Send profile directory to AI provider for decision
                    result = decider.decide(profile_dir)
                    logging.info(f"[{result.provider}] recommends: {result.decision} — {result.reason}")

                    # 4b. Confirmation: auto-accept PASS; LIKE depends on full_autopilot
                    if result.decision == "PASS":
                        final_decision = "PASS"
                        logging.info(f"Auto-accepted: PASS — {result.reason}")
                    elif config["full_autopilot"]:
                        final_decision = "LIKE"
                        logging.info(f"Auto-accepted: LIKE (autopilot) — {result.reason}")
                    else:
                        beep()
                        final_decision = prompt_human_decision(result.decision, result.reason)
                        if final_decision == result.decision:
                            logging.info(f"Human decision: {final_decision} (confirmed)")
                        elif final_decision == "SKIP":
                            logging.info(f"Human decision: SKIP — no swipe executed")
                        else:
                            logging.info(f"Human decision: {final_decision} (overridden from {result.decision})")

                    liked = final_decision == "LIKE"

                    # 5. Human-like pre-swipe behavior (probabilistic scroll-back)
                    pre_swipe_scroll_behavior(adb, config, human, total_net_scrolled)

                    # 6. Execute the swipe (or skip)
                    if final_decision == "SKIP":
                        logging.info("Profile skipped — no swipe")
                    else:
                        gesture = generate_swipe_gesture(config, final_decision)
                        sx, sy, ex, ey, dur = human.jitter_swipe(
                            *gesture,
                            duration_mean_ms=config["swipe_duration_mean_ms"],
                            duration_std_ms=config["swipe_duration_std_ms"],
                        )
                        adb.swipe(sx, sy, ex, ey, dur)
                        logging.info(f"Swipe {final_decision}: ({sx},{sy})->({ex},{ey}) in {dur}ms")

                    session.record_swipe(liked)

                    # 7. Post-swipe delay (wait for next profile to load)
                    human.gaussian_delay(
                        config["post_swipe_delay_mean"],
                        config["post_swipe_delay_std"],
                        floor=config["min_action_gap"],
                    )

                    elapsed = time.time() - profile_start
                    logging.info(f"Profile #{profile_num} done in {elapsed:.1f}s")

                except Exception as e:
                    logging.error(f"Error on profile #{profile_num}: {e}")
                    human.gaussian_delay(mean=5.0, std=2.0)

            # Session complete
            logging.info(f"\nSession {session_count} complete:")
            logging.info(f"  Profiles: {session.profiles_this_session}")
            logging.info(f"  Total so far — Likes: {session.total_likes}, "
                         f"Passes: {session.total_passes}")

            # Take a break
            break_seconds = session.get_break_duration()
            logging.info(f"  Taking a break: {break_seconds/60:.1f} min")
            logging.info(f"{'=' * 50}\n")
            time.sleep(break_seconds)

    except KeyboardInterrupt:
        logging.info("\n\nStopped by user (Ctrl+C)")
        logging.info(f"Final stats — Likes: {session.total_likes}, "
                     f"Passes: {session.total_passes}, "
                     f"Total: {session.total_profiles}")
