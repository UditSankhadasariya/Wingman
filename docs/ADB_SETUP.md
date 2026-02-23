# ADB Setup Guide

This guide covers how to connect your Android phone to Wingman using ADB (Android Debug Bridge). ADB is required for Wingman to take screenshots and perform swipe gestures on your device.

## Prerequisites

### Install ADB

**macOS (Homebrew):**
```bash
brew install android-platform-tools
```

**Ubuntu / Debian:**
```bash
sudo apt install adb
```

**Windows:**
Download [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools) and add to your PATH.

Verify the installation:
```bash
adb version
```

### Enable Developer Options on Your Phone

1. Open **Settings** on your Android phone
2. Go to **About Phone** (or **About Device**)
3. Find **Build Number** and tap it **7 times** rapidly
4. You should see a toast message: "You are now a developer!"

### Enable USB Debugging

1. Go to **Settings > Developer Options**
2. Toggle **USB Debugging** to **ON**
3. (Optional) Enable **Stay Awake** to keep the screen on while charging

## Connection Methods

### Option A: USB Connection (Recommended for First-Time Setup)

1. Connect your phone to your computer with a USB cable
2. On your phone, a popup will appear: **"Allow USB debugging?"**
   - Check **"Always allow from this computer"**
   - Tap **Allow**
3. Verify the connection:
   ```bash
   adb devices
   ```
   You should see output like:
   ```
   List of devices attached
   XXXXXXXXXXXXXXX    device
   ```
4. Copy the device serial (the string before `device`) and add it to your `config.yaml`:
   ```yaml
   device_serial: "XXXXXXXXXXXXXXX"
   ```

### Option B: Fully Wireless ADB (Android 11+ — Recommended, No Cable Needed)

This method requires **no USB cable at any point**. Your phone must be running Android 11 or higher.

**Step 1: Enable Wireless Debugging on your phone**
- Go to **Settings > System > Developer Options** (path may vary by manufacturer)
- Scroll to **Wireless Debugging** and toggle it **ON**
- A dialog will ask to allow wireless debugging on this network — tap **Allow**

**Step 2: Pair your computer with the phone (one-time)**
- On your phone, tap into **Wireless Debugging** settings
- Tap **"Pair device with pairing code"**
- A dialog will show a **6-digit code**, an **IP address**, and a **port** (e.g. `192.168.1.105:37123`)
- **Don't close this dialog** — on your Mac, run:
  ```bash
  adb pair 192.168.1.105:37123
  ```
- Enter the **6-digit code** when prompted
- You should see: `Successfully paired to 192.168.1.105:37123`

**Step 3: Connect**
- Go **back** to the main Wireless Debugging screen (close the pairing dialog)
- Note the **IP address & port** shown under your device name (e.g. `192.168.1.105:41235`) — this is a **different port** than the pairing one
- Run:
  ```bash
  adb connect 192.168.1.105:41235
  ```
- You should see: `connected to 192.168.1.105:41235`

**Step 4: Verify**
```bash
adb devices
```
You should see:
```
List of devices attached
192.168.1.105:41235    device
```

**Step 5: Update your code**

In `dating_auto_swiper.py`, update the `device_serial` in CONFIG:
```python
"device_serial": "192.168.1.105:41235",
```

In `test_swipe.py`, update:
```python
DEVICE_SERIAL = "192.168.1.105:41235"
```

> **Note:** Pairing is one-time per computer. You only need to repeat `adb connect` after a reboot or if the port changes. Always check the Wireless Debugging screen for the current port.

### Option C: WiFi ADB via USB (Legacy — Any Android Version)

This method works on any Android version but requires a USB cable for initial setup each session.

**Step 1: Initial setup via USB**
```bash
# Connect phone via USB first
adb devices              # verify it's connected
adb tcpip 5555           # switch device to TCP/IP mode on port 5555
```

**Step 2: Find your phone's IP address**

