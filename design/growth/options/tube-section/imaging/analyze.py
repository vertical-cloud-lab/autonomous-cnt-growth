#!/usr/bin/env python3
"""Imaging numbers for each candidate growth section (issue 84, tube-section study): blur, depth smear, height bias,
distortion and focus shift, from the ray trace in optics.py.

What each number means (all in micrometers at the object, the forest):
- edge_10_90_um: width of a horizontal edge's step (10 to 90 % of the step) at the coupon's center depth, from the
  bundle's spread in z (geometric), diffraction at the lens's object NA and the 6.9 um pixel, combined in quadrature;
  edge_10_90_far_um the same for the near and far ends of the 13 mm catalyst square (defocus included). Compare with
  the 20 um resolution in Sterling's note.
- smear_um: how far apart the same height appears across the catalyst square's 13 mm depth (y = -6.5 to +6.5 mm):
  a flat forest top seen edge-on spreads over this many micrometers on the sensor. Calibration cannot remove it,
  because it depends on which part of the forest is tallest.
- bias_um: measured minus true height for a flat-topped forest of height h, taking each edge where the silhouette
  is highest (what an edge finder sees); and bias_range_um: how much that bias changes when the forest's tallest
  part moves from the front to the back of the square. Compare with REQ-401's 2 um.
- distortion_um: the field's departure from a straight line at the center depth after a best-fit scale and offset,
  which a calibration target at temperature removes.

    python analyze.py [--cht-window PATH.npz]     # writes out/imaging.json and out/imaging_table.md
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator, griddata

import optics as O

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OUT = HERE / "out"
CHT_WIN = REPO / "simulation" / "coupled-cht" / "options" / "out" / "c_pre750_window.npz"
Z_COUPON = -5.8
DEPTHS = np.linspace(-6.5, 6.5, 27)          # catalyst square, 13 mm
HEIGHTS = (1.0, 3.0, 6.0)


def diffraction_edge_10_90(na: float, lam_um: float = O.LAM_UM) -> float:
    """10-90 % width (um) of an edge imaged by an aberration-free incoherent circular pupil of object NA."""
    # line spread function of the Airy pattern via the 1D projection of the 2D PSF on a fine grid
    s = np.linspace(-6, 6, 1201) * lam_um / na
    X, Y = np.meshgrid(s, s)
    v = 2 * math.pi * na / lam_um * np.hypot(X, Y)
    from scipy.special import j1
    psf = np.where(v > 1e-9, (2 * j1(np.maximum(v, 1e-9)) / np.maximum(v, 1e-9)) ** 2, 1.0)
    lsf = psf.sum(axis=0)
    esf = np.cumsum(lsf) / lsf.sum()
    return float(np.interp(0.9, esf, s) - np.interp(0.1, esf, s))


def geometric_edge_10_90(z: np.ndarray) -> float:
    """10-90 % width (um) of a horizontal edge from the bundle's z spread (uniform pupil sampling)."""
    zz = np.sort(z - np.median(z))
    return float((np.quantile(zz, 0.9) - np.quantile(zz, 0.1)) * 1e3)


