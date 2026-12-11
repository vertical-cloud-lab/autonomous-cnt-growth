#!/usr/bin/env python3
"""Screenshot display :99 -> PNG; optional crop box and scale for viewing.
usage: shot.py out.png [x0 y0 x1 y1] [--scale 0.6]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DISPLAY", ":99")
from xshot import grab
from PIL import Image
args = sys.argv[1:]
scale = 1.0
if "--scale" in args:
    i = args.index("--scale"); scale = float(args[i+1]); del args[i:i+2]
out = args[0]
w, h, rows = grab()
stride = 3 * w + 1
img = Image.frombytes("RGB", (w, h), b"".join(rows[r*stride+1:(r+1)*stride] for r in range(h)))
if len(args) >= 5:
    img = img.crop(tuple(int(a) for a in args[1:5]))
if scale != 1.0:
    img = img.resize((int(img.width*scale), int(img.height*scale)), Image.LANCZOS)
img.save(out)
print(f"{out}: {img.width}x{img.height}")
