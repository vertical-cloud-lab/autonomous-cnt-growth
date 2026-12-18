#!/usr/bin/env python3
"""Ray trace of option C's side view through each candidate growth-section wall (issue 84, tube-section study).

The camera looks along -y from behind the rear furnace slot (+y) and measures height along z; the backlight shines
from -y. Frame and numbers from design/growth/options/params.yaml and cad/model_c.py: x along the gas flow, z up,
z = 0 on the tube axis; coupon (15 mm) centered at x = y = 0 with its top at z = -5.8 mm; camera axis z = -4 mm.

Optics (design/in-situ/bom.csv): C1 Edmund 62-932 bi-telecentric lens, 0.5X, working distance 173 mm, object NA
0.041 at f/6, depth of field +-2.1 mm at f/10; POC-IS-01 holds f/8 (object NA 0.031). C2 Alvium 1800 U-319m,
2064 x 1544 px of 3.45 um, so 6.9 um per pixel at the object and a 14.2 x 10.65 mm field. C3 470 nm collimated
backlight with the 470/10 band-pass filter (C6).

The lens is modeled as an ideal object-space telecentric lens: it accepts every ray whose direction in air lies
within its object NA of the axis, and it images the plane y = y_f (in air, so virtual when a wall is in between)
onto the sensor. Each image point is traced backward: a bundle of rays leaves (x_i, y_f, z_i) toward -y with
direction cosines filling the NA disk, refracts through the wall's outer and inner surfaces (and through the
wall's own index field when the wall is hot and uneven), and continues straight in the gas. Where the bundle
crosses a depth y in the gas says where that image point looks at that depth.

Fused silica's index: Malitson (1965) Sellmeier at 20 C, plus Waxler and Cleek (1973) Table 7 change of index with
temperature (fused SiO2, 587.6 nm, J. Res. NBS 77A, 755, pp. 759-760), extended above 650 C at its 600 to 650 C
slope (1.46e-5 per K).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np

LAM_UM = 0.470
PX_UM = 6.9                       # 3.45 um pixels at 0.5X
FIELD_Z = (-4.0 - 1544 * PX_UM / 2e3, -4.0 + 1544 * PX_UM / 2e3)   # -9.33 .. 1.33 mm
FIELD_X = 2064 * PX_UM / 2e3      # +-7.12 mm
NA = {"f/6": 0.041, "f/8": 0.031, "f/10": 0.025}

# Waxler and Cleek 1973, Table 7, fused SiO2, change of index from 0 C (x 1e-4), 587.6 nm
WC_T = np.array([0, 20, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650], float)
WC_DN = np.array([0.0, 1.7, 4.3, 9.2, 14.4, 20.1, 26.1, 32.4, 38.9, 45.7, 52.7, 59.9, 67.1, 74.4, 81.7]) * 1e-4


def n_fs20(lam_um: float = LAM_UM) -> float:
    """Malitson (1965) fused silica at 20 C."""
    L2 = lam_um ** 2
    n2 = 1 + 0.6961663 * L2 / (L2 - 0.0684043 ** 2) + 0.4079426 * L2 / (L2 - 0.1162414 ** 2) \
        + 0.8974794 * L2 / (L2 - 9.896161 ** 2)
    return math.sqrt(n2)


def dn_wc(T_C):
    T = np.asarray(T_C, float)
    slope = (WC_DN[-1] - WC_DN[-2]) / (WC_T[-1] - WC_T[-2])
    return np.where(T <= WC_T[-1], np.interp(T, WC_T, WC_DN), WC_DN[-1] + slope * (T - WC_T[-1]))


def n_fs(T_C, lam_um: float = LAM_UM):
    """Fused silica's index at temperature T_C (C)."""
    return n_fs20(lam_um) + dn_wc(T_C) - dn_wc(20.0)


def dndT_fs(T_C):
    T = np.asarray(T_C, float)
    return (dn_wc(T + 0.5) - dn_wc(T - 0.5))


# gas refractivity (n - 1) at 0 C and 1 atm, visible (CRC Handbook values, ~589 nm; 470 nm is 1 to 2 % higher)
REFRACTIVITY_STP = {"H2": 1.32e-4, "C2H4": 7.2e-4, "AR": 2.81e-4, "HE": 0.35e-4, "AIR": 2.93e-4, "N2": 2.98e-4}


def n_gas(X: dict, T_K: float, P_atm: float = 1.0) -> float:
    s = sum(v * REFRACTIVITY_STP[k.upper()] for k, v in X.items())
    return 1.0 + s * (273.15 / T_K) * P_atm


