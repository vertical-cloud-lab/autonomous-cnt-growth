#!/usr/bin/env python3
"""Measure a thread's form and phase in a maker's cached CAD file (read only, for fitting threads.py parameters).

    python cad/library/standards/fit_thread.py mcmaster-carr/91292A113 --pitch 0.5 --z 1 9
    python cad/library/standards/fit_thread.py swagelok/SS-400-3 --pitch 1.27 --axis 1 0 0 --center 0 0 0 --z 20 30

The file is loaded in the part frame (part.yaml's transform) through libcad, its faces meshed finely and sampled, and
each sample near the thread (the given z band along the axis, the radial band) unwrapped onto one pitch:
u = (z - s P theta / 2 pi) mod P, s = +1 for a right-hand thread. Printed: the radii of the two flats, their axial
widths and the flank angle from a straight-line fit of each flank, and the phase in threads.py's convention (the middle
of the flat at the major diameter where the thread crosses the +X half-plane, mod P), with the RMS of the flank fit.
Nothing is written; the vendor file stays in the private cache.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

LIB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LIB))
import fidelity_gates as F  # noqa: E402
import libcad as L  # noqa: E402


def _frame(axis, center):
    """Rotation taking `axis` to +Z (rows of an orthonormal basis), and the center."""
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    ref = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    if abs(a[2]) > 0.999:
        ref = np.array([1.0, 0, 0])
    x = ref - a * np.dot(ref, a)
    x /= np.linalg.norm(x)
    y = np.cross(a, x)
    return np.vstack([x, y, a]), np.asarray(center, float)


def unwrap(pts, pitch, hand, axis=(0, 0, 1), center=(0, 0, 0), xref=None):
    rot, c = _frame(axis, center)
    if xref is not None:                      # the in-plane direction that is angle 0
        xr = np.asarray(xref, float)
        xr = xr - rot[2] * np.dot(xr, rot[2])
        xr /= np.linalg.norm(xr)
        rot = np.vstack([xr, np.cross(rot[2], xr), rot[2]])
    q = (pts - c) @ rot.T
    r = np.hypot(q[:, 0], q[:, 1])
    th = np.arctan2(q[:, 1], q[:, 0])
    s = 1.0 if hand == "right" else -1.0
    u = np.mod(q[:, 2] - s * pitch * th / (2 * np.pi), pitch)
    return u, r, q[:, 2], th


def circ_mean(u, p):
    a = 2 * np.pi * u / p
    return float(np.mod(np.arctan2(np.sin(a).mean(), np.cos(a).mean()) * p / (2 * np.pi), p))


def fit(u, r, pitch, tol=0.01):
    # percentiles, not extremes: a few samples of a maker's B-spline faces come from mesh triangles that cut across
    # the face (off the file's own surface), and would set the radii
    R, rmin = float(np.percentile(r, 99.9)), float(np.percentile(r, 1.0))
    d = R - rmin
    top = r > R - tol * d
    bot = r < rmin + tol * d
    u_major = circ_mean(u[top], pitch)
    u_minor = circ_mean(u[bot], pitch)
    fl = (r > rmin + 0.15 * d) & (r < R - 0.15 * d)
    du = np.mod(u[fl] - u_major + pitch / 2, pitch) - pitch / 2
    out = dict(r_major=R, r_minor=rmin, depth=d, phase=u_major, minor_flat_center=u_minor,
               minor_offset=float(np.mod(u_minor - u_major, pitch)))
    for name, side in (("upper", du > 0), ("lower", du < 0)):
        A = np.c_[np.ones(side.sum()), R - r[fl][side]]
        coef, *_ = np.linalg.lstsq(A, np.abs(du[side]), rcond=None)
        res = np.abs(du[side]) - A @ coef
        out[name] = dict(half_flat=float(coef[0]), tan_half=float(coef[1]),
                         angle_deg=float(2 * math.degrees(math.atan(coef[1]))), rms=float(np.sqrt(np.mean(res ** 2))),
                         n=int(side.sum()))
    a = (out["upper"]["half_flat"] + out["lower"]["half_flat"])
    t = (out["upper"]["tan_half"] + out["lower"]["tan_half"]) / 2
    out["major_flat"] = a
    out["minor_flat"] = pitch - a - 2 * t * d
    out["asym"] = out["upper"]["half_flat"] - out["lower"]["half_flat"]   # > 0: the crest flat's middle sits above phase
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ref")
    ap.add_argument("--pitch", type=float, required=True)
    ap.add_argument("--hand", default="right", choices=["right", "left"])
    ap.add_argument("--axis", type=float, nargs=3, default=(0, 0, 1))
    ap.add_argument("--center", type=float, nargs=3, default=(0, 0, 0))
    ap.add_argument("--xref", type=float, nargs=3, default=None, help="direction of angle 0 (default: the frame's)")
    ap.add_argument("--z", type=float, nargs=2, default=(-1e9, 1e9), help="band along the axis")
    ap.add_argument("--r", type=float, nargs=2, default=(0.0, 1e9), help="radial band")
    ap.add_argument("--types", default="bspline,cylinder", help="face types to sample")
    ap.add_argument("--spacing", type=float, default=0.02)
    a = ap.parse_args()
    mod = L.load_module(a.ref)
    v = F.vendor_in_part_frame(mod, Path(mod.__file__).resolve().parent)
    if v is None:
        print("vendor file not cached")
        return 1
    faces = F.mesh_faces(F.compound(v), lin=0.002)
    pts, fid, _ = F.sample(faces, a.spacing)
    ft = np.array([faces[i][2] for i in fid])
    keep = np.isin(ft, [F.FACE_TYPES.index(t) for t in a.types.split(",")])
    u, r, z, _ = unwrap(pts, a.pitch, a.hand, a.axis, a.center, a.xref)
    sel = keep & (z >= a.z[0]) & (z <= a.z[1]) & (r >= a.r[0]) & (r <= a.r[1])
    out = fit(u[sel], r[sel], a.pitch)
    print(f"{a.ref}: {sel.sum()} samples, P {a.pitch}, {a.hand} hand")
    print(f"  flats: major r {out['r_major']:.4f}, minor r {out['r_minor']:.4f}, depth {out['depth']:.4f} "
          f"({out['depth'] / (a.pitch * math.sqrt(3) / 2):.4f} H)")
    print(f"  flat widths: at the major {out['major_flat']:.4f} ({out['major_flat'] / a.pitch:.4f} P), at the minor "
          f"{out['minor_flat']:.4f} ({out['minor_flat'] / a.pitch:.4f} P)")
    for k in ("upper", "lower"):
        f = out[k]
        print(f"  {k} flank: angle {f['angle_deg']:.3f} deg (included, if symmetric), half flat {f['half_flat']:.4f}, "
              f"rms {f['rms']:.5f}, n {f['n']}")
    print(f"  phase (middle of the major flat at angle 0) {out['phase']:.4f}; minor flat's middle {out['minor_offset']:.4f}"
          f" past it; flank asymmetry {out['asym']:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
