"""Whole image (or region) downscaled with a labeled grid in ORIGINAL pixel coordinates. usage: gridfull.py img out step maxw [x0 y0 x1 y1]"""
import sys
from PIL import Image, ImageDraw, ImageFont
f, out, step, maxw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(f).convert('RGB')
if len(sys.argv) > 8:
    x0, y0, x1, y1 = map(int, sys.argv[5:9])
else:
    x0, y0, x1, y1 = 0, 0, im.size[0], im.size[1]
im = im.crop((x0, y0, x1, y1))
s = min(1.0 * maxw / (x1 - x0), 1.0 * maxw / (y1 - y0)) if maxw else 1.0
im = im.resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.LANCZOS)
d = ImageDraw.Draw(im)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
for g in range((x0 // step + 1) * step, x1, step):
    X = (g - x0) * s; d.line([(X, 0), (X, im.size[1])], fill=(255, 0, 255) if g % (2 * step) == 0 else (0, 220, 255), width=1)
    d.text((X + 2, 2), str(g), fill=(255, 0, 255), font=font)
for g in range((y0 // step + 1) * step, y1, step):
    Y = (g - y0) * s; d.line([(0, Y), (im.size[0], Y)], fill=(255, 0, 255) if g % (2 * step) == 0 else (0, 220, 255), width=1)
    d.text((2, Y + 2), str(g), fill=(255, 0, 255), font=font)
im.save(out); print(out, im.size, round(s, 3))
