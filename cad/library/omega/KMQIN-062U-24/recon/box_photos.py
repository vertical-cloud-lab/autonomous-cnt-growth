"""Measure the molded plug's marking-face and side details on two near-frontal photos of a mated plug and
SMPW-K-F jack seen through the window of Omega's box (P5a, P5b: eBay listing photos, cited by URL in
part.yaml, downloaded to /tmp and never committed).

Scale and origin come from the drawings, not from the photo: the jack's clip hole (S3: 7.16 mm from its
face) and the plug's clip hole (S4: 4.826 mm from its face) are 11.99 mm apart when the faces touch, so
px/mm = hole spacing / 11.99 and every position is 4.826 + (x - x_plug_hole) / scale mm back from the
plug's mating face. A seating gap g would shrink the scale by g / 11.99 (0.3 mm at 10 mm for g = 0.35).

    python recon/box_photos.py /tmp/box  [writes recon/fits/box_photos.json]
"""
import json, sys, urllib.request
from pathlib import Path
import numpy as np, cv2
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158 Safari/537.36"}
SPACING = 7.16 + 4.826           # mm between the clip holes of the mated pair (S3 + S4)
VIEWS = {
    "P5a": dict(url="https://i.ebayimg.com/images/g/q3QAAOSwJsFnXI6e/s-l1600.jpg",
                listing="https://www.ebay.com/itm/156580459170", what="KMQXL-062U-6 in its box (label QC# PL 061114)",
                roi=(250, 800, 0, 1000), bands={"ribs (lower edge)": (480, 503), "upper panel": (300, 335),
                                                  "mid panel": (340, 360)}),
    "P5b": dict(url="https://i.ebayimg.com/images/g/90YAAOSwy5ZXCu98/s-l1600.jpg",
                listing="https://www.ebay.com/itm/232326727125", what="KMQXL-062U-24 in its box (label QC# PL 112715)",
                roi=(0, 600, 0, 1000), bands={"ribs (upper edge)": (190, 205), "upper panel": (215, 245),
                                               "lower panel": (330, 360)}),
}


def holes(gray):
    """(jack hole, plug hole) centers: the two strongest circles left to right of the right size."""
    cs = cv2.HoughCircles(cv2.medianBlur(gray, 5), cv2.HOUGH_GRADIENT, dp=1, minDist=60, param1=120,
                          param2=18, minRadius=8, maxRadius=60)[0]
    big = [c for c in cs[:8] if c[2] > 28]           # brass eyelet in the jack
    small = [c for c in cs[:8] if 14 < c[2] <= 24]   # plain hole in the plug
    jack = min(big, key=lambda c: c[0]); plug = min((c for c in small if c[0] > jack[0]), key=lambda c: c[0])
    return jack, plug


def measure(name, v, folder):
    f = folder / f"{name}.jpg"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(v["url"], headers=UA), timeout=60).read())
    r = v["roi"]
    im = cv2.imread(str(f))[r[0]:r[1], r[2]:r[3]]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    jack, plug = holes(g)
    s = float(np.hypot(plug[0] - jack[0], plug[1] - jack[1]) / SPACING)
    mm = lambda x: float(4.826 + (x - float(plug[0])) / s)
    out = dict(url=v["url"], listing=v["listing"], what=v["what"], px_per_mm=round(s, 2),
               jack_hole_px=[round(float(c), 1) for c in jack[:2]], plug_hole_px=[round(float(c), 1) for c in plug[:2]],
               plug_hole_d_mm=round(2 * float(plug[2]) / s, 2), bands={})
    # mating line: darkest column between the holes (mid-height band)
    yb = int(plug[1]) - 40, int(plug[1]) + 40
    x0, x1 = int(jack[0]) + 45, int(plug[0]) - 25
    prof = g[yb[0]:yb[1], x0:x1].astype(float).mean(0)
    out["mating_line_mm"] = round(mm(x0 + int(np.argmin(prof))), 2)
    gb = cv2.GaussianBlur(g.astype(np.float32), (3, 3), 0)
    for bn, (ya, yb2) in v["bands"].items():
        p = gb[ya:yb2, :].mean(0)
        a, b = int(plug[0] - 6 * s), min(len(p) - 1, int(plug[0] + 12 * s))
        q = p[a:b]; d = np.gradient(q)
        pk, _ = find_peaks(np.abs(d), height=4, distance=3)
        rec = {"edges_mm": [round(mm(a + i), 2) for i in pk]}
        if "ribs" in bn:
            mx, _ = find_peaks(q, distance=6, prominence=4)
            rec["rib_crests_mm"] = [round(mm(a + i), 2) for i in mx if mm(a + i) > 9.8]
        out["bands"][bn] = rec
    return out


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/box"); folder.mkdir(parents=True, exist_ok=True)
    res = {k: measure(k, v, folder) for k, v in VIEWS.items()}
    crests = [c for r in res.values() for b in r["bands"].values() for c in b.get("rib_crests_mm", [])]
    res["note"] = ("positions in mm back from the plug's mating face; rib crests are the bright side of each rib, "
                   "so they shift with the light by about 0.2 mm; 15.6 to 16 mm is the box window's edge")
    res["crests_all"] = sorted(crests)
    out = HERE / "fits" / "box_photos.json"
    out.write_text(json.dumps(res, indent=1))
    for k in VIEWS:
        r = res[k]
        print(k, "scale", r["px_per_mm"], "px/mm; mating line at", r["mating_line_mm"], "mm; plug hole d",
              r["plug_hole_d_mm"])
        for bn, b in r["bands"].items():
            print("   ", bn, b)
    print("wrote", out)


if __name__ == "__main__":
    main()