def refract(d, N, n1, n2):
    """Vector Snell's law. d: (k,3) unit directions; N: (k,3) unit normals facing against d; n1 -> n2."""
    eta = (n1 / n2)[:, None] if np.ndim(n1) else n1 / n2
    cos_i = -np.sum(N * d, axis=1, keepdims=True)
    sin2_t = eta ** 2 * (1.0 - cos_i ** 2)
    if np.any(sin2_t > 1):
        raise ValueError("total internal reflection")
    return eta * d + (eta * cos_i - np.sqrt(1.0 - sin2_t)) * N


@dataclass
class Wall:
    """The camera-side wall of a growth section, as a prism along x: kind 'round' (inner and outer cylinders about
    the x axis) or 'flat' (planes y = y_in and y = y_out). Optional: thickness ripple w(z) added to the outer face
    (an as-drawn, unpolished flat), and a temperature field T(x, y, z) in the glass (C) for its index gradient."""
    name: str
    kind: str
    r_in: float = 22.0
    r_out: float = 25.0
    y_in: float = 22.0
    y_out: float = 25.0
    T_glass_C: float = 744.0                      # uniform glass temperature when no field is given
    ripple: Optional[Callable] = None             # w(z) in mm, added to y_out (flat walls only)
    ripple_d: Optional[Callable] = None           # dw/dz
    T_field: Optional[Callable] = None            # T(x, y, z) in C inside the glass
    gradT: Optional[Callable] = None              # grad T (x, y, z) -> (k,3) in K/mm
    n_steps: int = 24
    gas_n: float = 1.000127                       # BYU recipe A at 740 C (n_gas)
    air_n: float = 1.000276                       # room air, 470 nm

    def thickness(self):
        return self.r_out - self.r_in if self.kind == "round" else self.y_out - self.y_in


def _hit_cyl(p, d, R):
    """Next hit of the cylinder y^2 + z^2 = R^2 along d from p (from outside: the nearer root; from inside: the
    root ahead); returns t."""
    a = d[:, 1] ** 2 + d[:, 2] ** 2
    b = 2 * (p[:, 1] * d[:, 1] + p[:, 2] * d[:, 2])
    c = p[:, 1] ** 2 + p[:, 2] ** 2 - R ** 2
    disc = b * b - 4 * a * c
    if np.any(disc < 0):
        raise ValueError("ray misses the cylinder")
    sq = np.sqrt(disc)
    t1, t2 = (-b - sq) / (2 * a), (-b + sq) / (2 * a)
    # entering from outside the cylinder (c > 0): the nearer root; leaving from inside (c < 0): the larger root
    return np.where(c > 0, np.minimum(t1, t2), np.maximum(t1, t2))


def _hit_plane(p, d, y0, ripple=None):
    t = (y0 - p[:, 1]) / d[:, 1]
    if ripple is None:
        return t
    for _ in range(6):                             # Newton on y(t) - y0 - w(z(t)) = 0
        z = p[:, 2] + t * d[:, 2]
        f = p[:, 1] + t * d[:, 1] - y0 - ripple(z)
        t = t - f / d[:, 1]
    return t


