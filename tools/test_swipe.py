#!/usr/bin/env python3
"""
Interactive swipe tester — fast workflow for finding working swipe parameters.

Usage:
    python3 tools/test_swipe.py

    # Override device serial via env var:
    WINGMAN_DEVICE_SERIAL=192.168.1.100:5555 python3 tools/test_swipe.py

Flow:  p/l -> swipe fires -> y/n -> immediately prompts for next p/l
All results logged to swipe_test_results.log for later analysis.
"""

import json
import os
import subprocess
import sys
from datetime import datetime

LOG_FILE = "swipe_test_results.log"
DEVICE_SERIAL = os.environ.get("WINGMAN_DEVICE_SERIAL")

# Screen: 1080 x 2400.
# Start X depends on direction — start far from the swipe target to maximize travel.
PASS_START_X = 800   # start right side, swipe leftward
LIKE_START_X = 280   # start left side, swipe rightward

# Preset test grid
TRAVEL_DISTANCES = [500, 600, 700, 800, 900]
Y_ZONES          = [700, 800, 900, 1000, 1100]
DURATIONS        = [300, 450, 600]


def build_preset_grid():
    grid = []
    for travel in TRAVEL_DISTANCES:
        grid.append({"y": 800, "travel": travel, "dur": 450})
    for y in Y_ZONES:
        grid.append({"y": y, "travel": 800, "dur": 450})
    for dur in DURATIONS:
        grid.append({"y": 800, "travel": 800, "dur": dur})
    return grid


PRESETS = build_preset_grid()


def _adb_prefix():
    prefix = ["adb"]
    if DEVICE_SERIAL:
        prefix = ["adb", "-s", DEVICE_SERIAL]
    return prefix


def verify_adb():
    prefix = _adb_prefix()
    result = subprocess.run(prefix + ["get-state"], capture_output=True, text=True, timeout=5)
    if result.stdout.strip() != "device":
        serial_info = f" ({DEVICE_SERIAL})" if DEVICE_SERIAL else ""
        sys.exit(f"ERROR: Device{serial_info} not connected. Run: adb devices")
    print(f"  ADB: {DEVICE_SERIAL or 'auto-detect'} OK")


def adb_swipe(sx, sy, ex, ey, dur_ms):
    cmd = _adb_prefix() + ["shell", "input", "swipe", str(sx), str(sy), str(ex), str(ey), str(dur_ms)]
    subprocess.run(cmd, timeout=10)
    return " ".join(cmd)


def main():
    verify_adb()

    results = []
    preset_idx = 0

    log_f = open(LOG_FILE, "a")
    log_f.write(f"\n# === Session {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    log_f.flush()

    print()
    print("+============================================+")
    print("|  SWIPE TESTER  —  fast mode                |")
    print("+============================================+")
    print("|  l = LIKE (right)    p = PASS (left)       |")
    print("|  r = repeat last     raw SX SY EX EY DUR   |")
    print("|  q = quit + summary                        |")
    print("+============================================+")
    print(f"  {len(PRESETS)} presets | Log: {LOG_FILE}")
    print()

    last_swipe = None

    while True:
        try:
            action = input("Swipe (l/p/r/q): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            action = "q"

        if not action:
            continue

        if action == "q":
            break

        if action == "r":
            if last_swipe is None:
                print("  Nothing to repeat yet.\n")
                continue
            sx, sy, ex, ey, dur = last_swipe
            direction = "REPEAT"

        elif action.startswith("raw"):
            parts = action.split()
            if len(parts) != 6:
                print("  Usage: raw SX SY EX EY DUR\n")
                continue
            try:
                _, sx, sy, ex, ey, dur = parts
                sx, sy, ex, ey, dur = int(sx), int(sy), int(ex), int(ey), int(dur)
            except ValueError:
                print("  All values must be integers.\n")
                continue
            direction = "RAW"

        elif action in ("l", "p"):
            direction = "LIKE" if action == "l" else "PASS"

            if preset_idx >= len(PRESETS):
                print("  Presets exhausted! Use 'raw' or 'q'.\n")
                continue

            preset = PRESETS[preset_idx]
            preset_idx += 1

            sy = preset["y"]
            travel = preset["travel"]
            dur = preset["dur"]
            ey = sy  # perfectly horizontal

            if direction == "LIKE":
                sx = LIKE_START_X
                ex = min(960, sx + travel)
            else:
                sx = PASS_START_X
                ex = max(120, sx - travel)

        else:
            print("  Type l, p, r, raw, or q\n")
            continue

        # Execute swipe
        attempt_num = len(results) + 1
        actual_travel = abs(ex - sx)
        adb_swipe(sx, sy, ex, ey, dur)
        last_swipe = (sx, sy, ex, ey, dur)

        print(f"  #{attempt_num} {direction} | ({sx},{sy})->({ex},{ey}) | {actual_travel}px | {dur}ms")

        # Feedback
        while True:
            try:
                fb = input("  Worked? (y/n): ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                fb = "n"
            if fb in ("y", "n"):
                break
            print("  y or n")

        worked = fb == "y"
        marker = "Y" if worked else "X"
        print(f"  {marker}\n")

        entry = {
            "attempt": attempt_num,
            "direction": direction,
            "sx": sx, "sy": sy, "ex": ex, "ey": ey,
            "travel": actual_travel,
            "dur": dur,
            "worked": worked,
        }
        results.append(entry)

        log_f.write(json.dumps(entry) + "\n")
        log_f.flush()

    log_f.close()
    print_summary(results)


def print_summary(results):
    if not results:
        print("\n  No attempts.\n")
        return

    print()
    print("=" * 66)
    print("  #   Dir     Start         End        Travel  Dur   Result")
    print("=" * 66)
    for r in results:
        m = "Y" if r["worked"] else "X"
        print(f"  {r['attempt']:<3} {r['direction']:<7} "
              f"({r['sx']:>4},{r['sy']:>4})->({r['ex']:>4},{r['ey']:>4})  "
              f"{r['travel']:>4}px  {r['dur']:>4}ms  {m}")
    print("=" * 66)

    worked = [r for r in results if r["worked"]]
    failed = [r for r in results if not r["worked"]]
    print(f"\n  {len(worked)}/{len(results)} worked")
    if worked:
        print(f"  Working Y:      {sorted(set(r['sy'] for r in worked))}")
        print(f"  Working travel: {sorted(set(r['travel'] for r in worked))}")
        print(f"  Working dur:    {sorted(set(r['dur'] for r in worked))}")
    if failed:
        print(f"  Failed Y:       {sorted(set(r['sy'] for r in failed))}")
    print(f"\n  Full log: {LOG_FILE}")
    print()


if __name__ == "__main__":
    main()
