# 🛡️ Image Safety Checker

A tool that scans picture files (PNG, JPEG, GIF, BMP, and SVG) for hidden or suspicious content — without ever running anything inside the file.

## What This Project Does

A normal picture file can't run anything by itself — it's just colors and shapes. But attackers have real ways to hide dangerous content inside what looks like an ordinary image:

1. **Hidden data appended after the file's real end** — PNG, JPEG, GIF, and BMP files all have an official "end of picture" marker. A careless application might read past that marker and accidentally run whatever is hidden there.
2. **Auto-running code inside SVG files** — SVG is a text-based picture format that can legitimately contain small scripts (like `onload="..."`). This isn't a bug, it's a real feature of the format being misused by attackers (commonly used for stored XSS attacks).

This project demonstrates both of these techniques safely and harmlessly, then builds a real detector that catches them — all without ever executing anything dangerous.

## Files in This Repository

| File | What it does |
|---|---|
| `1_make_test_image.py` | Creates a normal-looking picture with a harmless hidden instruction appended after its real end |
| `2_unsafe_viewer.py` | A deliberately naive demo "viewer" that reads past the normal end of a file and runs whatever it finds there (harmless — just prints a message) |
| `3_detector.py` | The core detection logic — checks PNG/JPEG files for hidden data, and SVG files for dangerous auto-run code |
| `4_make_svg_test.py` | Creates two test SVG files: one with a hidden auto-running script, one completely clean |
| `8_image_checker_advanced.py` | The full version — a graphical app supporting PNG/JPEG/GIF/BMP/SVG, batch folder scanning, scan history, and exportable reports |
| `ImageSafetyChecker.exe` | A ready-to-run Windows program — no Python installation needed |


## How to Use It

### Option 1: Just run the program (easiest)
1. Download `ImageSafetyChecker.exe`
2. Double-click it to open
3. Click **"Choose a Picture to Check"** and select any image — try `unsafe_test_picture.png` to see a real detection in action

> **Note:** Since this `.exe` isn't digitally signed, Windows may show a blue "Windows protected your PC" screen the first time you run it. This is expected for independent/small programs. Click **More info** → **Run anyway** to proceed.

### Option 2: Run it from the Python source code
1. Make sure you have [Python](https://python.org) installed
2. Install the one required library:
