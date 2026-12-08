"""
STEP 2: This file pretends to be a badly-made picture viewer.

A REAL picture viewer would NEVER do this. We wrote this one on
purpose, badly, just so you can SEE what "a hidden thing running"
actually looks like, in a safe and harmless way.

Run this file after Step 1. It needs the image file name as input.
Example: python 2_unsafe_viewer.py test.png
"""

import subprocess
import sys
from PIL import Image

MARKER = b"#!DEMO_EXEC#"

if len(sys.argv) != 2:
    print("Please tell me which image file to open.")
    print("Example: python 2_unsafe_viewer.py test.png")
    sys.exit()

filename = sys.argv[1]

# Open it like a normal picture first
img = Image.open(filename)
print(f"Opened {filename} as a picture. Size: {img.size}")

# Now the "bad" part: read the raw file and look for our hidden marker
with open(filename, "rb") as f:
    raw_data = f.read()

position = raw_data.find(MARKER)

if position == -1:
    print("No hidden marker found. This file is not rigged.")
else:
    hidden_command = raw_data[position + len(MARKER):].decode()
    print("\nFOUND a hidden command! Running it now...")
    print("-" * 40)
    subprocess.run(hidden_command, shell=True)
    print("-" * 40)
    print("\nThat's what happened. A real virus would do something")
    print("harmful here instead of just saying hello.")
