"""Thin wrapper around ADB shell commands for screenshots, taps, and swipes."""

import logging
import subprocess
import sys
import time
from io import BytesIO

from PIL import Image


class ADBController:
    """Controls an Android device via ADB for screenshots, taps, and swipes."""

    def __init__(self, device_serial: str = None):
        self.serial = device_serial or self._resolve_device()
        self.prefix = ["adb", "-s", self.serial]
        self._verify_connection()

    @staticmethod
    def _resolve_device() -> str:
        """Auto-select a device. Exits with a helpful message if zero or multiple found."""
        result = subprocess.run(
            ["adb", "devices"], capture_output=True, text=True, timeout=5,
        )
        lines = [l for l in result.stdout.strip().split("\n")[1:] if l.strip()]
        devices = [l.split("\t")[0] for l in lines if "\tdevice" in l]

        if not devices:
            sys.exit(
                "ERROR: No ADB device detected.\n"
                "  Connect your phone and enable USB debugging, then run: adb devices"
            )

        if len(devices) == 1:
            return devices[0]

        # Multiple devices — tell the user exactly how to pick one
        device_list = "\n".join(f"    {d}" for d in devices)
        sys.exit(
            f"ERROR: Multiple ADB devices detected:\n{device_list}\n\n"
            f"Specify which device to use with one of:\n"
            f"  1. config.yaml:   device_serial: \"{devices[0]}\"\n"
            f"  2. env var:       WINGMAN_DEVICE_SERIAL={devices[0]} python -m wingman\n"
            f"  3. CLI flag:      python -m wingman --device {devices[0]}"
        )

    def _verify_connection(self):
        result = subprocess.run(
            self.prefix + ["get-state"],
            capture_output=True, text=True, timeout=5,
        )
        if result.stdout.strip() != "device":
            sys.exit(f"ERROR: Device {self.serial} is not responding. Run: adb devices")
        logging.info(f"ADB connected: {self.serial}")

    def screenshot(self, save_path: str = None) -> Image.Image:
        """Capture a screenshot and return as PIL Image."""
        raw = subprocess.run(
            self.prefix + ["exec-out", "screencap", "-p"],
            capture_output=True, timeout=10,
        )
        if raw.returncode != 0:
            raise RuntimeError(f"Screenshot failed: {raw.stderr.decode()}")

        img = Image.open(BytesIO(raw.stdout))

        if save_path:
            img.save(save_path)
            logging.debug(f"Screenshot saved: {save_path}")

        return img

    def swipe(self, sx: int, sy: int, ex: int, ey: int, duration_ms: int = 400):
        """Execute a swipe gesture via ADB input."""
        cmd = self.prefix + [
            "shell", "input", "swipe",
            str(sx), str(sy), str(ex), str(ey), str(duration_ms),
        ]
        subprocess.run(cmd, timeout=5)
        logging.debug(f"Swipe: ({sx},{sy}) -> ({ex},{ey}) in {duration_ms}ms")

    def tap(self, x: int, y: int):
        """Execute a tap at coordinates."""
        cmd = self.prefix + ["shell", "input", "tap", str(x), str(y)]
        subprocess.run(cmd, timeout=5)
        logging.debug(f"Tap: ({x},{y})")

    def double_tap(self, x: int, y: int, interval: float = 0.08):
        """Double-tap to zoom — works universally on photo viewers."""
        self.tap(x, y)
        time.sleep(interval)
        self.tap(x, y)
        logging.debug(f"Double-tap: ({x},{y}) interval={interval:.3f}s")
