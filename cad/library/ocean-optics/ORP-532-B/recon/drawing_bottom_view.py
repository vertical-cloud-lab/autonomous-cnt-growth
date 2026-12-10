"""Which faces the two shaded isometrics on CD_ORP-XXX show, and where the screws in them sit.

The drawing's isometrics are embedded raster images (764 x 565 at 120 ppi, each with an alpha mask), not
vectors. Both show the rear face (the receptacles in the walls' rim), so both eyes are behind the probe.
In the second, the shaft projects downward. That fits a view from below, and also a view from above with the
image turned 180 deg; the chamfer tells them apart (from below on the chamfered side an isometric sees the
chamfer face edge-on, from above on the straight side it shows as a cut corner). Each hypothesis is an
orthographic isometric of build.py's model, registered to the drawing's mask by its extents and scored by
silhouette IoU. Then the screw heads drawn on the large face are located (the centroid of their dark
outline) and compared with the model's screw positions projected on the top or the bottom face.

    python recon/drawing_bottom_view.py /path/to/CD_ORP-XXX.pdf      # writes recon/drawing_bottom_view.json

The drawing is Ocean's public customer drawing (URL in sources.yaml); its images are extracted to /tmp only.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_views as FV  # noqa: E402
from mesh import load_build, meshes  # noqa: E402

WORK = Path("/tmp/work-orp/cdimg")


def basis(d, up):
    d = np.asarray(d, float) / np.linalg.norm(d)
    up = np.asarray(up, float)
    u = up - (up @ d) * d
    u /= np.linalg.norm(u)
    r = np.cross(d, u)
    return r, u


def silhouette(V, F, r, u, s, tx, ty, shape):
    img = Image.new("L", (shape[1], shape[0]), 0)
    dr = ImageDraw.Draw(img)
    X = s * (V @ r) + tx
    Y = -s * (V @ u) + ty
    for f in F:
        dr.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(img) > 127


def register(V, r, u, mask_pts):
    xp, yp = V @ r, -(V @ u)
    yy, xx = mask_pts
    sx = (xx.max() - xx.min()) / (xp.max() - xp.min())
    sy = (yy.max() - yy.min()) / (yp.max() - yp.min())
    s = 0.5 * (sx + sy)
    return s, xx.min() - s * xp.min(), yy.min() - s * yp.min(), sx, sy


def outline_centroid(g, px, py):
    x0, y0 = int(px) - 21, int(py) - 15
    win = g[y0:y0 + 30, x0:x0 + 42]
    m = win < np.median(win) - 8
    yy, xx = np.nonzero(m)
    return float(xx.mean() + x0), float(yy.mean() + y0), int(xx.max() - xx.min() + 1)


def main(pdf):
    WORK.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdfimages", "-png", pdf, str(WORK / "cdx")], check=True)
    b = load_build()
    ms = meshes(barrel="standard", fibers=False, markings=False, stub=1.0, tol=0.05, ang=0.3, build=b)
    V = np.vstack([m["V"] for m in ms.values()])
    offs = np.cumsum([0] + [len(m["V"]) for m in ms.values()])[:-1]
    F = np.vstack([m["F"] + o for m, o in zip(ms.values(), offs)])
    P = FV.named_points(b)
    out = {}
    views = {
        "first": {"img": "cdx-000.png", "mask": "cdx-001.png", "other_view": lambda yy, xx: (yy > 370) & (xx < 400),
                  "hypotheses": {"above, straight side": ((-1, -1, 1), (0, 1, 0)), "above, chamfered side": ((1, -1, 1), (0, 1, 0))},
                  "screws": {"top": ("screw_rear", "screw_front")}},
        "second": {"img": "cdx-002.png", "mask": "cdx-003.png", "other_view": lambda yy, xx: (yy < 200) & (xx > 300),
                   "hypotheses": {"below, chamfered side": ((1, 1, 1), (0, 1, 0)), "below, straight side": ((-1, 1, 1), (0, 1, 0)),
                                  "above, straight side, image turned 180 deg": ((-1, -1, 1), (0, -1, 0)),
                                  "above, chamfered side, image turned 180 deg": ((1, -1, 1), (0, -1, 0))},
                   "screws": {"bottom": ("screw_rear_bot", "screw_front_bot")}},
    }
    for vname, cfg in views.items():
        g = np.asarray(Image.open(WORK / cfg["img"]).convert("L")).astype(float)
        mask = np.asarray(Image.open(WORK / cfg["mask"]).convert("L")) > 127
        yy, xx = np.nonzero(mask)
        keep = ~cfg["other_view"](yy, xx)
        roi = np.ones_like(mask)
        ry, rx = np.mgrid[:mask.shape[0], :mask.shape[1]]
        roi[cfg["other_view"](ry, rx)] = False
        res = {}
        for hname, (d, up) in cfg["hypotheses"].items():
            r, u = basis(d, up)
            s, tx, ty, sx, sy = register(V, r, u, (yy[keep], xx[keep]))
            sil = silhouette(V, F, r, u, s, tx, ty, mask.shape)
            iou = float((sil & mask & roi).sum() / ((sil | mask) & roi).sum())
            h = {"iou": round(iou, 4), "px_per_mm": round(s, 3), "scale_x_over_y": round(sx / sy, 4)}
            for face, (k1, k2) in cfg["screws"].items():
                pred = [(s * (np.array(P[k]) @ r) + tx, -s * (np.array(P[k]) @ u) + ty) for k in (k1, k2)]
                h[f"screws_predicted_on_{face}_px"] = [[round(x, 1), round(y, 1)] for x, y in pred]
            res[hname] = h
        best = max(res, key=lambda k: res[k]["iou"])
        r, u = basis(*cfg["hypotheses"][best])
        s = res[best]["px_per_mm"]
        found = []
        for face, pts in ((f, res[best][f"screws_predicted_on_{f}_px"]) for f in cfg["screws"]):
            for (px, py) in pts:
                cx, cy, w = outline_centroid(g, px, py)
                found.append({"face": face, "predicted_px": [px, py], "outline_centroid_px": [round(cx, 1), round(cy, 1)],
                              "difference_mm": [round((cx - px) / s, 2), round((cy - py) / s, 2)],
                              "outline_width_mm": round(w / s, 2)})
        out[vname] = {"hypotheses": res, "best": best, "screw_check_in_best_view": found}
        print(vname, json.dumps({k: v["iou"] for k, v in res.items()}), "best:", best, flush=True)
    sec = out["second"]
    bot = [f for f in sec["screw_check_in_best_view"] if f["face"] == "bottom"]
    out["reading"] = (f"The second isometric is a view from {sec['best'].split(',')[0]} (IoU "
                      f"{sec['hypotheses'][sec['best']]['iou']}; the other hypotheses "
                      f"{', '.join(str(v['iou']) for k, v in sec['hypotheses'].items() if k != sec['best'])}). "
                      "Its large face is the bottom cover, and the two screw heads drawn on it sit within "
                      f"{max(abs(c) for f in bot for c in f['difference_mm']):.2f} mm of the top screws' X and Z "
                      "projected onto the bottom face. The model adds them.")
    (HERE / "drawing_bottom_view.json").write_text(json.dumps(out, indent=1))
    print(out["reading"])


if __name__ == "__main__":
    main(sys.argv[1])