def trace_back(w: Wall, x_i, z_i, y_f, ux, uz):
    """Backward trace from image points (object-space units) through the wall into the gas.

    x_i, z_i: (k,) image points; y_f: the focus plane (air coordinates); ux, uz: (k,) direction cosines in air
    (the NA disk). Returns (p, d): a point on each ray in the gas just inside the wall and its unit direction."""
    k = len(x_i)
    d = np.column_stack([ux, -np.sqrt(1.0 - ux ** 2 - uz ** 2), uz])
    p0 = np.column_stack([x_i, np.full(k, y_f), z_i])
    t0 = (60.0 - y_f) / d[:, 1]                    # start well outside the tube on the camera side
    p = p0 + t0[:, None] * d
    # outer surface
    if w.kind == "round":
        t = _hit_cyl(p, d, w.r_out)
        p = p + t[:, None] * d
        N = np.column_stack([np.zeros(k), p[:, 1], p[:, 2]]) / w.r_out
    else:
        t = _hit_plane(p, d, w.y_out, w.ripple)
        p = p + t[:, None] * d
        if w.ripple_d is None:
            N = np.tile([0.0, 1.0, 0.0], (k, 1))
        else:
            s = w.ripple_d(p[:, 2])
            N = np.column_stack([np.zeros(k), np.ones(k), -s]) / np.sqrt(1 + s * s)[:, None]
    n_out = n_fs(w.T_field(p[:, 0], p[:, 1], p[:, 2]) if w.T_field else np.full(k, w.T_glass_C))
    d = refract(d, N, np.full(k, w.air_n), n_out)
    # through the glass: straight, or marched through the index field
    if w.gradT is not None:
        # march along the ray; each step is a share of the straight-line distance left to the inner surface, and the
        # last step stops 5 % short of it, so the analytic hit below always starts from inside the glass
        for j in range(w.n_steps):
            t_left = _hit_cyl(p, d, w.r_in) if w.kind == "round" else (w.y_in - p[:, 1]) / d[:, 1]
            ds = t_left / (w.n_steps - j) * (0.95 if j == w.n_steps - 1 else 1.0)
            Tq = w.T_field(p[:, 0], p[:, 1], p[:, 2])
            n = n_fs(Tq)
            g = w.gradT(p[:, 0], p[:, 1], p[:, 2]) * dndT_fs(Tq)[:, None]          # grad n, 1/mm
            d = d + (g - np.sum(g * d, axis=1, keepdims=True) * d) / n[:, None] * ds[:, None]
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            p = p + ds[:, None] * d
    # inner surface
    if w.kind == "round":
        t = _hit_cyl(p, d, w.r_in)
        p = p + t[:, None] * d
        N = np.column_stack([np.zeros(k), p[:, 1], p[:, 2]]) / w.r_in
    else:
        t = _hit_plane(p, d, w.y_in)
        p = p + t[:, None] * d
        N = np.tile([0.0, 1.0, 0.0], (k, 1))
    n_in = n_fs(w.T_field(p[:, 0], p[:, 1], p[:, 2]) if w.T_field else np.full(k, w.T_glass_C))
    d = refract(d, N, n_in, np.full(k, w.gas_n))
    return p, d


def at_depth(p, d, y):
    """Where rays cross the plane at depth y (gas, straight lines): (x, z)."""
    t = (y - p[:, 1]) / d[:, 1]
    return p[:, 0] + t * d[:, 0], p[:, 2] + t * d[:, 2]


def pupil(na: float, n: int = 400, seed: int = 0):
    """Direction cosines filling the NA disk uniformly (a fixed Fibonacci spiral; the first ray is the chief ray)."""
    i = np.arange(n)
    r = na * np.sqrt((i + 0.5) / n)
    th = i * math.pi * (3 - math.sqrt(5))
    ux, uz = r * np.cos(th), r * np.sin(th)
    return np.concatenate([[0.0], ux]), np.concatenate([[0.0], uz])


def best_focus(w: Wall, z_i: float, y_o: float, na: float, guess: float):
    """Focus plane y_f (air) giving the smallest rms spot in z at depth y_o for the image point z_i."""
    ux, uz = pupil(na, 200)
    def rms(yf):
        p, d = trace_back(w, np.zeros(len(ux)), np.full(len(ux), z_i), yf, ux, uz)
        x, z = at_depth(p, d, y_o)
        return float(np.sqrt(np.mean((z - z.mean()) ** 2) + np.mean((x - x.mean()) ** 2)))
    lo, hi = guess - 4.0, guess + 4.0
    for _ in range(60):                              # golden-section search
        a = hi - (hi - lo) / 1.618
        b = lo + (hi - lo) / 1.618
        if rms(a) < rms(b):
            hi = b
        else:
            lo = a
    yf = 0.5 * (lo + hi)
    return yf, rms(yf)


def chief_z(w: Wall, z_i, y_f, y_o):
    """Object z seen by the chief ray of image point z_i at depth y_o (x = 0)."""
    z_i = np.atleast_1d(np.asarray(z_i, float))
    p, d = trace_back(w, np.zeros(len(z_i)), z_i, y_f, np.zeros(len(z_i)), np.zeros(len(z_i)))
    return at_depth(p, d, y_o)[1]


def image_of(w: Wall, z_obj, y_f, y_o, zi_grid=None):
    """Image z (object units) of an object point at depth y_o and height z_obj (chief-ray mapping, inverted)."""
    zi = np.linspace(FIELD_Z[0] - 2, FIELD_Z[1] + 2, 801) if zi_grid is None else zi_grid
    zo = chief_z(w, zi, y_f, y_o)
    order = np.argsort(zo)
    return np.interp(z_obj, zo[order], zi[order])


def spot(w: Wall, z_i, y_f, y_o, na, n=400):
    """Bundle crossing at depth y_o for image point z_i: (x, z) arrays, chief ray first."""
    ux, uz = pupil(na, n)
    p, d = trace_back(w, np.zeros(len(ux)), np.full(len(ux), z_i), y_f, ux, uz)
    return at_depth(p, d, y_o)
