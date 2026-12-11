"""Contact sheet of the 18 KF/ISO renders (our CadQuery models, not photos): kf_recon/renders_sheet.png."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LIB = HERE.parent
PARTS = ["QF16-075-C", "QF25-100-C", "QF40-150-C", "QF50-200-C", "QF-SSC-ALM", "QF40XVC100",
         "QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV", "QF50-200-SRV", "QF63-SAVR", "QF40-150-SB",
         "QF25XQF16", "QF40XQF25", "QF50XQF40", "QF40-150-6X", "QF50-200-T", "MH-QF-B24"]
W, H, LAB = 400, 300, 30
COLS = 6
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
except OSError:
    font = small = ImageFont.load_default()
rows = (len(PARTS) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * W, rows * (H + LAB) + 40), "white")
d = ImageDraw.Draw(sheet)
for k, pn in enumerate(PARTS):
    im = Image.open(LIB / pn / "render.png").convert("RGB")
    im.thumbnail((W - 10, H - 10), Image.LANCZOS)
    x0, y0 = (k % COLS) * W, (k // COLS) * (H + LAB)
    sheet.paste(im, (x0 + (W - im.width) // 2, y0 + (H - im.height) // 2))
    tw = d.textlength(pn, font=font)
    d.text((x0 + (W - tw) / 2, y0 + H), pn, fill=(20, 20, 20), font=font)
note = "Kurt J. Lesker KF and ISO hardware: CadQuery reconstructions (renders, not photos), one per part"
d.text((10, rows * (H + LAB) + 10), note, fill=(60, 60, 60), font=small)
sheet.save(HERE / "renders_sheet.png", optimize=True)
print(sheet.size, (HERE / "renders_sheet.png").stat().st_size)
