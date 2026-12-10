"""Side print of the GD-6 (left side wall): find the printed lines in Macurco's GD-6 side photo and place them on the
model's tapered wall through that photo's fitted camera (validation/photos.json, silhouette fit).

    python -I recon/val_photo_side_print.py /tmp/src/img/2018_07_GD-6-Side-View-UL-Listing-1.jpg

The photo (474 x 338, Macurco's site, see sources.yaml) is read as data only and never committed. Step 1 finds the
light print on the dark wall and splits it into line bands across the depth (image x) and runs along the height
(image y). Step 2 is the transcription: each run was read at 4x and matched to its text by hand (ITEMS below, with
the run's pixel box). Step 3 back-projects each box's corners onto the left wall plane, x = -(W(z)/2) with the
cover's linear taper, and writes the center, width (along -Y) and height (up the wall) in the part frame.
Output: validation/side_print.json, copied into SIDE_PRINT in ../GD-6/build.py.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TARGET = np.array([0.0, 0.0, 27.0])
CAM = dict(az=-88.12, el=0.89, roll=0.6, f=4161.9, px_per_mm=2.5937, offset=(9.97, -0.3))   # photos.json, silhouette fit
WF, WB, D, ZB = 77.4, 82.0, 53.975, 15.875                                                   # build.py envelope
REGION = (222, 286, 22, 312)                                                                 # side wall in the photo
ITEMS = [   # (text, weight, image x0, x1 across the depth, y0, y1 along the height): runs from step 1, read at 4x
    ("MACURCO", "bold", 269.5, 277.5, 39, 68),   # the trademark sign (y 69-74, top) is left out
    ("GD-6", "bold", 269.5, 277.5, 80, 105),
    ("DETECTOR, CONTROLLER AND TRANSDUCER.", "bold", 260, 265, 39, 167),
    ("FOR COMBUSTIBLE GAS DETECTION ONLY.", "bold", 253, 259, 39, 158),
    ("NOT SUITABLE FOR HAZARDOUS LOCATIONS.", "bold", 245, 251, 39, 164),
    ("RATED FOR 12 TO 48 VDC (3.0 W MAX.).", "bold", 236, 243, 39, 144),
    ("12 TO 24 VAC (47 TO 63 HZ, 5VA MAX.). USE CLASS 2 POWER SUPPLY ONLY.", "bold", 229, 234, 39, 252),
    ("CE", "regular", 266, 278, 163, 181),
    ("ETL LISTED", "bold", 260, 265, 205, 243),
    ("Conforms to Std. UL", "regular", 253, 259, 195, 255),
    ("2075 and ULC S588", "regular", 245, 251, 195, 255),
    ("Methane (NG) Only", "regular", 236, 243, 195, 253),
    ("Intertek", "bold", 240, 245, 271, 297),
    ("4006280", "bold", 232, 237, 269, 297),
]
ETL_RING = (250.0, 277.5, 271.0, 297.0)   # image x0, x1, y0, y1 of the ring


def cam_axes(az, el, roll):
    a, e = np.radians(az), np.radians(el)
    cdir = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    fwd = -cdir
    right = np.cross(fwd, [0.0, 1.0, 0.0]); right /= np.linalg.norm(right)
    upo = np.cross(right, fwd)
    r = np.radians(roll)
    right, upo = np.cos(r) * right + np.sin(r) * upo, -np.sin(r) * right + np.cos(r) * upo
    return np.stack([right, -upo, fwd]), cdir


def find_runs(img):
    x0, x1, y0, y1 = REGION
    reg = img[y0:y1, x0:x1]
    gray, sat = reg.mean(2), reg.max(2) - reg.min(2)
    ink = (gray > np.median(gray) + 45) & (sat < 110)          # light print on the dark wall
    col = ink.sum(0)
    bands, start = [], None
    for i, c in enumerate(col):
        if c > 0 and start is None:
            start = i
        if (c == 0 or i == len(col) - 1) and start is not None:
            bands.append((x0 + start, x0 + i)); start = None
    print("ink columns (x: count):", {x0 + i: int(c) for i, c in enumerate(col) if c})
    return ink


def refine(ink, a, b, ya, yb, frac=0.3):
    """Across-the-depth extent of one line: the contiguous columns around its peak whose ink count (within the line's
    own run along the height) is above frac of the peak, with linear sub-pixel edges. The band edges from step 1 include
    anti-aliasing and the neighbors' bleed, so they overstate the letter height (the pitch is only about 7.6 px)."""
    x0, _, y0, _ = REGION
    lo, hi = int(a) - 3, int(np.ceil(b)) + 3
    prof = ink[ya - y0:yb - y0 + 1, lo - x0:hi - x0 + 1].sum(0).astype(float)
    ka, kb = int(np.floor(a)) - lo, int(np.ceil(b)) - lo          # the peak must lie in the line's own band
    k = ka + int(np.argmax(prof[ka:kb + 1])); thr = frac * prof[k]
    i = k
    while i > 0 and prof[i - 1] >= thr:
        i -= 1
    j = k
    while j < len(prof) - 1 and prof[j + 1] >= thr:
        j += 1
    left = lo + i - (0.5 if i == 0 else (prof[i] - thr) / max(prof[i] - prof[i - 1], 1e-9)) + 0.5
    right = lo + j + (0.5 if j == len(prof) - 1 else (prof[j] - thr) / max(prof[j] - prof[j + 1], 1e-9)) - 0.5
    return left, right