def window_field(path: Path, y_in: float, y_out: float, x_shift: float = 0.0, round_wall: bool = False):
    """T(x, y, z) in the glass (C) from a CHT window file (outer and inner faces), linear through the wall: across
    y for a flat wall, along the radius for a round one (y_in, y_out are then the inner and outer radii)."""
    d = np.load(path)
    po, pi = d["outer"], d["inner"]
    xs = np.arange(-20, 20.01, 0.25)
    zs = np.arange(-20, 12.01, 0.25)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    To = griddata(po[:, :2] * 1e3, po[:, 2] - 273.15, (X, Z), method="linear")
    Ti = griddata(pi[:, :2] * 1e3, pi[:, 2] - 273.15, (X, Z), method="linear")
    To = np.where(np.isnan(To), np.nanmean(To), To)
    Ti = np.where(np.isnan(Ti), np.nanmean(Ti), Ti)
    fo = RegularGridInterpolator((xs, zs), To, bounds_error=False, fill_value=None)
    fi = RegularGridInterpolator((xs, zs), Ti, bounds_error=False, fill_value=None)
    gox, goz = np.gradient(To, xs, zs)
    gix, giz = np.gradient(Ti, xs, zs)
    f_gox = RegularGridInterpolator((xs, zs), gox, bounds_error=False, fill_value=None)
    f_goz = RegularGridInterpolator((xs, zs), goz, bounds_error=False, fill_value=None)
    f_gix = RegularGridInterpolator((xs, zs), gix, bounds_error=False, fill_value=None)
    f_giz = RegularGridInterpolator((xs, zs), giz, bounds_error=False, fill_value=None)

    def frac(y, z):
        r = np.hypot(y, z) if round_wall else np.abs(y)
        return np.clip((r - y_in) / (y_out - y_in), 0, 1)

    def T(x, y, z):
        q = np.column_stack([x - x_shift, z])
        a = frac(y, z)
        return fi(q) + (fo(q) - fi(q)) * a

    def gradT(x, y, z):
        q = np.column_stack([x - x_shift, z])
        a = frac(y, z)
        gx = f_gix(q) + (f_gox(q) - f_gix(q)) * a
        gz = f_giz(q) + (f_goz(q) - f_giz(q)) * a
        gn = (fo(q) - fi(q)) / (y_out - y_in)               # through the wall
        if round_wall:
            r = np.hypot(y, z)
            return np.column_stack([gx, gn * y / r, gz + gn * z / r])
        return np.column_stack([gx, gn * np.sign(y), gz])

    return T, gradT, dict(outer_min_C=float(np.nanmin(To)), outer_max_C=float(np.nanmax(To)),
                          inner_min_C=float(np.nanmin(Ti)), inner_max_C=float(np.nanmax(Ti)))


def walls(cht_window: Path, round_window: Path | None = None) -> dict:
    """The side-view walls compared. Each is the camera-side wall of one section; the field (z = -9.3 to +1.3 mm,
    |x| <= 7.1 mm) lies on the flat part of every flat-walled section."""
    T, gT, finfo = window_field(cht_window, 22.0, 25.0)
    Tr, gTr, _ = window_field(round_window or cht_window, 22.0, 25.0, round_wall=True)
    W = {}
    W["round"] = O.Wall("1 round, through its curved wall (uniform 744 C)", "round", T_glass_C=744.0)
    W["round_hot"] = O.Wall("1 round, with the slot's cold spot", "round", T_field=Tr, gradT=gTr)
    W["flat_polished"] = O.Wall("flat polished plate (uniform 744 C)", "flat", T_glass_C=744.0)
    W["flat_polished_hot"] = O.Wall("flat polished plate, with the slot's cold spot (PR 87's case)", "flat",
                                    T_field=T, gradT=gT)
    for pv in (2.0, 10.0, 25.0):
        # as-drawn wall: its thickness bows by pv micrometers across the 10.65 mm field (a weak cylindrical lens)
        q = pv * 1e-3 / (O.FIELD_Z[1] - (-4.0)) ** 2
        W[f"flat_drawn_{pv:g}um"] = O.Wall(f"flat as drawn, thickness bow {pv:g} um over the field", "flat",
                                           T_field=T, gradT=gT,
                                           ripple=(lambda z, q=q: q * (z + 4.0) ** 2),
                                           ripple_d=(lambda z, q=q: 2 * q * (z + 4.0)))
    return W, finfo


