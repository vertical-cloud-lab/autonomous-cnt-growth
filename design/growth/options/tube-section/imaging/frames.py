#!/usr/bin/env python3
"""Simulated side-view frames through each tube section, and the forest heights measured from them.

Each image row's NA bundle is traced back through the section's camera-side wall (optics.py) into the gas, where
rays are straight. A ray reaches the backlight unless it passes below the forest top somewhere across the 13 mm
catalyst square, or below the coupon top across the 15 mm coupon; a pixel's level is the share of its bundle that
gets through. So the depth of field across the forest's 13 mm depth, the wall's lens effect and the slot's cold spot
all come out of the trace. Then diffraction (circular pupil, incoherent), the pixel, shot and read noise, shimmer and
vibration are added, and the edge finder of design/in-situ/analysis/height_from_image.py (50 % crossing, sub-pixel,
scanning down) measures the forest height against the bare coupon border in the same frame.

    python frames.py                    # out/frames.json and out/still_<wall>_h3.npz (stills for the figures and clip)
    python frames.py --frames 4 --quick # fewer frames per case

Assumptions, stated where they matter: the backlight fills the lens NA (its divergence is not on the vendor's
page; a narrower backlight shrinks the depth-of-field edge width for every section alike); rays are traced at x = 0
and shifted across the field (the walls are prisms along x; the cold spot's x gradient is ignored); the forest top's
roughness varies along x only (3 um rms per column, as in the in-situ height code); x drift of the rays across the
forest's depth is ignored, so the reference columns sit 0.35 mm or more outside the forest.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import convolve1d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import optics as O  # noqa: E402
import analyze as A  # noqa: E402

sys.path.insert(0, str(A.REPO / "design" / "in-situ" / "analysis"))
import height_from_image as H  # noqa: E402

OUT = HERE / "out"
Z_COUPON = -5.8
HALF_F = 6.5          # catalyst square half-width (mm)
HALF_C = 7.5          # coupon half-width (mm)
NX, NY = 2064, 1544
SUB = 3               # sub-rows per pixel row (pixel integration in z)
Z_AXIS = -4.0
FILL = 0.6            # backlight level, share of full well (in-situ height code)
ROUGH_UM = 3.0
SHIMMER_UM = 1.0
VIB_UM = 1.0
FOREST_COLS = 5.0     # |x| < 5 mm: forest columns
REF_COLS = (6.85, 7.10)  # coupon border columns (bare coupon between the catalyst square and the field edge)


def grids():
    x = (np.arange(NX) - (NX - 1) / 2) * O.PX_UM / 1000
    z = Z_AXIS + ((NY - 1) / 2 - np.arange(NY)) * O.PX_UM / 1000
    off = (np.arange(SUB) - (SUB - 1) / 2) / SUB * O.PX_UM / 1000
    zsub = (z[:, None] - off[None, :]).ravel()          # top to bottom, SUB per pixel row
    return x, z, zsub


def lsf(na: float, dz_um: float, half_um: float = 45.0) -> np.ndarray:
    """Line spread function of an aberration-free circular pupil (incoherent), sampled at dz_um."""
    n = 4096
    nu = np.fft.fftfreq(n, d=dz_um)
    nu_c = 2 * na / O.LAM_UM
    s = np.clip(np.abs(nu) / nu_c, 0, 1)
    mtf = (2 / math.pi) * (np.arccos(s) - s * np.sqrt(1 - s * s))
    l = np.fft.fftshift(np.real(np.fft.ifft(mtf)))
    c = n // 2
    m = int(half_um / dz_um)
    k = l[c - m: c + m + 1]
    return k / k.sum()


def far_dir(w: O.Wall, p: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Direction in the room air behind the far (backlight-side) wall, for gas rays (p, d) heading toward -y. The far
    wall mirrors the near one (same shape and thickness) at a uniform temperature (w.T_glass_C)."""
    k = len(p)
    p = p + 1.0 * d                                    # step off the near wall's inner face into the gas
    ng = np.full(k, w.gas_n)
    nq = np.full(k, float(O.n_fs(w.T_glass_C)))
    na_ = np.full(k, w.air_n)
    if w.kind == "round":
        for R, n1, n2 in ((w.r_in, ng, nq), (w.r_out, nq, na_)):
            t = O._hit_cyl(p, d, R)
            p = p + t[:, None] * d
            N = -np.column_stack([np.zeros(k), p[:, 1], p[:, 2]]) / R     # facing against d (toward the axis)
            d = O.refract(d, N, n1, n2)
    else:
        N = np.tile([0.0, 1.0, 0.0], (k, 1))
        for y0, n1, n2 in ((-w.y_in, ng, nq), (-w.y_out, nq, na_)):
            t = O._hit_plane(p, d, y0)
            p = p + t[:, None] * d
            d = O.refract(d, N, n1, n2)
    return d


