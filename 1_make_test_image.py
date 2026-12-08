"""
STEP 1: This file creates a test image.

It makes a normal blue square picture (test.png).
Then it adds a small hidden piece of text AFTER the real end of
the picture data. The picture still opens completely normally in
any photo viewer -- this hidden text is invisible to normal apps.

Run this file first.
"""

from PIL import Image

# Make a simple blue square picture
img = Image.new("RGB", (200, 200), color=(70, 130, 180))
img.save("test.png", format="PNG")
print("Created test.png (a normal blue square)")

# Add hidden text after the real end of the picture
hidden_text = b"\n#!DEMO_EXEC#echo Hello, this is the hidden part"
with open("test.png", "ab") as f:
    f.write(hidden_text)

print("Added hidden text after the end of the picture")
print("Done! test.png still opens like a normal picture.")
