"""
STEP 4 (optional): This makes two SVG picture files to test with.

One has a hidden script that runs automatically (dangerous_test.svg).
One is totally normal with nothing hidden (clean_test.svg).

Run this file to create both.
"""

dangerous_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" onload="alert('hello')">
  <rect width="100" height="100" fill="red"/>
</svg>
"""

clean_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
  <rect width="100" height="100" fill="blue"/>
</svg>
"""

with open("dangerous_test.svg", "w") as f:
    f.write(dangerous_svg)
print("Created dangerous_test.svg (has a hidden auto-running script)")

with open("clean_test.svg", "w") as f:
    f.write(clean_svg)
print("Created clean_test.svg (completely normal, nothing hidden)")