def trace_rows(w: O.Wall, yf: float, zsub: np.ndarray, na: float, n_rays: int, theta_b: float | None,
               chunk: int = 60000, tilt: float = 0.0):
    """Per sub-row and ray: z where the ray crosses y = +-6.5 (forest faces) and y = +-7.5 (coupon faces), and
    whether the backlight lights it (its direction behind the far wall within theta_b of the backlight's axis;
    None: all lit). `tilt` (rad) turns the backlight's axis up in the vertical plane: a pointing error, or the
    deviation (n - 1) x wedge of a far window whose faces are not parallel."""
    ux, uz = O.pupil(na, n_rays)
    k = len(ux)
    ZI = np.repeat(zsub, k)
    UX = np.tile(ux, len(zsub))
    UZ = np.tile(uz, len(zsub))
    out = np.empty((len(ZI), 4))
    lit = np.ones(len(ZI), bool)
    for a in range(0, len(ZI), chunk):
        b = min(a + chunk, len(ZI))
        p, d = O.trace_back(w, np.zeros(b - a), ZI[a:b], yf, UX[a:b], UZ[a:b])
        for j, y in enumerate((HALF_F, -HALF_F, HALF_C, -HALF_C)):
            out[a:b, j] = O.at_depth(p, d, y)[1]
        if theta_b is not None:
            dd = far_dir(w, p, d)
            lit[a:b] = np.hypot(dd[:, 0], dd[:, 2] - math.sin(tilt)) <= math.sin(theta_b)
    return out.reshape(len(zsub), k, 4), lit.reshape(len(zsub), k)


def transmission(tr: np.ndarray, lit: np.ndarray, top0: float, slope: float, rough_mm: np.ndarray,
                 x: np.ndarray, k_ref: int) -> np.ndarray:
    """Light reaching each sub-row and column, as a share of an unobstructed on-axis pixel's lit rays (k_ref). The
    forest top is top0 + slope * y + rough(x) over |y| <= 6.5; the coupon top is Z_COUPON over |y| <= 7.5."""
    zf_front, zf_back, zc_front, zc_back = tr[..., 0], tr[..., 1], tr[..., 2], tr[..., 3]
    m_c = np.minimum(zc_front, zc_back)                                   # lowest point over the coupon
    m_f = np.minimum(zf_front - slope * HALF_F, zf_back + slope * HALF_F)  # lowest point relative to the tilted top
    ok_c = (m_c >= Z_COUPON) & lit
    q = np.where(ok_c, m_f, -np.inf)
    q.sort(axis=1)
    forest = np.abs(x) <= HALF_F
    T = np.empty((tr.shape[0], len(x)))
    T[:, ~forest] = ok_c.sum(axis=1)[:, None] / k_ref
    tops = top0 + rough_mm[forest]
    k = q.shape[1]
    for s in range(tr.shape[0]):
        T[s, forest] = (k - np.searchsorted(q[s], tops, side="left")) / k_ref
    return T


def band_rows(zsub: np.ndarray, span: tuple[float, float] | None = None) -> np.ndarray:
    """Sub-rows near any edge the cases put in the frame (coupon top, forest tops); the rest are filled. `span`
    (min and max forest height, mm) adds every row a forest top in that range could reach (anim_growth.py)."""
    need = (zsub >= Z_COUPON - 0.35) & (zsub <= Z_COUPON + 0.45)
    if span is not None:
        need |= (zsub >= Z_COUPON + span[0] - 0.35) & (zsub <= Z_COUPON + 1.02 * span[1] + 0.45)
    for _, h, shape in CASES:
        lo = Z_COUPON + h
        hi = lo + (0.02 * h if shape != "flat" else 0.0)
        need |= (zsub >= lo - 0.35) & (zsub <= hi + 0.45)
    return need


def full_T(T_band: np.ndarray, need: np.ndarray, zsub: np.ndarray, x: np.ndarray, top_hi: float,
           bg: float) -> np.ndarray:
    """Whole-frame sub-row transmission: the traced band rows, and outside them bright above the forest top, dark
    below the coupon top, and forest columns dark between."""
    T = np.empty((len(zsub), len(x)))
    T[need] = T_band
    rest = ~need
    zr = zsub[rest][:, None]
    forest = (np.abs(x) <= HALF_F)[None, :]
    val = np.where(zr > top_hi, bg, np.where(zr < Z_COUPON, 0.0, np.where(forest, 0.0, bg)))
    T[rest] = val
    return T


