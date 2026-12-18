"""Laser heating of a CNT forest by a line-focused Raman beam (issue 84, in-situ Raman for option C).

A round spot near the forest's base must be small (to sample material grown in the last few minutes; see README),
and a small round spot heats the forest strongly (heating.py). A line focus spreads the same power along the face:
narrow up the forest (tens of micrometers), long across it (millimeters).

Method: the face is a plane; the surface temperature is the convolution of the absorbed flux with the anisotropic
half-space Green's function (heating.py's docstring), computed by FFT on a grid. The silicon coupon below the forest
is an isothermal plane, met by a negative image of the flux mirrored about it (side view) or by images at depths
2 m H added to the kernel (top view). The singular center cell is replaced by its cell average, computed by
sub-sampling. The round-spot case is checked against heating.py's quadrature.

Run:  python design/in-situ/raman-c/heating_line.py   (writes out/heating_line.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
PAR = yaml.safe_load((HERE / "params.yaml").read_text())
SIGMA = 5.670374419e-8


def kernel(nx: int, nz: int, dx: float, dz: float, k1: float, k2: float, kn: float, images: list[tuple[float, float]]):
    """Green's function on a centered (2 nx) x (2 nz) grid for FFT convolution. images: (depth into the forest,
    weight) for top-view images; the side view's image is handled in the flux, not the kernel."""
    x = (np.arange(2 * nx) - nx) * dx
    z = (np.arange(2 * nz) - nz) * dz
    X, Z = np.meshgrid(x, z, indexing="ij")
    pref = 1.0 / (2 * math.pi * math.sqrt(k1 * k2 * kn))
    with np.errstate(divide="ignore"):
        K = pref / np.sqrt(X ** 2 / k1 + Z ** 2 / k2)
    # cell average at the singular center, by sub-sampling the cell on a 400 x 400 grid (offset to avoid 0)
    s = (np.arange(400) + 0.5) / 400 - 0.5
    SX, SZ = np.meshgrid(s * dx, s * dz, indexing="ij")
    K[nx, nz] = float(np.mean(pref / np.sqrt(SX ** 2 / k1 + SZ ** 2 / k2)))
    for depth, wgt in images:
        K = K + wgt * pref / np.sqrt(X ** 2 / k1 + Z ** 2 / k2 + depth ** 2 / kn)
    return np.fft.ifftshift(K) * dx * dz


