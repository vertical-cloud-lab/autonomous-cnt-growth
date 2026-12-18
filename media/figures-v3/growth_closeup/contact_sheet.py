"""Contact sheet of the close-up: one frame per phase of out/closeup_all.mp4, 3 x 3 tiles of 640 x 360, each
under a strip with its phase number and name. Run after closeup.py --video:  python contact_sheet.py out"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out = Path(sys.argv[1])
d = json.loads((out / "closeup.json").read_text())
pick = {"1_coupon": 0.6, "2_heatup": 0.95, "3_gas": 0.95, "4_growth": 0.95, "5_imaging": 0.95,
        "6_termination": 0.95, "7_cooldown": 0.95, "8_pickup": 0.5, "9_indent": 0.12}
t = 0.0
STRIP = 40
sheet = Image.new("RGB", (1920, 3 * (360 + STRIP)), "white")
NAMES = ["Coupon on the heater", "Heat-up", "Gas on", "Growth", "Height imaging", "Termination", "Cool-down", "Robot pickup", "At-line indent"]
f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 26)
for i, p in enumerate(d["phases"]):
    tt = t + pick[p["key"]] * p["secs"]
    tmp = Path(f"/tmp/sheet_{i}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", str(out / "closeup_all.mp4"),
                    "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB").resize((640, 360), Image.LANCZOS)
    x, y = (i % 3) * 640, (i // 3) * (360 + STRIP)
    sheet.paste(im, (x, y + STRIP))
    dd = ImageDraw.Draw(sheet)
    dd.text((x + 12, y + 7), f"{i + 1}  {NAMES[i]}", font=f, fill=(0, 114, 178))
    t += p["secs"]
for k in (1, 2):
    ImageDraw.Draw(sheet).line((k * 640, 0, k * 640, sheet.height), fill=(200, 200, 200), width=2)
    ImageDraw.Draw(sheet).line((0, k * (360 + STRIP), 1920, k * (360 + STRIP)), fill=(200, 200, 200), width=2)
sheet.save(out / "contact_sheet.jpg", quality=85)
print("contact sheet", sheet.size)
