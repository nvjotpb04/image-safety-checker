"""
STEP 3: This file checks if an image is suspicious.

It does NOT run anything hidden. It just looks and reports.
This is the safe, defensive tool.

It can check two kinds of files:
  - PNG/JPG pictures (checks for hidden data after the real end)
  - SVG pictures (checks for dangerous script code)

Run this file with an image file name as input.
Example: python 3_detector.py test.png
"""

import sys
import re

PNG_END_MARKER = b"IEND\xaeB`\x82"
JPEG_END_MARKER = b"\xff\xd9"

if len(sys.argv) != 2:
    print("Please tell me which file to check.")
    print("Example: python 3_detector.py test.png")
    sys.exit()

filename = sys.argv[1]

with open(filename, "rb") as f:
    data = f.read()

print(f"\nChecking file: {filename}")
print("-" * 40)

is_suspicious = False
reasons = []

# Check 1: is this an SVG file? (SVGs are text, not pictures-data)
text_start = data.lstrip()
if text_start.startswith(b"<?xml") or text_start.startswith(b"<svg"):
    print("This is an SVG file (a text-based picture format).")
    text = data.decode(errors="ignore")

    if re.search(r"<script", text, re.IGNORECASE):
        is_suspicious = True
        reasons.append("Contains a <script> tag -- can run code in a browser")

    if re.search(r"onload\s*=|onclick\s*=|onerror\s*=", text, re.IGNORECASE):
        is_suspicious = True
        reasons.append("Contains an event like onload= -- runs automatically when opened")

# Check 2: is this a PNG? Check for hidden data after the real end
elif data.startswith(b"\x89PNG"):
    print("This is a PNG picture file.")
    end_position = data.find(PNG_END_MARKER)
    if end_position != -1:
        real_end = end_position + len(PNG_END_MARKER)
        extra_bytes = len(data) - real_end
        if extra_bytes > 0:
            is_suspicious = True
            reasons.append(f"Has {extra_bytes} extra bytes hidden after the real end of the picture")

# Check 3: is this a JPEG? Check for hidden data after the real end
elif data.startswith(b"\xff\xd8"):
    print("This is a JPEG picture file.")
    end_position = data.find(JPEG_END_MARKER)
    if end_position != -1:
        real_end = end_position + len(JPEG_END_MARKER)
        extra_bytes = len(data) - real_end
        if extra_bytes > 0:
            is_suspicious = True
            reasons.append(f"Has {extra_bytes} extra bytes hidden after the real end of the picture")

else:
    print("Unknown file type -- cannot check this one.")

# Final verdict
print("-" * 40)
if is_suspicious:
    print("RESULT: SUSPICIOUS")
    print("\nWhy:")
    for reason in reasons:
        print(f"  - {reason}")
else:
    print("RESULT: CLEAN (nothing suspicious found)")
print()