def main(photo):
    img = np.asarray(Image.open(photo).convert("RGB")).astype(float)
    h, w = img.shape[:2]
    ink = find_runs(img)
    R, cdir = cam_axes(CAM["az"], CAM["el"], CAM["roll"])
    f, du, dv = CAM["f"], *CAM["offset"]
    C = TARGET + f / CAM["px_per_mm"] * cdir
    t = (WB - WF) / 2 / (D - ZB)
    n, c = np.array([1.0, 0.0, -t]), -WF / 2 - D * t            # left wall: n . X = c

    def hit(u, v):
        dw = R.T @ np.array([(u - w / 2 - du) / f, (v - h / 2 - dv) / f, 1.0])
        return C + (c - n @ C) / (n @ dw) * dw

    out = []
    for text, kind, a, b, ya, yb in ITEMS:
        ra, rb = refine(ink, a, b, ya, yb, frac=0.15 if any(ch.islower() for ch in text) else 0.3)   # thin ascenders
        P = [hit(u, v) for u in (ra, rb) for v in (ya - 0.5, yb + 0.5)]
        ys, zs = [p[1] for p in P], [p[2] for p in P]
        out.append(dict(text=text, weight=kind, band_px=[a, b], refined_px=[round(ra, 2), round(rb, 2)],
                        y=round((max(ys) + min(ys)) / 2, 2), z=round((max(zs) + min(zs)) / 2, 2),
                        w=round(max(ys) - min(ys), 2), h=round((max(zs) - min(zs)) * np.sqrt(1 + t * t), 2)))
    a, b, ya, yb = ETL_RING
    cen, top, bot = hit((a + b) / 2, (ya + yb) / 2), hit(b, (ya + yb) / 2), hit(a, (ya + yb) / 2)
    l, r = hit((a + b) / 2, ya), hit((a + b) / 2, yb)
    ring = dict(y=round(float(cen[1]), 2), z=round(float(cen[2]), 2), d_up_wall=round(float((top[2] - bot[2]) * np.sqrt(1 + t * t)), 2),
                d_along_y=round(float(l[1] - r[1]), 2))
    res = dict(photo="2018_07_GD-6-Side-View-UL-Listing-1.jpg (photo-7)", camera=CAM, wall_taper=round(t, 5),
               uncertainty_mm="+/-0.4 (one photo pixel at 2.59 px/mm)", items=out, etl_ring=ring,
               left_out=["one French line above 'ETL LISTED' (image y 208-258, x 269-278): too blurred to transcribe",
                         "the trademark sign after MACURCO", "the small 'c' and 'us' beside the ETL ring"])
    (HERE / "validation" / "side_print.json").write_text(json.dumps(res, indent=1) + "\n")
    for o in out:
        print(o)
    print("ETL ring", ring)


if __name__ == "__main__":
    main(sys.argv[1])
