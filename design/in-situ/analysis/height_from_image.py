#!/usr/bin/env python3
"""Forest heights from side-view shadow frames: the measurement code, run on synthetic frames.

This is the analysis OPT-1 will run on the instrument, exercised before any hardware exists
(instrument-control skill: simulated devices first). `synth_frame` draws what the camera in
design/in-situ/cad/model.py sees: the 470 nm backlight, the stage top showing in the gaps between the
substrates (the in-frame reference that cancels stage drift), and each forest as a dark block with a
rough top, blurred, with shot and read noise, shimmer and vibration. `measure` finds the top edge in
every column and returns each forest's height above its substrate.

    python height_from_image.py selftest [--out out]   # known heights in, measured heights out; exit 1 if error > limit
    python height_from_image.py still --out out         # camera_view_sim.png with the detected edges

Self-test pass limit: 2 um mean absolute error per forest at the nominal noise (REQ-IS-01), and the test
must FAIL when shimmer is raised to 8 um (shows the check can fail).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class Cam:
    nx: int = 2064            # Alvium 1800 U-319m (IMX265)
    ny: int = 1544
    px_um: float = 6.9        # 3.45 um / 0.5X
    z_axis_mm: float = 4.325  # from cad/model.py (cold wall): sub_top - bottom_margin + fov_z/2
    full_well: float = 10500  # e- (IMX265 class, assumed)
    read_e: float = 2.5       # e- rms (assumed)
    bits: int = 12


@dataclass
class Scene:
    sub_y: float = 3.0        # mm, as in cad/model.py
    sub_gap: float = 1.5
    n_sub: int = 3
    sub_t: float = 0.5
    stage_y: float = 20.0
    stage_h: float = 8.0
    roughness_um: float = 3.0     # forest-top roughness, rms (assumed)
    blur_um: float = 8.0          # optics plus defocus, Gaussian sigma (assumed; diffraction limit is 7 um FWHM-ish)
    shimmer_um: float = 1.0       # heat shimmer: column-correlated vertical shift, rms per frame (assumed)
    vibration_um: float = 1.0     # rigid vertical shift of the whole frame, rms (cancels against the in-frame reference)
    fill: float = 0.6             # backlight level as a fraction of full well
    glow_frac: float = 2e-6       # glow relative to the backlight after the 470/10 filter (numbers.md section 2, 800 C)


def centers(s: Scene) -> list[float]:
    pitch = s.sub_y + s.sub_gap
    return [(i - (s.n_sub - 1) / 2) * pitch for i in range(s.n_sub)]


def grids(c: Cam):
    y = (np.arange(c.nx) - (c.nx - 1) / 2) * c.px_um / 1000
    z = c.z_axis_mm + ((c.ny - 1) / 2 - np.arange(c.ny)) * c.px_um / 1000
    return y, z


def smooth(x: np.ndarray, n: int) -> np.ndarray:
    k = np.ones(n) / n
    return np.convolve(np.pad(x, n, mode="wrap"), k, mode="same")[n:-n]


def synth_frame(heights_mm, c: Cam, s: Scene, rng: np.random.Generator, stage_drift_um: float = 0.0) -> np.ndarray:
    y, z = grids(c)
    top = np.full(c.nx, -np.inf)                 # silhouette top (mm) per column
    on_stage = np.abs(y) <= s.stage_y / 2
    top[on_stage] = 0.0
    for yc, h in zip(centers(s), heights_mm):
        m = np.abs(y - yc) <= s.sub_y / 2
        rough = smooth(rng.normal(0, 1, c.nx), 15) * s.roughness_um / 1000 * np.sqrt(15)
        top[m] = s.sub_t + h + (rough[m] if h > 0 else 0)
    shimmer = smooth(rng.normal(0, 1, c.nx), 60) * np.sqrt(60) * s.shimmer_um / 1000
    shift = rng.normal(0, s.vibration_um / 1000) + stage_drift_um / 1000
    top = top + shimmer + shift
    zz = z[:, None]
    sig = s.blur_um / 1000
    from math import erf
    erfv = np.vectorize(erf)
    # transmission: 0 below the silhouette top, 1 above, with a Gaussian edge
    arg = (zz - top[None, :]) / (np.sqrt(2) * sig)
    arg = np.clip(arg, -6, 6)
    t = 0.5 * (1 + erfv(arg))
    t[:, ~np.isfinite(top)] = 1.0
    bottom = -s.stage_h
    t[(zz < bottom).repeat(c.nx, axis=1) & on_stage[None, :]] = 1.0  # below the stage the backlight shows again
    e = s.fill * c.full_well * (t + s.glow_frac)
    e = rng.poisson(e).astype(float) + rng.normal(0, c.read_e, e.shape)
    dn = np.clip(np.round(e / c.full_well * (2**c.bits - 1)), 0, 2**c.bits - 1)
    return dn.astype(np.uint16)


def edges(img: np.ndarray, c: Cam) -> np.ndarray:
    """Top silhouette edge per column (mm), sub-pixel, from the 50 % crossing scanning down."""
    _, z = grids(c)
    f = img.astype(float)
    bright = np.percentile(f[: c.ny // 10], 90)
    dark = np.percentile(f, 1)
    half = (bright + dark) / 2
    below = f < half
    first = np.argmax(below, axis=0)
    has = below.any(axis=0)
    out = np.full(c.nx, np.nan)
    j = np.where(has & (first > 0))[0]
    i = first[j]
    v0, v1 = f[i - 1, j], f[i, j]
    frac = (v0 - half) / np.where(v0 - v1 == 0, 1, v0 - v1)
    out[j] = z[i - 1] - frac * (c.px_um / 1000)
    return out


def measure(img: np.ndarray, c: Cam, s: Scene) -> dict:
    y, _ = grids(c)
    e = edges(img, c)
    ref_cols = np.zeros(c.nx, bool)
    for yc in centers(s):
        pass
    gaps = []
    cs = centers(s)
    for a, b in zip(cs[:-1], cs[1:]):
        lo, hi = a + s.sub_y / 2 + 0.2, b - s.sub_y / 2 - 0.2
        gaps.append((y > lo) & (y < hi))
    ref_cols = np.any(gaps, axis=0)
    ref = np.nanmedian(e[ref_cols])
    hs = []
    for yc in cs:
        m = np.abs(y - yc) <= s.sub_y / 2 - 0.2
        hs.append(float(np.nanmedian(e[m]) - ref - s.sub_t))
    return {"ref_mm": float(ref), "heights_mm": hs, "edge_mm": e}


def selftest(out: Path, n_frames: int = 12) -> int:
    c = Cam()
    rng = np.random.default_rng(20261209)
    truth = [0.0, 1.2345, 4.5678]
    res = {}
    for label, s in (("nominal", Scene()), ("shimmer 8 um", Scene(shimmer_um=8.0)), ("drift 40 um", Scene())):
        errs = []
        for k in range(n_frames):
            drift = 40.0 if label.startswith("drift") else 0.0
            img = synth_frame(truth, c, s, rng, stage_drift_um=drift)
            m = measure(img, c, s)
            errs.append([1000 * (h - t) for h, t in zip(m["heights_mm"], truth)])
        errs = np.array(errs)
        res[label] = {"mean_abs_error_um": [float(x) for x in np.abs(errs).mean(axis=0)],
                      "rms_error_um": [float(x) for x in np.sqrt((errs**2).mean(axis=0))],
                      "bias_um": [float(x) for x in errs.mean(axis=0)]}
    limit = 2.0
    ok_nom = max(res["nominal"]["rms_error_um"]) <= limit
    ok_drift = max(res["drift 40 um"]["rms_error_um"]) <= limit
    fails_shimmer = max(res["shimmer 8 um"]["rms_error_um"]) > limit
    res["limit_um"] = limit
    res["pass"] = {"nominal within limit": ok_nom, "40 um stage drift cancels": ok_drift, "check fails at 8 um shimmer": fails_shimmer}
    out.mkdir(parents=True, exist_ok=True)
    (out / "height_selftest.json").write_text(json.dumps(res, indent=1) + "\n")
    for k, v in res.items():
        print(k, v)
    return 0 if (ok_nom and ok_drift and fails_shimmer) else 1


def still(out: Path) -> str:
    from PIL import Image, ImageDraw, ImageFont
    c, s = Cam(), Scene()
    rng = np.random.default_rng(7)
    truth = [3.2, 4.6, 2.1]
    img = synth_frame(truth, c, s, rng)
    m = measure(img, c, s)
    g = (img.astype(float) / (2**c.bits - 1) * 255).clip(0, 255).astype(np.uint8)
    rgb = Image.fromarray(np.stack([g * 0.55, g * 0.75, g], axis=-1).astype(np.uint8))
    d = ImageDraw.Draw(rgb)
    _, z = grids(c)
    rows = (c.z_axis_mm - m["edge_mm"]) / (c.px_um / 1000) + (c.ny - 1) / 2
    pts = [(j, float(r)) for j, r in enumerate(rows) if np.isfinite(r)]
    d.point(pts, fill=(255, 140, 0))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 44)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
    except Exception:
        font = small = ImageFont.load_default()
    d.text((30, 20), "Simulated camera frame (not a photo): 470 nm backlight, 6.9 um/px, 14.2 x 10.7 mm", fill=(255, 255, 255), font=font)
    for yc, h, hm in zip(centers(s), truth, m["heights_mm"]):
        j = int((yc / (c.px_um / 1000)) + (c.nx - 1) / 2)
        d.text((j - 170, 120), f"true {h*1000:.0f} um\nmeasured {hm*1000:.1f} um", fill=(255, 220, 120), font=small)
    d.text((30, c.ny - 70), "orange: detected top edge per column; reference = stage top in the gaps", fill=(255, 255, 255), font=small)
    f = out / "camera_view_sim.png"
    rgb.resize((c.nx // 2, c.ny // 2)).save(f)
    return f.name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "still"])
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("out"))
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest(a.out))
    print(still(a.out))