def render(T_sub: np.ndarray, zsub: np.ndarray, kern: np.ndarray, rng, shimmer_um=SHIMMER_UM, vib_um=VIB_UM) -> np.ndarray:
    """Shimmer and vibration shifts, diffraction, pixel integration, shot and read noise, 12-bit counts."""
    nx = T_sub.shape[1]
    sh = H.smooth(rng.normal(0, 1, nx), 60) * math.sqrt(60) * shimmer_um / 1000 + rng.normal(0, vib_um / 1000)
    zr = zsub[::-1]
    Ts = np.empty_like(T_sub)
    for c in range(nx):
        Ts[:, c] = np.interp(zsub - sh[c], zr, T_sub[::-1, c])
    Ts = convolve1d(Ts, kern, axis=0, mode="nearest")
    T_px = Ts.reshape(NY, SUB, nx).mean(axis=1)
    cam = H.Cam()
    e = FILL * cam.full_well * (T_px + 2e-6)
    e = rng.poisson(e).astype(float) + rng.normal(0, cam.read_e, e.shape)
    return np.clip(np.round(e / cam.full_well * (2 ** cam.bits - 1)), 0, 2 ** cam.bits - 1).astype(np.uint16)


def measure(img: np.ndarray, x: np.ndarray) -> float:
    cam = H.Cam(z_axis_mm=Z_AXIS)
    e = H.edges(img, cam)
    f = np.abs(x) < FOREST_COLS
    r = (np.abs(x) > REF_COLS[0]) & (np.abs(x) < REF_COLS[1])
    return float(np.nanmedian(e[f]) - np.nanmedian(e[r]))


def side_walls(round_window: Path | None, dflat_window: Path | None):
    W, _ = A.walls(A.CHT_WIN, round_window)
    out = {
        "S1_round": W["round_hot"],
        "flat_polished": W["flat_polished_hot"],
        "flat_drawn_10um": W["flat_drawn_10um"],
    }
    # S2: a flat polished window set into the round wall, its outer face at y = 22.5 (ts_mesh.py DFLAT)
    T, gT, _ = A.window_field(dflat_window or A.CHT_WIN, 19.5, 22.5)
    out["S2_dflat_polished"] = O.Wall("S2 flat window inset in the round wall (polished)", "flat", y_in=19.5,
                                      y_out=22.5, T_field=T, gradT=gT)
    return out


CASES = [  # (name, height h in mm, top shape)
    ("h0.05", 0.05, "flat"), ("h1", 1.0, "flat"), ("h3", 3.0, "flat"), ("h6", 6.0, "flat"),
    ("h3_front", 3.0, "front"), ("h3_back", 3.0, "back"),
]


