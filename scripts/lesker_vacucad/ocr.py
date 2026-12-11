#!/usr/bin/env python3
"""OCR the current display :99 and print words (with screen-center coords) matching a regex.
usage: ocr.py REGEX [--all] [--box x0 y0 x1 y1]"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DISPLAY", ":99")
from xshot import grab
from PIL import Image
import pytesseract
args = sys.argv[1:]
box = None
if "--box" in args:
    i = args.index("--box"); box = tuple(int(a) for a in args[i+1:i+5]); del args[i:i+5]
show_all = "--all" in args
args = [a for a in args if a != "--all"]
pat = re.compile(args[0] if args else ".", re.I)
w, h, rows = grab()
stride = 3 * w + 1
img = Image.frombytes("RGB", (w, h), b"".join(rows[r*stride+1:(r+1)*stride] for r in range(h)))
ox = oy = 0
if box:
    img = img.crop(box); ox, oy = box[0], box[1]
# upscale x2 for better OCR of small UI text
big = img.resize((img.width*2, img.height*2), Image.LANCZOS)
d = pytesseract.image_to_data(big, output_type=pytesseract.Output.DICT)
lines = {}
for i, t in enumerate(d["text"]):
    t = t.strip()
    if not t: continue
    x = ox + (d["left"][i] + d["width"][i]/2)/2; y = oy + (d["top"][i] + d["height"][i]/2)/2
    key = (d["block_num"][i], d["par_num"][i], d["line_num"][i])
    lines.setdefault(key, []).append((t, int(x), int(y)))
for key, words in lines.items():
    text = " ".join(w[0] for w in words)
    if show_all or pat.search(text):
        print(f"[{words[0][1]},{words[0][2]}] {text}")
        if not show_all:
            for t, x, y in words:
                if pat.search(t): print(f"    -> '{t}' at ({x},{y})")