def analyze_wall(w: O.Wall, na: float) -> dict:
    yf, rms = O.best_focus(w, -4.0, 0.0, na, guess=1.0)
    res = dict(name=w.name, focus_plane_mm=round(yf, 4), focus_shift_mm=round(yf - 0.0, 4), rms_spot_center_um=round(rms * 1e3, 3))
    # blur at the field's center and ends, at the coupon's center depth and the catalyst square's ends
    dif = diffraction_edge_10_90(na)
    pix = 0.8 * O.PX_UM
    edges = {}
    for zi in (O.FIELD_Z[0] + 0.3, -4.0, O.FIELD_Z[1] - 0.3):
        for yo in (-6.5, 0.0, 6.5):
            x, z = O.spot(w, zi, yf, yo, na)
            g = geometric_edge_10_90(z)
            edges[f"z{zi:+.1f}_y{yo:+.1f}"] = round(math.sqrt(g * g + dif * dif + pix * pix), 2)
    res["edge_10_90_um"] = edges["z-4.0_y+0.0"]
    res["edge_10_90_worst_um"] = max(edges.values())
    res["edge_10_90_all_um"] = edges
    res["diffraction_edge_um"] = round(dif, 2)
    # depth smear and height bias (chief-ray mapping at each depth)
    zi_grid = np.linspace(O.FIELD_Z[0] - 3, O.FIELD_Z[1] + 3, 1201)
    def img(zobj, yo):
        return O.image_of(w, np.atleast_1d(zobj), yf, yo, zi_grid)
    zc = np.array([img(Z_COUPON, yo)[0] for yo in DEPTHS])
    res["smear_coupon_top_um"] = round(float(zc.max() - zc.min()) * 1e3, 2)
    smear, bias, brange = {}, {}, {}
    for h in HEIGHTS:
        zt = np.array([img(Z_COUPON + h, yo)[0] for yo in DEPTHS])
        smear[f"{h:g}mm"] = round(float(zt.max() - zt.min()) * 1e3, 2)
        # flat forest: both edges are where the silhouette is highest
        bias[f"{h:g}mm"] = round(float((zt.max() - zc.max()) - h) * 1e3, 2)
        # a forest whose top is 2 % higher at one end of the square than the other: front-tallest against
        # back-tallest changes which depth sets the silhouette
        tilt = 0.02 * h * (DEPTHS - DEPTHS.min()) / (DEPTHS.max() - DEPTHS.min())
        ztf = np.array([img(Z_COUPON + h + t, yo)[0] for t, yo in zip(tilt, DEPTHS)])
        ztb = np.array([img(Z_COUPON + h + t, yo)[0] for t, yo in zip(tilt[::-1], DEPTHS)])
        hf = ztf.max() - zc.max()
        hb = ztb.max() - zc.max()
        brange[f"{h:g}mm"] = round(float(abs(hf - hb)) * 1e3, 2)
    res["smear_forest_top_um"] = smear
    res["height_bias_flat_top_um"] = bias
    res["bias_change_front_vs_back_um"] = brange
    # distortion across the field at the center depth, after a best-fit line
    zo = np.linspace(O.FIELD_Z[0] + 0.3, O.FIELD_Z[1] - 0.3, 41)
    zi = img(zo, 0.0)
    A = np.column_stack([zo, np.ones_like(zo)])
    coef, *_ = np.linalg.lstsq(A, zi, rcond=None)
    resid = zi - A @ coef
    res["scale_at_center_depth"] = round(float(coef[0]), 6)
    res["distortion_after_line_um"] = round(float(np.abs(resid).max()) * 1e3, 3)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cht-window", default=str(CHT_WIN))
    ap.add_argument("--round-window", default="", help="the round tube's own CHT window file, when run")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    W, finfo = walls(Path(a.cht_window), Path(a.round_window) if a.round_window else None)
    out = dict(source_window_field=str(Path(a.cht_window).relative_to(REPO)), window_field_C=finfo,
               n_fused_silica_470nm=dict(at_20C=round(O.n_fs20(), 5), at_615C=round(float(O.n_fs(615)), 5),
                                         at_744C=round(float(O.n_fs(744)), 5),
                                         dndT_per_K_700C=float(O.dndT_fs(700))),
               na={k: v for k, v in O.NA.items()}, results={})
    for na_name in ("f/8", "f/6", "f/10"):
        na = O.NA[na_name]
        for key, w in W.items():
            if na_name != "f/8" and key not in ("round", "flat_polished", "flat_polished_hot"):
                continue
            r = analyze_wall(w, na)
            out["results"][f"{key}@{na_name}"] = r
            print(key, na_name, r["edge_10_90_um"], r["smear_forest_top_um"], r["height_bias_flat_top_um"],
                  r["bias_change_front_vs_back_um"], r["distortion_after_line_um"], flush=True)
    (OUT / "imaging.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