def run_wall(key: str, w: O.Wall, na: float, theta_b, n_rays: int, n_frames: int, tag: str,
             tilt: float = 0.0) -> dict:
    x, z, zsub = grids()
    kern = lsf(na, O.PX_UM / SUB)
    t0 = time.time()
    yf, _ = O.best_focus(w, Z_AXIS, 0.0, na, guess=1.0)
    need = band_rows(zsub)
    tr, lit = trace_rows(w, yf, zsub[need], na, n_rays, theta_b, tilt=tilt)
    # reference: lit rays of an unobstructed pixel on the axis of a flat-walled section (so a round wall's
    # vignetting, if any, shows as a darker background)
    if theta_b is None:
        k_ref = lit.shape[1]
    else:
        ux, uz = O.pupil(na, n_rays)
        k_ref = int((np.hypot(ux, uz) <= math.sin(theta_b) * w.air_n).sum())
    bg = float(lit.sum(axis=1).max()) / k_ref
    r = dict(name=w.name, focus_plane_mm=round(yf, 4), lit_rays_per_pixel=int(lit.sum(axis=1).min()),
             background_min_max=[round(float(lit.sum(axis=1).min()) / k_ref, 4), round(bg, 4)], cases={})
    for cname, h, shape in CASES:
        rng = np.random.default_rng(84)
        slope = {"flat": 0.0, "front": 0.02 * h / (2 * HALF_F), "back": -0.02 * h / (2 * HALF_F)}[shape]
        top0 = Z_COUPON + h + abs(slope) * HALF_F      # tilted tops: tallest end 2 % above h, lowest end at h
        hs = []
        for i in range(n_frames):
            rough = H.smooth(rng.normal(0, 1, NX), 15) * math.sqrt(15) * ROUGH_UM / 1000
            Tb = transmission(tr, lit, top0, slope, rough, x, k_ref)
            T_sub = full_T(Tb, need, zsub, x, top0 + abs(slope) * HALF_F, bg)
            img = render(T_sub, zsub, kern, rng)
            hs.append(measure(img, x))
            if cname == "h3" and i == 0:
                Tc = T_sub.reshape(NY, SUB, NX).mean(axis=1)
                fcol = np.abs(x) < FOREST_COLS
                rcol = (np.abs(x) > REF_COLS[0]) & (np.abs(x) < REF_COLS[1])
                np.savez_compressed(OUT / f"still_{key}_{tag}_h3.npz", img=img, x=x, z=z,
                                    prof_forest=Tc[:, fcol].mean(axis=1), prof_ref=Tc[:, rcol].mean(axis=1))
        hs = np.array(hs)
        h_true_max = h * (1.02 if shape != "flat" else 1.0)
        r["cases"][cname] = dict(h_mm=h, top=shape, mean_meas_mm=round(float(hs.mean()), 5),
                                 bias_vs_tallest_um=round(float(hs.mean() - h_true_max) * 1e3, 2),
                                 sd_um=round(float(hs.std(ddof=1)) * 1e3, 2) if len(hs) > 1 else None)
    c = r["cases"]
    r["front_minus_back_um"] = round((c["h3_front"]["mean_meas_mm"] - c["h3_back"]["mean_meas_mm"]) * 1e3, 2)
    hh = np.array([c[k]["h_mm"] for k in ("h0.05", "h1", "h3", "h6")])
    bb = np.array([c[k]["bias_vs_tallest_um"] for k in ("h0.05", "h1", "h3", "h6")])
    cf = np.polyfit(hh, bb, 1)
    r["bias_slope_um_per_mm"] = round(float(cf[0]), 2)
    r["bias_offset_um"] = round(float(cf[1]), 2)
    r["bias_nonlinear_um"] = round(float(np.abs(bb - np.polyval(cf, hh)).max()), 2)
    r["sd_h3_um"] = c["h3"]["sd_um"]
    # clean edge profiles at h = 3 mm: 10-90 % widths and the 50 % points
    d = np.load(OUT / f"still_{key}_{tag}_h3.npz")
    for lab in ("forest", "ref"):
        prof = d[f"prof_{lab}"] / max(bg, 1e-9)
        lv = {}
        for q in (0.1, 0.5, 0.9):
            i = np.where(prof < q)[0]
            lv[q] = float(z[i[0]]) if len(i) else float("nan")
        r[f"edge_{lab}_10_90_um"] = round((lv[0.9] - lv[0.1]) * 1e3, 1)
    r["seconds"] = round(time.time() - t0, 1)
    return r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--fnum", default="f/8")
    ap.add_argument("--backlight-deg", type=float, default=None,
                    help="backlight divergence half-angle (deg); omit for a backlight that fills the lens NA")
    ap.add_argument("--rays", type=int, default=None, help="rays per bundle (default 300 wide, 1200 narrow)")
    ap.add_argument("--round-window", type=Path, default=None)
    ap.add_argument("--dflat-window", type=Path, default=None)
    ap.add_argument("--only", default=None, help="comma-separated wall keys")
    ap.add_argument("--backlight-tilt-mrad", type=float, default=0.0,
                    help="backlight axis tilted up by this much (a pointing error or a far-window wedge)")
    a = ap.parse_args()
    na = O.NA[a.fnum]
    theta_b = None if a.backlight_deg is None else math.radians(a.backlight_deg)
    n_rays = a.rays or (300 if theta_b is None else 1200)
    tag = f"{a.fnum.replace('/', '')}_" + ("fill" if theta_b is None else f"bl{a.backlight_deg:g}deg")
    tilt = a.backlight_tilt_mrad / 1000
    if tilt:
        tag += f"_tilt{a.backlight_tilt_mrad:g}mrad"
    walls = side_walls(a.round_window, a.dflat_window)
    if a.only:
        walls = {k: v for k, v in walls.items() if k in a.only.split(",")}
    OUT.mkdir(exist_ok=True)
    path = OUT / f"frames_{tag}.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    res.update(fnum=a.fnum, na=na, backlight_half_angle_deg=a.backlight_deg, backlight_tilt_mrad=a.backlight_tilt_mrad,
               frames_per_case=a.frames,
               rays_per_bundle=n_rays + 1, assumptions=__doc__.split("Assumptions, stated where they matter: ")[1].strip())
    res.setdefault("walls", {})
    for key, w in walls.items():
        r = run_wall(key, w, na, theta_b, n_rays, a.frames, tag, tilt=tilt)
        res["walls"][key] = r
        print(key, json.dumps({k: v for k, v in r.items() if k != "cases"}), flush=True)
        for cname, cv in r["cases"].items():
            print("   ", cname, cv, flush=True)
        path.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
