# Image Safety Checker

A tool that scans picture files (PNG, JPEG, GIF, BMP, SVG) for hidden
or suspicious content, such as:
- Hidden data appended after a file's real end
- Dangerous auto-running scripts hidden in SVG files

## How to use
1. Download `ImageSafetyChecker.exe`
2. Double-click it to run (Windows may show a security warning — see below)
3. Click "Choose a Picture to Check" and select any image

## Note on the security warning
Since this .exe isn't digitally signed, Windows may show a blue
"Windows protected your PC" screen when you first run it. This is
normal for small/independent programs. Click "More info", then
"Run anyway" to proceed.

## Files included
- `3_detector.py` — the core detection logic
- `7_image_checker_modern.py` — GUI version
- `8_image_checker_advanced.py` — advanced version with batch scanning
- `ImageSafetyChecker.exe` — ready-to-run Windows program
