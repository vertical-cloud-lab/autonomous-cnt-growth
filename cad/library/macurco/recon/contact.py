import subprocess, sys, json
from pathlib import Path
from PIL import Image, ImageDraw
vid = Path(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vid)]).decode().strip())
out = Path("/tmp/frames") / vid.stem / "contact"; out.mkdir(parents=True, exist_ok=True)
ims = []
for i in range(n):
    t = (i + 0.5) * dur / n
    f = out / f"t{t:07.2f}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale='if(gt(iw,ih),480,-2)':'if(gt(iw,ih),-2,480)'", str(f)], check=True)
    ims.append((t, Image.open(f).convert("RGB")))
w = max(im.size[0] for _, im in ims); h = max(im.size[1] for _, im in ims)
cols = 8 if w < h else 6
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 16)), "white"); d = ImageDraw.Draw(sheet)
for k, (t, im) in enumerate(ims):
    x, y = (k % cols) * w, (k // cols) * (h + 16)
    sheet.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f"{vid.stem} t={t:.1f}s", fill="black")
sheet.thumbnail((2400, 2400)); sheet.save(f"/tmp/frames/{vid.stem}_contact.jpg", quality=88)
print(vid.stem, dur, sheet.size)
