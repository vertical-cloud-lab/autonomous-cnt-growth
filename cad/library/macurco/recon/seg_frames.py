"""Extract frames from a video segment at a given fps, score sharpness (variance of Laplacian), write a contact sheet."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
vid, t0, t1, fps, tag = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
out = Path("/tmp/frames") / Path(vid).stem / tag; out.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", vid, "-vf", f"fps={fps}", "-q:v", "2", str(out / "f%04d.jpg")], check=True)
fs = sorted(out.glob("f*.jpg")); rows = []
for i, f in enumerate(fs):
    g = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE)
    s = cv2.Laplacian(cv2.resize(g, None, fx=0.5, fy=0.5), cv2.CV_64F).var()
    t = t0 + i / fps
    nf = out / f"t{t:07.2f}.jpg"; f.rename(nf); rows.append((t, s, nf))
with open(out / "sharpness.tsv", "w") as fh:
    for t, s, nf in rows: fh.write(f"{t:.2f}\t{s:.1f}\t{nf.name}\n")
thumbs = rows[:: max(1, len(rows) // 30)][:30]
ims = [Image.open(nf).convert("RGB") for _, _, nf in thumbs]
for im in ims: im.thumbnail((400, 400))
w = max(i.size[0] for i in ims); h = max(i.size[1] for i in ims); cols = 6 if w > h else 10
sheet = Image.new("RGB", (cols * w, ((len(ims) + cols - 1) // cols) * (h + 14)), "white"); d = ImageDraw.Draw(sheet)
for k, ((t, s, _), im) in enumerate(zip(thumbs, ims)):
    x, y = (k % cols) * w, (k // cols) * (h + 14); sheet.paste(im, (x, y + 14)); d.text((x + 2, y + 1), f"t={t:.1f} s={s:.0f}", fill="black")
sheet.thumbnail((2400, 2400)); sheet.save(f"/tmp/frames/{Path(vid).stem}_{tag}.jpg", quality=85)
print(tag, len(rows), "frames; sharpness median", np.median([r[1] for r in rows]).round(1))
