"""Crop an image region, upscale, and draw a labeled pixel grid in ORIGINAL image coordinates.
usage: gridcrop.py img x0 y0 x1 y1 out [step] [scale]"""
import sys
from PIL import Image, ImageDraw, ImageFont
f, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
step = int(sys.argv[7]) if len(sys.argv) > 7 else 50
im = Image.open(f).convert('RGB').crop((x0, y0, x1, y1))
s = float(sys.argv[8]) if len(sys.argv) > 8 else min(1400 / (x1 - x0), 1000 / (y1 - y0))
im = im.resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.LANCZOS)
d = ImageDraw.Draw(im)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except Exception:
    font = None
gx = (x0 // step + 1) * step
while gx < x1:
    X = (gx - x0) * s
    d.line([(X, 0), (X, im.size[1])], fill=(255, 0, 255) if gx % (step * 2) == 0 else (0, 200, 255), width=1)
    d.text((X + 2, 2), str(gx), fill=(255, 0, 255), font=font)
    gx += step
gy = (y0 // step + 1) * step
while gy < y1:
    Y = (gy - y0) * s
    d.line([(0, Y), (im.size[0], Y)], fill=(255, 0, 255) if gy % (step * 2) == 0 else (0, 200, 255), width=1)
    d.text((2, Y + 2), str(gy), fill=(255, 0, 255), font=font)
    gy += step
im.save(out)
print(im.size, "scale", round(s, 3))