On your phone: **Settings > WiFi > tap your connected network > IP Address**

Or via ADB:
```bash
adb shell ip addr show wlan0 | grep "inet "
```
Look for the IP address (e.g., `192.168.1.100`).

**Step 3: Connect wirelessly**
```bash
adb connect 192.168.1.100:5555
```
You should see: `connected to 192.168.1.100:5555`

**Step 4: Disconnect USB and verify**
```bash
# Unplug the USB cable, then:
adb devices
```
You should see:
```
List of devices attached
192.168.1.100:5555    device
```

**Step 5: Update your code**

In `dating_auto_swiper.py`, update the `device_serial` in CONFIG:
```python
"device_serial": "192.168.1.100:5555",
```

> **Note:** You must repeat this process after every phone reboot or DHCP renewal.

## Verifying Your Connection

Run these commands to verify everything is working:

```bash
# Check device is connected and responsive
adb -s <your-device-serial> get-state
# Should output: device

# Take a test screenshot
adb -s <your-device-serial> shell screencap -p > test_screenshot.png

# Test a tap gesture (taps center of a 1080x2400 screen)
adb -s <your-device-serial> shell input tap 540 1200
```

## Multiple Devices

If you have multiple devices connected, you must specify which one to use:

```bash
# List all connected devices
adb devices

# Example output:
# ABCD1234         device      (USB)
# 192.168.1.100:5555  device   (WiFi)
```

Set the `device_serial` in `config.yaml` to the exact serial of the device you want Wingman to control. If only one device is connected, Wingman will auto-detect it.

## Troubleshooting

### "device unauthorized"
- A USB debugging authorization popup appeared on your phone — tap **Allow**
- If you dismissed it, disconnect and reconnect the USB cable

### "device offline"
```bash
adb kill-server
adb start-server
adb devices
```

### WiFi ADB disconnects frequently
- Make sure your phone and computer are on the **same WiFi network**
- Some routers isolate devices (AP isolation) — check your router settings
- WiFi ADB disconnects when the phone sleeps. Enable **Stay Awake** in Developer Options, or keep it charging
- Use **5GHz WiFi** instead of 2.4GHz for better stability and speed
- Keep your phone **plugged into a charger** — wireless ADB drains battery faster (and no USB to charge from)
- If disconnected, reconnect with:
  ```bash
  adb connect <phone-ip>:<port>
  ```

### Wireless Debugging port changed after reboot
- The connection port changes every time you reboot or re-toggle Wireless Debugging
- Go to **Settings > Developer Options > Wireless Debugging** and note the new port
- Reconnect with the new port:
  ```bash
  adb connect <phone-ip>:<new-port>
  ```
- Update `device_serial` in your code to match

### Wireless Debugging turned off after reboot
- On most phones, Wireless Debugging disables itself after a restart
- Re-enable it in **Developer Options > Wireless Debugging**
- You do **not** need to re-pair — just `adb connect` with the new port

### "more than one device/emulator"
- You have multiple devices connected. Specify the serial explicitly in `config.yaml`:
  ```yaml
  device_serial: "your-device-serial-here"
  ```

### "error: no devices/emulators found"
- Check the USB cable (use a data cable, not a charge-only cable)
- Ensure USB Debugging is enabled
- Try a different USB port
- Restart ADB:
  ```bash
  adb kill-server && adb start-server
  ```

## Swipe Calibration

Wingman includes a swipe testing tool to help you calibrate swipe coordinates for your specific device:

```bash
python tools/test_swipe.py
```

This interactive tool lets you test different swipe parameters and find the optimal values for your device's screen resolution.

## Security Note

USB Debugging and Wireless Debugging give full access to your device. Disable them when not in use:

1. **Settings > Developer Options > USB Debugging > OFF**
2. **Settings > Developer Options > Wireless Debugging > OFF**
3. Or disable Developer Options entirely

Wireless Debugging exposes your device to anyone on the same WiFi network. Always turn it off when you're done.
