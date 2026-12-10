"""Helix or rings, from the lit face of each armored cable in P1 (the test listed under "What didn't work").
    python recon/helix_stripes.py [--radius R]      # default R: the model's cable_d / 2; writes recon/helix_stripes.json
The photo is unwrapped onto a cylinder about each plug's axis (theta, z), through P1's stored camera, over
the 10 mm of armor just behind the sleeve. The ridge period p comes from the face's own periodogram. For
each 0.5 deg of theta (a 6 deg window), the phase of the ridge stripes at p gives their z offset. Rings
give an offset that doesn't change with theta; a single-start helix shifts it by p per 360 deg, so by
about p x arc / 360 over the visible arc. The same is done on the model rendered through P1's camera: its
rings have no helix, so their drift is the method's own.
Result at Ø5.0: the photo's excitation stripes drift 4.1 mm over 137 deg (a helix: 0.9), the collection
stripes 0.9 mm over 104 deg (a helix: 0.7); the render's rings drift 1.2 to 1.3 mm in range and 0.7 to 0.9 in
the linear fit, about a helix's amount (the ridge profile shifts with the viewing angle). The photo's large
drift comes from the cable bending and sagging off the plug axis once it leaves the boot, and from the
lighting. So this face test can't tell a helix from rings; armor_check.py's outline test is free of all
three effects, but doesn't resolve. --radius 2.0 repeats the run made before the cables became Ø5.0
(photo excitation 3.46 mm; its render comparison needs the Ø4.0 render of that time).
Needs /tmp/views/P1.png and /tmp/fit-orp/P1_render_only.png (written by recon/plug_detail.py).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import build as B  # noqa: E402
import plug_detail as PD  # noqa: E402
from armor_check import bilinear, camera, project  # noqa: E402

CAM = camera("P1")
O = -CAM[0].T @ CAM[1]


def unwrap(img, name, r, za, zb, dz=0.02, dth=0.5, cmin=0.15):
    xc = B.FC_X[name]
    g = np.asarray(Image.open(img).convert("L")).astype(float)
    zg = np.arange(za, zb, dz); tg = np.arange(0, 360, dth)
    TH, Z = np.meshgrid(np.radians(tg), zg, indexing="ij")
    P = np.stack([xc + r * np.cos(TH), r * np.sin(TH), Z], -1).reshape(-1, 3)
    n = np.stack([np.cos(TH), np.sin(TH), np.zeros_like(TH)], -1).reshape(-1, 3)
    D = P - O; vis = np.sum(D * n, 1) < -cmin * np.linalg.norm(D, axis=1)
    uv = project(CAM, P); V = bilinear(g, uv[:, 0], uv[:, 1]); V[~vis] = np.nan
    return tg, zg, V.reshape(TH.shape)


def sleeve_highlight(img, name):
    """theta of the sleeve's brightest generator (smooth surface, so the highlight is clean): the reference angle."""
    xc = B.FC_X[name]; r = B.v("plug_sleeve_d") / 2
    g = np.asarray(Image.open(img).convert("L")).astype(float)
    zg = np.arange(-96, -84, 0.05); tg = np.arange(0, 360, 0.5)
    TH, Z = np.meshgrid(np.radians(tg), zg, indexing="ij")
    P = np.stack([xc + r * np.cos(TH), r * np.sin(TH), Z], -1).reshape(-1, 3)
    n = np.stack([np.cos(TH), np.sin(TH), 0 * TH], -1).reshape(-1, 3)
    D = P - O; vis = np.sum(D * n, 1) < -0.1 * np.linalg.norm(D, axis=1)
    uv = project(CAM, P); V = bilinear(g, uv[:, 0], uv[:, 1]); V[~vis] = np.nan
    prof = np.nanmedian(V.reshape(TH.shape), 1); ok = np.isfinite(prof)
    sm = np.convolve(np.nan_to_num(prof, nan=np.nanmin(prof)), np.ones(11) / 11, mode="same")
    return float(tg[np.nanargmax(np.where(ok, sm, np.nan))])


def stripe_offsets(img, name, r, p, za, zb, dth=0.5, rowwin=6.0):
    tg, zg, G = unwrap(img, name, r, za, zb, dth=dth, cmin=0.12)
    out = []
    for th in tg:
        Gs = G[np.abs(((tg - th + 180) % 360) - 180) <= rowwin / 2]
        if np.isnan(Gs).mean() > 0.05:
            continue
        y = np.nanmean(Gs, 0)
        if not np.isfinite(y).all():          # a z column entirely off the visible face
            continue
        y = y - np.polyval(np.polyfit(zg, y, 2), zg); w = np.hanning(y.size)
        out.append((th, np.sum(w * y * np.exp(-2j * np.pi * zg / p))))
    return out


def run(r):
    z_arm = PD.zones()[-1][2]
    res = {"unwrap_radius_mm": r, "z_window": [round(z_arm - 11.4, 2), round(z_arm - 1.4, 2)]}
    for img, tag in (("/tmp/views/P1.png", "photo"), ("/tmp/fit-orp/P1_render_only.png", "render_rings")):
        res[tag] = {}
        for name in B.FC_X:
            thH = sleeve_highlight(img, name)
            za, zb = z_arm - 1.4 - 10.0, z_arm - 1.4
            tgA, zgA, GA = unwrap(img, name, r, za, zb, cmin=0.12)
            y = np.nanmean(GA[np.isfinite(GA).all(1)], 0); y = y - np.polyval(np.polyfit(zgA, y, 2), zgA); w = np.hanning(y.size)
            ps = np.linspace(1.8, 3.2, 281)
            p = float(ps[int(np.argmax([abs(np.sum(w * y * np.exp(-2j * np.pi * zgA / q))) ** 2 for q in ps]))])
            rows = stripe_offsets(img, name, r, p, za, zb)
            th = np.array([a for a, _ in rows]); c1 = np.array([c for _, c in rows])
            dz = -np.unwrap(np.angle(c1)) * p / (2 * np.pi)          # stripe z offset (mm) against theta
            x = th - thH; W = np.abs(c1) / np.abs(c1).max()
            slope = np.linalg.lstsq(np.c_[np.ones_like(x), x] * W[:, None], dz * W, rcond=None)[0][1]
            arc = float(th.max() - th.min()); dz0 = dz - dz[np.argmin(np.abs(x))]
            res[tag][name] = {"pitch_mm": round(p, 3), "theta_rows_deg": [round(float(th.min()), 1), round(float(th.max()), 1)],
                              "sleeve_highlight_deg": thH, "drift_range_mm": round(float(dz.max() - dz.min()), 2),
                              "drift_fit_mm_over_arc": round(float(slope * arc), 2),
                              "helix_would_give_mm": round(p * arc / 360, 2),
                              "dz_mm_every_10deg": [[round(float(a), 1), round(float(b), 3)] for a, b in zip(th[::20], dz0[::20])]}
            print(tag, name, {k: v for k, v in res[tag][name].items() if k != "dz_mm_every_10deg"}, flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--radius", type=float, default=None); ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args()
    out = run(a.radius if a.radius else B.v("cable_d") / 2)
    if not a.no_write:
        json.dump(out, open(HERE / "helix_stripes.json", "w"), indent=1)
