"""The top face's markings in part coordinates: the engraving map (P1) and the kit label's corners (V2).
    python recon/top_face_map.py            # writes recon/top_face_map.json and /tmp/fit-orp/P1_engraving_map.png
Both back-project image pixels through a view's stored camera (recon/fit_report.json) onto the top face,
the plane Y = Y_TOP of build.py.
- Engraving: P1 is top-hat filtered (15 px ellipse) to keep the bright engraved strokes, thresholded at
  22, and every pixel inside the top face (shrunk 0.8 mm, chamfer included) is mapped onto the face and
  rasterized at 0.1 mm with 5 mm ticks. MARK_POS in build.py (the port labels, the warning's title and
  five lines, the wordmark and the logo: positions, pitch and letter heights) was read off this map by eye.
  The map is derived from Ocean's photograph, so it stays in /tmp; only the method and its counts are here.
- Kit label: its four corners, picked by hand in the video frame V2 (0:06.5), back-projected onto the face.
  MARK_POS's kit_label_x and kit_label_z are the means of the corners' pairs.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
from mesh import load_build  # noqa: E402

TOPHAT_PX, THRESHOLD, SHRINK_MM, RES_MM = 15, 22.0, 0.8, 0.1
KIT_LABEL_PICKS_V2 = [[380.0, 221.7], [495.0, 189.3], [574.3, 355.0], [455.7, 391.0]]   # px, clockwise from rear-chamfered


def to_plane(r, uv, n, d):
    """Intersect the pixel rays of a stored camera with the plane n.X = d (part frame)."""
    R = C.rodrigues(r["rvec"]); t = np.array(r["t"]); f = r["f"]; cx, cy = r["pp"]
    c = -R.T @ t; n = np.asarray(n, float); out = []
    for u, v in uv:
        ray = R.T @ np.array([(u - cx) / f, (v - cy) / f, 1.0])
        out.append(c + (d - n @ c) / (n @ ray) * ray)
    return np.array(out)


def engraving_map(b, r, image, out_png):
    img0 = np.array(Image.open(image).convert("L"))
    img = cv2.morphologyEx(img0, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TOPHAT_PX, TOPHAT_PX))).astype(float)
    p = np.r_[r["rvec"], r["t"], r["f"]]; cx, cy = r["pp"]
    c, e = b.v("chamfer_leg"), SHRINK_MM
    poly3 = np.array([(b.X_STRAIGHT - e, b.Y_TOP, b.Z_REAR + e), (b.X_STRAIGHT - e, b.Y_TOP, b.Z_FRONT - e),
                      (b.X_CHAMF + c, b.Y_TOP, b.Z_FRONT - e), (b.X_CHAMF + e, b.Y_TOP, b.Z_FRONT - c),
                      (b.X_CHAMF + e, b.Y_TOP, b.Z_REAR + e)])
    u, _ = C.project(poly3, p[:3], p[3:6], p[6], cx, cy)
    m = np.zeros(img.shape, np.uint8); cv2.fillPoly(m, [np.round(u).astype(np.int32)], 1)
    ys, xs = np.nonzero((m > 0) & (img > THRESHOLD))
    P = to_plane(r, np.stack([xs, ys], 1).astype(float), (0, 1, 0), b.Y_TOP)
    X0, X1, Z0, Z1 = b.X_CHAMF, b.X_STRAIGHT, b.Z_REAR, b.Z_FRONT
    W, H = int((X1 - X0) / RES_MM) + 1, int((Z1 - Z0) / RES_MM) + 1
    mp = np.zeros((H, W), np.uint8)
    ii = ((P[:, 2] - Z0) / RES_MM).astype(int); jj = ((P[:, 0] - X0) / RES_MM).astype(int)
    ok = (ii >= 0) & (ii < H) & (jj >= 0) & (jj < W)
    mp[ii[ok], jj[ok]] = 255
    o = cv2.cvtColor(255 - cv2.dilate(mp, np.ones((3, 3), np.uint8)), cv2.COLOR_GRAY2RGB)
    for z in np.arange(-55, -4, 5):
        i = int((z - Z0) / RES_MM); cv2.line(o, (0, i), (15, i), (255, 0, 0), 1)
        cv2.putText(o, str(int(z)), (18, i + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 0, 0), 1)
    for x in np.arange(-15, 7, 5):
        j = int((x - X0) / RES_MM); cv2.line(o, (j, 0), (j, 12), (0, 0, 255), 1)
        cv2.putText(o, str(int(x)), (j + 2, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(o).save(out_png)
    return {"view": "P1", "tophat_px": TOPHAT_PX, "threshold": THRESHOLD, "face_shrink_mm": SHRINK_MM,
            "resolution_mm": RES_MM, "pixels_mapped": int(ok.sum()), "map_px": [W, H],
            "face_x_mm": [round(X0, 2), round(X1, 2)], "face_z_mm": [round(Z0, 2), round(Z1, 2)],
            "image": f"{out_png} (derived from Ocean's photograph; not committed)",
            "reading": "MARK_POS in build.py (port labels, warning title and lines, wordmark, logo) was read off this map by eye"}


def main():
    b = load_build()
    rep = json.load(open(HERE / "fit_report.json"))
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    out = {"engraving": engraving_map(b, rep["P1"], cfgs["P1"]["image"], "/tmp/fit-orp/P1_engraving_map.png")}
    K = to_plane(rep["V2_6.5"], KIT_LABEL_PICKS_V2, (0, 1, 0), b.Y_TOP)
    out["kit_label"] = {"view": "V2_6.5", "picks_px": KIT_LABEL_PICKS_V2,
                        "corners_mm": [[round(float(k[0]), 2), round(float(k[2]), 2)] for k in K],
                        "x_mm": [round(float((K[0, 0] + K[3, 0]) / 2), 2), round(float((K[1, 0] + K[2, 0]) / 2), 2)],
                        "z_mm": [round(float((K[0, 2] + K[1, 2]) / 2), 2), round(float((K[2, 2] + K[3, 2]) / 2), 2)],
                        "model": {"kit_label_x": list(b.MARK_POS["kit_label_x"]), "kit_label_z": list(b.MARK_POS["kit_label_z"])}}
    json.dump(out, open(HERE / "top_face_map.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