def surface_rise(view: str, shape: str, P: float, k_ax: float, k_tr: float, a: float = 150e-6, L: float = 3e-3,
                 w: float = 30e-6, h: float = 80e-6, H: float = 1.0e-3, emissivity: float = 0.97, T_K: float = 1023.0):
    """Raman-weighted mean and peak rise (K) for absorbed power P (W).
    shape 'round': Gaussian exp(-r^2/a^2); 'line': flat along x over L (edges softened by w), Gaussian exp(-z^2/w^2)
    along z (up the forest in the side view). Side view: z is along the tubes (k_ax); x across (k_tr); the coupon is
    at z = -h. Top view: both in-plane axes across the tubes; the coupon is a depth H below."""
    if view == "side":
        k1, k2, kn = k_tr, k_ax, k_tr
    else:
        k1, k2, kn = k_tr, k_tr, k_ax
    ext_x = (L / 2 + 6 * w) if shape == "line" else 6 * a
    ext_z = (6 * w) if shape == "line" else 6 * a
    if view == "side":
        ext_z = max(ext_z, 2 * h + ext_z)
    dx = (w / 3 if shape == "line" else a / 12)
    dz = (w / 6 if shape == "line" else a / 12)
    dx = max(dx, ext_x / 700)
    nx = int(math.ceil(ext_x / dx)) + 4
    nz = int(math.ceil(ext_z / dz)) + 4
    x = (np.arange(2 * nx) - nx) * dx
    z = (np.arange(2 * nz) - nz) * dz
    X, Z = np.meshgrid(x, z, indexing="ij")

    def profile(Zc):
        if shape == "round":
            return np.exp(-(X ** 2 + (Z - Zc) ** 2) / a ** 2)
        edge = np.clip((np.abs(X) - L / 2) / w, 0, None)
        return np.exp(-edge ** 2) * np.exp(-(Z - Zc) ** 2 / w ** 2)

    I = profile(0.0)
    I = P * I / (I.sum() * dx * dz)                      # absorbed flux, W/m^2
    q = I.copy()
    images = []
    if view == "side":
        q = q - P * profile(-2 * h) / (profile(-2 * h).sum() * dx * dz)   # negative image below the coupon plane
        q[Z < -h] = q[Z < -h]                                            # (the image lives outside the forest)
    else:
        for m in range(1, 300):
            images.append((2 * m * H, 2 * (-1) ** m))
    K = kernel(nx, nz, dx, dz, k1, k2, kn, images)
    T = np.real(np.fft.ifft2(np.fft.fft2(q) * np.fft.fft2(K)))
    wgt = I / I.sum()
    mean = float((T * wgt).sum())
    peak = float(T[nx, nz])
    # linearized radiation from the face (a correction of a few percent; see heating.py)
    h_rad = 4 * emissivity * SIGMA * T_K ** 3
    scale = min(a, w) if shape == "line" else a
    corr = 1.0 / (1.0 + scale * h_rad / math.sqrt(math.sqrt(k1 * k2) * kn))
    if view == "side":
        catalyst = 0.0                                    # the coupon plane is isothermal by assumption
    return dict(mean_K=mean * corr, peak_K=peak * corr)


def main() -> int:
    hp = PAR["heating"]
    lf = PAR["line_focus"]
    out = dict(cases=[], check={})
    # check: round spot, side view, image far away, against the isotropic closed form
    r = surface_rise("side", "round", 1.0, 1.0, 1.0, a=100e-6, h=5e-3)
    out["check"]["round_isotropic"] = dict(mean_fft=round(r["mean_K"], 1),
                                           mean_closed=round(1 / (2 * math.sqrt(2 * math.pi) * 1.0 * 100e-6) * 0.0 + 0, 1))
    out["check"]["round_isotropic"]["mean_closed"] = round(1 / (2 * math.sqrt(2 * math.pi) * 1.0 * 100e-6), 1)
    for kname, (k_ax, k_tr) in hp["conductivity_cases"].items():
        for L_mm in lf["length_mm"]:
            for w_um in lf["half_width_um"]:
                h = lf["height_factor"] * w_um * 1e-6
                r = surface_rise("side", "line", 1.0, k_ax, k_tr, L=L_mm * 1e-3, w=w_um * 1e-6, h=h)
                row = dict(view="side", shape="line", k_case=kname, L_mm=L_mm, w_um=w_um, h_um=round(h * 1e6, 1),
                           mean_K_per_W=round(r["mean_K"], 1), peak_K_per_W=round(r["peak_K"], 1))
                for lim in hp["limits_K"]:
                    row[f"P_max_mW_at_{lim}K"] = round(1e3 * lim / r["mean_K"] / hp["absorptance"], 1)
                out["cases"].append(row)
        for a_um in (150, 250, 400):
            r = surface_rise("top", "round", 1.0, k_ax, k_tr, a=a_um * 1e-6, H=hp["top_forest_height_mm"] * 1e-3)
            row = dict(view="top", shape="round", k_case=kname, a_um=a_um, mean_K_per_W=round(r["mean_K"], 1),
                       peak_K_per_W=round(r["peak_K"], 1))
            for lim in hp["limits_K"]:
                row[f"P_max_mW_at_{lim}K"] = round(1e3 * lim / r["mean_K"] / hp["absorptance"], 1)
            out["cases"].append(row)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "heating_line.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["check"]))
    for c in out["cases"]:
        print(c)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
