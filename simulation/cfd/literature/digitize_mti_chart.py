"""Digitize MTI's OTF-1200X-S "Temp. Distribution" chart into mti_profile_digitized.csv.

Source image (MTI's, not committed here; downloaded to /tmp at run time):
  https://cdn.shopify.com/s/files/1/0638/4664/6008/files/Temp._Distribution_OTF-1200X-S.jpg?v=1706135241
linked from the "Uniform Temp zone" row of https://mtixtl.com/products/otf-1200x-s (fetched 2026-12-11).

Method: y from the nine 50 degC gridlines (least squares, residual < 0.9 degC); x from the five
labeled markers at 6, 7, 9, 13, 15 cm (residual < 0.02 cm). Each curve is traced by color
(magenta, navy) column by column; the value at a station is the mean line row within +/- 0.15 cm.
Printed labels override the trace at 6, 7, 9, 13, 15 cm. x_mm_from_center = (chart_cm - 10.5) * 10:
the drawn curves are mirror-symmetric about chart position 10.5 cm (equal end values; 6 and 15 cm
both labeled 593.5 and 443), so 10.5 cm is taken as the heated-zone center (+/- 5 mm if MTI meant 10 cm).
Setpoints (600 and 450 degC) are inferred, not printed on the chart.

Usage: python digitize_mti_chart.py [out.csv]   (needs Pillow)
"""
import sys
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image

URL = ("https://cdn.shopify.com/s/files/1/0638/4664/6008/files/"
       "Temp._Distribution_OTF-1200X-S.jpg?v=1706135241")
GRID_ROWS = [180.0, 237.0, 291.0, 348.0, 403.0, 460.0, 514.0, 571.0, 626.0]  # 600..200 degC
GRID_T = [600, 550, 500, 450, 400, 350, 300, 250, 200]
MARKER_CM = [6, 7, 9, 13, 15]
MARKER_PX = [489.0, 551.5, 673.0, 920.5, 1044.5]  # red marker centroids (pixel columns)
LABELS = {600: {6: 593.5, 7: 595.3, 9: 596.3, 13: 596.1, 15: 593.5},
          450: {6: 443.0, 7: 444.8, 9: 446.1, 13: 445.9, 15: 443.0}}


def linfit(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return my - b * mx, b


def main(out):
    tmp = Path(tempfile.mkdtemp()) / "chart.jpg"
    urllib.request.urlretrieve(URL, tmp)
    im = Image.open(tmp).convert("RGB"); px = im.load()
    ta, tb = linfit(GRID_ROWS, GRID_T)
    xa, xb = linfit(MARKER_PX, MARKER_CM)
    T = lambda r: ta + tb * r
    col_of = lambda cm: (cm - xa) / xb
    curves = {600: (lambda c: c[0] > 150 and c[2] > 150 and c[1] < 150, 150, 260),
              450: (lambda c: c[2] > 80 and c[0] < 110 and c[1] < 110, 320, 420)}
    rows_out = []
    for sp, (test, ylo, yhi) in curves.items():
        for cm in range(1, 21):
            xc = col_of(cm); vals = []
            for x in range(int(xc - 0.15 / xb), int(xc + 0.15 / xb) + 1):
                ys = [y for y in range(ylo, yhi) if test(px[x, y])]
                if ys and max(ys) - min(ys) <= 4:  # skip columns crossed by label text or markers
                    vals.append(sum(ys) / len(ys))
            xmm = (cm - 10.5) * 10
            if cm in LABELS[sp]:
                rows_out.append((xmm, LABELS[sp][cm], sp, 0.1,
                                 f"printed label at chart {cm} cm"))
            elif vals:
                unc = 1.5 if 5 <= cm <= 16 else 2.0
                rows_out.append((xmm, round(T(sum(vals) / len(vals)), 1), sp, unc,
                                 f"traced line at chart {cm} cm ({len(vals)} px columns)"))
    with open(out, "w") as f:
        f.write("x_mm_from_center,T_C,setpoint_C,uncertainty_C,note\n")
        for r in rows_out:
            f.write("%.0f,%.1f,%d,%.1f,%s\n" % r)
    print(f"wrote {len(rows_out)} rows to {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "mti_profile_digitized.csv")
