"""Camera and feature geometry for calibrating HeatWave's 102746 photo (P1) against the part.

Part frame as in build.py: origin at the center of the heating surface (rim top), +Z out of it, runs along Y,
stem along -Z. Units mm. Camera: pinhole, OpenCV convention (x right, y down, z forward), square pixels,
no skew; X_cam = R @ X + T; u = f X/Z + cx, v = f Y/Z + cy.

Each feature is a 3D curve the photo shows as an edge: circles of the rim, the field, the back edge and the
stem end, and the limb (silhouette) lines of the button side, the stem and the two leads. `sample(...)` returns
points in the part frame with the feature's name, already restricted to the part a camera at C can see.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from scipy.spatial.transform import Rotation

R_OD = 12.7  # Ø1.00 in., the scale reference (D1, high)


@dataclass
class Shape:
    """What the photo can measure. Defaults are drawing D1 (-01) values; P1 predates the dash numbers."""
    t: float = 7.62        # button thickness
    rf: float = 10.668     # field (recess) radius at the rim top
    d: float = 1.016       # recess depth (rim top to field floor)
    rs: float = 3.175      # stem radius
    ls: float = 25.4       # stem length below the button
    xl: float = 9.652      # lead |x|
    yl: float = -3.861     # lead y
    rl: float = 0.533      # lead outer radius (coil)
    ll: float = 31.75      # lead length below the button

    def vec(self, names):
        return np.array([getattr(self, n) for n in names], float)

    def with_vec(self, names, v):
        return replace(self, **{n: float(x) for n, x in zip(names, v)})


@dataclass
class Camera:
    rvec: np.ndarray
    tvec: np.ndarray
    f: float
    cx: float
    cy: float

    @property
    def R(self):
        return Rotation.from_rotvec(self.rvec).as_matrix()

    @property
    def C(self):
        """Camera center in the part frame."""
        return -self.R.T @ self.tvec

    def project(self, P):
        P = np.atleast_2d(P)
        Xc = P @ self.R.T + self.tvec
        z = Xc[:, 2]
        return np.c_[self.f * Xc[:, 0] / z + self.cx, self.f * Xc[:, 1] / z + self.cy], z


def look_at(C, target=(0, 0, 0), up=(0, 0, 1), roll_deg=0.0):
    """rvec, tvec of a camera at C looking at target with `up` (part frame) pointing up in the image."""
    C = np.asarray(C, float)
    zc = np.asarray(target, float) - C
    zc /= np.linalg.norm(zc)
    upv = np.asarray(up, float)
    xc = np.cross(zc, upv)          # image right
    xc /= np.linalg.norm(xc)
    yc = np.cross(zc, xc)           # image down
    Rm = np.vstack([xc, yc, zc])
    if roll_deg:
        Rm = Rotation.from_euler("z", roll_deg, degrees=True).as_matrix() @ Rm
    return Rotation.from_matrix(Rm).as_rotvec(), -Rm @ C


def circle(r, z, n=360, phi0=0.0, phi1=2 * np.pi):
    ph = np.linspace(phi0, phi1, n, endpoint=False)
    return np.c_[r * np.cos(ph), r * np.sin(ph), np.full_like(ph, z)], ph


def limb_angles(C, x0, y0, r):
    """Angles phi of the two silhouette generators of the vertical cylinder (axis through (x0, y0)) seen from C:
    the outward normal (cos phi, sin phi) is perpendicular to the ray, cos(phi)*a + sin(phi)*b = r."""
    a, b = C[0] - x0, C[1] - y0
    rho = np.hypot(a, b)
    if rho <= r:
        return []
    base = np.arctan2(b, a)
    dphi = np.arccos(np.clip(r / rho, -1, 1))
    return [base + dphi, base - dphi]


def front_facing(C, P, nrm):
    return np.einsum("ij,ij->i", C[None, :] - P, nrm) > 0


def sample(shape: Shape, C, which=None, n_circle=360, step=0.25):
    """Feature points (part frame) visible from camera center C, as {name: (N,3) array}. Occlusion by the
    button of the stem and leads is handled later in image space (`button_silhouette`)."""
    s = shape
    out = {}

    def want(k):
        return which is None or k in which

    if want("rim_top"):
        out["rim_top"] = circle(R_OD, 0.0, n_circle)[0]
    if want("back_edge"):
        P, ph = circle(R_OD, -s.t, n_circle)
        nrm = np.c_[np.cos(ph), np.sin(ph), 0 * ph]
        out["back_edge"] = P[front_facing(C, P, nrm)]
    if want("side_limbs"):
        pts = []
        for ph in limb_angles(C, 0, 0, R_OD):
            z = np.arange(-s.t, 0, step)
            pts.append(np.c_[np.full_like(z, R_OD * np.cos(ph)), np.full_like(z, R_OD * np.sin(ph)), z])
        out["side_limbs"] = np.vstack(pts) if pts else np.zeros((0, 3))
    if want("field_top"):
        out["field_top"] = circle(s.rf, 0.0, n_circle)[0]
    if want("field_floor"):
        P, ph = circle(s.rf, -s.d, n_circle)
        inward = -np.c_[np.cos(ph), np.sin(ph), 0 * ph]
        out["field_floor"] = P[front_facing(C, P, inward)]
    if want("stem_limbs"):
        pts = []
        for ph in limb_angles(C, 0, 0, s.rs):
            z = np.arange(-s.t - s.ls, -s.t, step)
            pts.append(np.c_[np.full_like(z, s.rs * np.cos(ph)), np.full_like(z, s.rs * np.sin(ph)), z])
        out["stem_limbs"] = np.vstack(pts) if pts else np.zeros((0, 3))
    if want("stem_end"):
        P, ph = circle(s.rs, -s.t - s.ls, 180)
        nrm = np.c_[np.cos(ph), np.sin(ph), 0 * ph]
        out["stem_end"] = P[front_facing(C, P, nrm)]
    for sx, key in ((1, "lead_px"), (-1, "lead_nx")):
        if want(key):
            pts = []
            x0, y0 = sx * s.xl, s.yl
            for ph in limb_angles(C, x0, y0, s.rl):
                z = np.arange(-s.t - s.ll, -s.t, step)
                pts.append(np.c_[x0 + s.rl * np.cos(ph) + 0 * z, y0 + s.rl * np.sin(ph) + 0 * z, z])
            out[key] = np.vstack(pts) if pts else np.zeros((0, 3))
    return out


def button_silhouette(cam: Camera, shape: Shape, n=720):
    """Image polygon of the button (rim top far half + side + back edge near half), for occlusion tests."""
    P_top, _ = circle(R_OD, 0.0, n)
    P_bot, _ = circle(R_OD, -shape.t, n)
    pts = np.vstack([cam.project(P_top)[0], cam.project(P_bot)[0]])
    from scipy.spatial import ConvexHull
    h = ConvexHull(pts)
    return pts[h.vertices]


# ------------------------------------------------------------------ fixed-parameter feature points
CIRCLES = {  # name: (radius attr or value, z expression)
    "rim_top": (lambda s: R_OD, lambda s: 0.0),
    "back_edge": (lambda s: R_OD, lambda s: -s.t),
    "field_top": (lambda s: s.rf, lambda s: 0.0),
    "field_floor": (lambda s: s.rf, lambda s: -s.d),
    "stem_end": (lambda s: s.rs, lambda s: -s.t - s.ls),
}
LIMBS = {  # name: (axis x, axis y, radius, z_top, length) as functions of the shape; side 0/1
    "side_limbs": lambda s: (0.0, 0.0, R_OD, 0.0, s.t),
    "stem_limbs": lambda s: (0.0, 0.0, s.rs, -s.t, s.ls),
    "lead_px": lambda s: (s.xl, s.yl, s.rl, -s.t, s.ll),
    "lead_nx": lambda s: (-s.xl, s.yl, s.rl, -s.t, s.ll),
}


def feature_points(shape: Shape, C, name, params):
    """3D points of feature `name` at fixed sample parameters: angles for circles, (side, s) rows for limbs
    (s in [0, 1] from the top of the limb down). Also returns 3D tangents for the image normal."""
    if name in CIRCLES:
        r, z = CIRCLES[name][0](shape), CIRCLES[name][1](shape)
        ph = np.asarray(params, float)
        P = np.c_[r * np.cos(ph), r * np.sin(ph), np.full_like(ph, z)]
        T = np.c_[-np.sin(ph), np.cos(ph), 0 * ph]
        return P, T
    x0, y0, r, ztop, L = LIMBS[name](shape)
    prm = np.asarray(params, float).reshape(-1, 2)
    ang = limb_angles(C, x0, y0, r)
    if len(ang) < 2:
        ang = [0.0, np.pi]
    ph = np.where(prm[:, 0] < 0.5, ang[0], ang[1])
    z = ztop - L * prm[:, 1]
    P = np.c_[x0 + r * np.cos(ph), y0 + r * np.sin(ph), z]
    T = np.c_[0 * z, 0 * z, np.ones_like(z)]
    return P, T


def visible_params(shape: Shape, C, name, n_circle=360, n_line=120):
    """Sample parameters of `name` that face the camera (occlusion by the button is tested in the image)."""
    if name in CIRCLES:
        ph = np.linspace(0, 2 * np.pi, n_circle, endpoint=False)
        if name in ("rim_top", "field_top"):
            return ph
        P, _ = feature_points(shape, C, name, ph)
        nrm = np.c_[np.cos(ph), np.sin(ph), 0 * ph]
        if name == "field_floor":
            nrm = -nrm
        return ph[front_facing(C, P, nrm)]
    s = (np.arange(n_line) + 0.5) / n_line
    return np.r_[np.c_[np.zeros_like(s), s], np.c_[np.ones_like(s), s]]
