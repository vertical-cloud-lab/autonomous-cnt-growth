import sys
from PIL import Image, ImageDraw, ImageFont
def gridcrop(src, box, out, step=50, scale=1.0, label_every=100):
    im = Image.open(src).convert('RGB')
    crop = im.crop(box)
    if scale != 1.0:
        crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(crop)
    try: f = ImageFont.truetype('DejaVuSans.ttf', 13)
    except OSError: f = None
    x0, y0, x1, y1 = box
    for x in range((x0 // step + 1) * step, x1, step):
        X = (x - x0) * scale
        major = x % label_every == 0
        d.line([(X, 0), (X, crop.height)], fill=(255, 0, 0) if major else (255, 170, 170), width=1)
        if major: d.text((X + 2, 2), str(x), fill=(255, 0, 0), font=f)
    for y in range((y0 // step + 1) * step, y1, step):
        Y = (y - y0) * scale
        major = y % label_every == 0
        d.line([(0, Y), (crop.width, Y)], fill=(0, 0, 255) if major else (170, 170, 255), width=1)
        if major: d.text((2, Y + 2), str(y), fill=(0, 0, 255), font=f)
    crop.save(out, quality=88)
if __name__ == '__main__':
    a = sys.argv
    gridcrop(a[1], tuple(int(v) for v in a[2:6]), a[6], int(a[7]), float(a[8]), int(a[9]))
