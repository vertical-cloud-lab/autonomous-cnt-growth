#!/usr/bin/env python3
"""Visibility-planned cameras, occluder transparency and the visibility metric for the animated assembly
(issue 41). Imported by animate_assembly.py; nothing here knows the instrument. It works on named actors (a
mesh and its transform), sample points on their surfaces, and a camera.

The metric (logged for every rendered frame). A second off-screen plotter draws depth only (no lighting,
no anti-aliasing) with a field of view K_WIDE times the movie's (tangent of the half-angle), so a part cut by
the frame's edge is still drawn whole there and the share of it inside the frame can be counted. Every part
carries area-weighted sample points with normals. A point counts as **visible** in a frame when it faces the
camera, lies inside the frame and outside every overlay box (title, caption, BOM panel, legend, labels),
and no surface drawn at more than SEE_THROUGH_MAX opacity lies in front of it (z-buffer test, tolerance
1.5 mm + 0.4 % of the depth, 3 x 3 pixel max filter on both passes).

    part fraction = visible points of the active part
                    / its points that the active part itself does not hide (its own depth pass, no frame edge)
    mate fraction = the same for the joint points, with the active part and its mates drawn in the own pass

Joint points are the surface points of the active part and of each mate (a part already fitted within
MATE_GAP of it when seated) that lie within JOINT_ZONE of the other body: flange faces and rims, bolt holes,
tube ends, the seat under a part. Because the own pass draws both sides of the joint, the faces the joint
itself closes (a flange face pressed on a flange face) do not count against the view; everything else in
front, the frame edge and the overlay boxes do.

Camera planning. For each step, candidate directions around the subject (12 azimuths x 4 elevations, plus
the current direction) are framed so the subject's bounding sphere fills the frame's free area (left of the
BOM panel, between the title and the legend), and scored by the fractions above with every fitted part
drawn opaque (so a view that needs less ghosting wins), the on-screen size of the part, how much of the
joint faces the camera, how square the view is to the insertion path, elevation, and how far the camera
must turn from where it is. The best is used; then every part that still hides the active part or its joint
in that view is ghosted (or, when it is a mate or encloses the part, cut away with a section plane).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# --- the transparency language: the same in every frame, explained by the legend ---------------------------
GHOST_OPACITY = 0.15          # anything between the camera and the active part or its joint (asked: 10 to 30 %)
GHOST_EDGE_OPACITY = 0.55     # a ghost's feature edges, drawn so its shape still reads
SEE_THROUGH_MAX = 0.30        # drawn at or below this opacity: see-through in the metric
MUTE_TOWARD = (0.93, 0.935, 0.94)   # fitted parts: color blended this far toward a light gray
MUTE_AMOUNT = 0.60
ACTIVE_EDGE = (0.90, 0.42, 0.00)    # outline on the part being fitted
SECTION_EDGE = (0.78, 0.08, 0.08)   # outline where a section plane cuts a part
GHOST_EDGE = (0.38, 0.40, 0.44)

TARGET_PART = 0.70            # issue 41: visible fraction of the active part while the joint is made
TARGET_MATE = 0.90            # ... and of its mating features
K_WIDE = 2.0                  # the depth pass sees K_WIDE times the frame
VIEW_ANGLE = 30.0             # degrees, vertical, as the movie
TAN_HALF = math.tan(math.radians(VIEW_ANGLE / 2))
MATE_GAP = 2.0                # mm: an already-fitted part this close to the seated part is a mate
JOINT_ZONE = 4.0              # mm: joint points lie this close to the other side of the joint
ZUP = np.array([0.0, 0.0, 1.0])


def smootherstep(x: float) -> float:
    """Zero velocity and acceleration at both ends (camera moves)."""
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def direction(az_deg: float, el_deg: float) -> np.ndarray:
    a, e = math.radians(az_deg), math.radians(el_deg)
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


def az_el(u) -> tuple[float, float]:
    u = unit(u)
    return math.degrees(math.atan2(u[1], u[0])) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, u[2]))))


def angle_deg(a, b) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(unit(a), unit(b)))))))


def slerp(a, b, x: float) -> np.ndarray:
    a, b = unit(a), unit(b)
    dot = max(-1.0, min(1.0, float(a @ b)))
    w = math.acos(dot)
    if w < 1e-6:
        return a
    if w > math.pi - 1e-3:                      # opposite: go round through the horizontal perpendicular
        mid = unit(np.cross(a, ZUP)) if abs(a[2]) < 0.99 else np.array([1.0, 0.0, 0.0])
        return slerp(a, mid, 2 * x) if x < 0.5 else slerp(mid, b, 2 * x - 1)
    return (math.sin((1 - x) * w) * a + math.sin(x * w) * b) / math.sin(w)


@dataclass
class Shot:
    """A camera: subject center c (mm), unit vector u from the subject to the camera, distance d (mm), and
    where the subject's center sits on screen (normalized device coordinates, x right, y up)."""
    c: np.ndarray
    u: np.ndarray
    d: float
    off: tuple = (0.0, 0.0)
    info: dict = field(default_factory=dict)

    def pos_focal(self, aspect: float, tan_half: float = TAN_HALF):
        c, u = np.asarray(self.c, float), unit(self.u)
        pos = c + u * self.d
        F = -u
        R = np.cross(F, ZUP)
        R = unit(R) if np.linalg.norm(R) > 1e-9 else np.array([1.0, 0.0, 0.0])
        U = np.cross(R, F)
        focal = c - R * self.off[0] * self.d * aspect * tan_half - U * self.off[1] * self.d * tan_half
        return pos, focal

    def az_el(self):
        return az_el(self.u)


def lerp_shot(s0: Shot, s1: Shot, x: float, eased: bool = True) -> Shot:
    if eased:
        x = smootherstep(x)
    c = np.asarray(s0.c, float) * (1 - x) + np.asarray(s1.c, float) * x
    d = math.exp(math.log(s0.d) * (1 - x) + math.log(s1.d) * x)
    off = tuple(a * (1 - x) + b * x for a, b in zip(s0.off, s1.off))
    return Shot(c, slerp(s0.u, s1.u, x), d, off, dict(s1.info))


def move_seconds(s0: Shot, s1: Shot) -> float:
    """Length of an eased camera move: longer for a bigger turn or zoom (seconds)."""
    turn = angle_deg(s0.u, s1.u)
    zoom = abs(math.log(max(s1.d, 1.0) / max(s0.d, 1.0)))
    pan = np.linalg.norm(np.asarray(s1.c, float) - np.asarray(s0.c, float)) / max(min(s0.d, s1.d), 1.0)
    return min(2.2, max(0.6, 0.45 + turn / 95.0 + 0.45 * zoom + 0.35 * min(pan, 2.0)))


# --- surface samples ------------------------------------------------------------------------------------------
def triangles(mesh):
    """(V, F) of a pyvista mesh or a trimesh."""
    if hasattr(mesh, "faces") and hasattr(mesh, "vertices") and not hasattr(mesh, "n_cells"):
        return np.asarray(mesh.vertices, float), np.asarray(mesh.faces, int)
    m = mesh if mesh.is_all_triangles else mesh.triangulate()
    return np.asarray(m.points, float), m.faces.reshape(-1, 4)[:, 1:].astype(int)


def sample_surface(mesh, n: int, seed: int = 0, box=None):
    """Area-weighted points and unit normals on a mesh (local coordinates); `box` (lo, hi) keeps only the
    triangles that touch it and the points inside it. Returns (P, N, total area sampled)."""
    V, F = triangles(mesh)
    if len(F) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3)), 0.0
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    if box is not None:
        lo, hi = np.asarray(box[0], float), np.asarray(box[1], float)
        tlo = np.minimum(np.minimum(a, b), c)
        thi = np.maximum(np.maximum(a, b), c)
        k = np.all(thi >= lo, axis=1) & np.all(tlo <= hi, axis=1)
        a, b, c = a[k], b[k], c[k]
        if len(a) == 0:
            return np.zeros((0, 3)), np.zeros((0, 3)), 0.0
    cr = np.cross(b - a, c - a)
    ar = 0.5 * np.linalg.norm(cr, axis=1)
    k = ar > 1e-10
    a, b, c, cr, ar = a[k], b[k], c[k], cr[k], ar[k]
    tot = float(ar.sum())
    if tot <= 0 or n <= 0:
        return np.zeros((0, 3)), np.zeros((0, 3)), 0.0
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(ar), int(n), p=ar / tot)
    r1, r2 = rng.random(len(idx)), rng.random(len(idx))
    s = np.sqrt(r1)
    P = (1 - s)[:, None] * a[idx] + (s * (1 - r2))[:, None] * b[idx] + (s * r2)[:, None] * c[idx]
    N = cr[idx] / (2 * ar[idx])[:, None]
    if box is not None:
        k = np.all(P >= lo - 1e-6, axis=1) & np.all(P <= hi + 1e-6, axis=1)
        P, N = P[k], N[k]
    return P, N, tot


def apply(M, P, N=None):
    """World points (and normals) from local ones under the 4 x 4 transform M."""
    M = np.asarray(M, float)
    Pw = P @ M[:3, :3].T + M[:3, 3]
    return (Pw, N @ M[:3, :3].T) if N is not None else Pw


def world_box(bounds_local, M):
    """World AABB (lo, hi) of a local AABB (xmin, xmax, ymin, ymax, zmin, zmax) under M."""
    b = bounds_local
    corners = np.array([[x, y, z] for x in b[0:2] for y in b[2:4] for z in b[4:6]], float)
    w = apply(M, corners)
    return w.min(0), w.max(0)


def joint_points(active: dict, installed: dict, n_side: int = 700, seed: int = 0):
    """Mates and joint points of a move at its seated pose.

    active, installed: {key: (mesh, M world at the seated pose)}. Returns (mates: {key: gap mm},
    joint: {key: (P_local, N_local)}) with up to n_side points on the active side and n_side on the mates'."""
    from scipy.spatial import cKDTree
    act = {}
    for k, (m, M) in active.items():
        V, F = triangles(m)
        if len(F) == 0:
            continue
        area = 0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum()
        P, N, _ = sample_surface(m, int(min(60000, max(3000, area / 3.0))), seed)
        act[k] = (P, N, M) + apply(M, P, N)
    if not act:
        return {}, {}
    AW = np.vstack([v[3] for v in act.values()])
    tree_a = cKDTree(AW)
    lo, hi = AW.min(0) - (MATE_GAP + JOINT_ZONE + 2), AW.max(0) + (MATE_GAP + JOINT_ZONE + 2)
    mates, joint, near_a = {}, {}, np.zeros(len(AW), bool)
    for k, (m, M) in installed.items():
        if k in active:
            continue
        b = np.asarray(m.bounds, float)
        wlo, whi = world_box(b, M)
        if np.any(whi < lo) or np.any(wlo > hi):
            continue
        Minv = np.linalg.inv(np.asarray(M, float))
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        cl = apply(Minv, corners)
        box = (cl.min(0), cl.max(0))
        P, N, ar = sample_surface(m, 1, seed, box=box)        # area of the near triangles
        if ar <= 0:
            continue
        P, N, _ = sample_surface(m, int(min(80000, max(2000, ar / 3.0))), seed + 1, box=box)
        if len(P) == 0:
            continue
        PW, NW = apply(M, P, N)
        d, _ = tree_a.query(PW, distance_upper_bound=MATE_GAP + 2.0)
        if not np.isfinite(d).any() or d.min() > MATE_GAP + 1.5:     # 1.5 mm: the samples' spacing
            continue
        mates[k] = float(d.min())
        dz, _ = tree_a.query(PW, distance_upper_bound=JOINT_ZONE + 1.5)
        sel = np.isfinite(dz)
        joint[k] = (P[sel], N[sel])
        tree_m = cKDTree(PW[sel]) if sel.any() else None
        if tree_m is not None:
            da, _ = tree_m.query(AW, distance_upper_bound=JOINT_ZONE + 1.5)
            near_a |= np.isfinite(da)
    i0 = 0
    for k, (P, N, M, PW, NW) in act.items():
        sel = near_a[i0:i0 + len(P)]
        i0 += len(P)
        if sel.any():
            joint[k] = (P[sel], N[sel])
    # thin out: n_side points on each side, spread over the owners by count
    rng = np.random.default_rng(seed + 7)

    def thin(keys):
        tot = sum(len(joint[k][0]) for k in keys)
        for k in keys:
            P, N = joint[k]
            want = max(1, int(round(n_side * len(P) / tot))) if tot > n_side else len(P)
            if len(P) > want:
                i = rng.choice(len(P), want, replace=False)
                joint[k] = (P[i], N[i])
    thin([k for k in joint if k in active])
    thin([k for k in joint if k not in active])
    return mates, joint


def contains(mesh, M, point, n_dirs: int = 26) -> float:
    """Share of rays from `point` (world) in n_dirs directions that hit the mesh: 'is the point inside it'."""
    import trimesh
    V, F = triangles(mesh)
    tm = trimesh.Trimesh(apply(M, V), F, process=False)
    dirs = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                if x or y or z:
                    dirs.append(unit((x, y, z)))
    dirs = np.array(dirs[:n_dirs])
    hit = tm.ray.intersects_any(np.repeat(np.asarray(point, float)[None], len(dirs), 0), dirs)
    return float(np.mean(hit))


# --- the depth pass and the metric ---------------------------------------------------------------------------
class DepthView:
    """Off-screen depth renderer that shares the movie's meshes. `state` maps actor keys to (M, planes):
    only those actors are drawn; planes are (origin, normal) section planes (the normal's side is kept)."""

    def __init__(self, frame_size, scale: float = 0.25):
        import pyvista as pv
        import vtk
        from vtk.util.numpy_support import vtk_to_numpy
        self.vtk, self.v2n = vtk, vtk_to_numpy
        self.W, self.H = frame_size
        self.w, self.h = int(round(self.W * scale)), int(round(self.H * scale))
        self.Wv, self.Hv = int(round(K_WIDE * self.w)), int(round(K_WIDE * self.h))
        pl = pv.Plotter(off_screen=True, window_size=(self.Wv, self.Hv))
        pl.set_background("white")
        pl.ren_win.SetMultiSamples(0)
        self.pl, self.rw, self.ren = pl, pl.ren_win, pl.renderer
        self.aspect = self.W / self.H
        self.wide_angle = 2 * math.degrees(math.atan(K_WIDE * TAN_HALF))
        self.actors, self.meshes, self._M, self._planes, self._vis = {}, {}, {}, {}, {}
        self.arr = vtk.vtkFloatArray()
        self.renders = 0

    def add(self, key, mesh):
        a = self.pl.add_mesh(mesh, color="white", lighting=False, reset_camera=False)
        a.SetVisibility(False)
        self.actors[key], self.meshes[key] = a, mesh
        self._vis[key], self._M[key], self._planes[key] = False, None, ()

    def _set(self, key, st):
        a = self.actors[key]
        if st is None:
            if self._vis[key]:
                a.SetVisibility(False)
                self._vis[key] = False
            return
        M, planes = st
        if not self._vis[key]:
            a.SetVisibility(True)
            self._vis[key] = True
        if self._M[key] is None or not np.array_equal(self._M[key], M):
            a.user_matrix = np.asarray(M, float)
            self._M[key] = np.array(M, float)
        pk = tuple((tuple(np.round(o, 4)), tuple(np.round(n, 6))) for o, n in planes)
        if pk != self._planes[key]:
            mp = a.GetMapper()
            mp.RemoveAllClippingPlanes()
            for o, n in pk:
                p = self.vtk.vtkPlane()
                p.SetOrigin(*o)
                p.SetNormal(*n)
                mp.AddClippingPlane(p)
            self._planes[key] = pk

    def depth(self, state: dict, pos, focal) -> np.ndarray:
        """Eye depth (mm along the view axis) of the nearest drawn surface per pixel of the wide image; inf = none."""
        for k in self.actors:
            self._set(k, state.get(k))
        cam = self.ren.GetActiveCamera()
        cam.SetPosition(*map(float, pos))
        cam.SetFocalPoint(*map(float, focal))
        cam.SetViewUp(0.0, 0.0, 1.0)
        cam.SetViewAngle(self.wide_angle)
        self.ren.ResetCameraClippingRange()
        n, f = cam.GetClippingRange()
        n = max(n, 0.5)
        cam.SetClippingRange(n, f)
        self.rw.Render()
        self.rw.GetZbufferData(0, 0, self.Wv - 1, self.Hv - 1, self.arr)
        self.renders += 1
        z = self.v2n(self.arr).reshape(self.Hv, self.Wv)[::-1].astype(float)
        ze = 2 * f * n / ((f + n) - (2 * z - 1) * (f - n))
        ze[z >= 1.0 - 1e-7] = np.inf
        return ze

    # projection ------------------------------------------------------------------------------------------
    def project(self, P, pos, focal):
        pos, focal = np.asarray(pos, float), np.asarray(focal, float)
        F = unit(focal - pos)
        R = unit(np.cross(F, ZUP))
        U = np.cross(R, F)
        D = P - pos
        ze = D @ F
        with np.errstate(divide="ignore", invalid="ignore"):
            zs = np.where(ze > 1e-6, ze, np.nan)
            xn = (D @ R) / (zs * TAN_HALF * self.aspect)
            yn = (D @ U) / (zs * TAN_HALF)
        return np.nan_to_num(xn, nan=9.0), np.nan_to_num(yn, nan=9.0), ze

    def lookup(self, Z, xn, yn):
        xw, yw = xn / K_WIDE, yn / K_WIDE
        inside = (np.abs(xw) < 1) & (np.abs(yw) < 1)
        col = np.clip(((xw + 1) * 0.5 * self.Wv).astype(int), 0, self.Wv - 1)
        row = np.clip(((1 - yw) * 0.5 * self.Hv).astype(int), 0, self.Hv - 1)
        return Z[row, col], inside

    @staticmethod
    def maxf(Z):
        from scipy.ndimage import maximum_filter
        return maximum_filter(Z, size=3, mode="nearest")

    def in_frame(self, xn, yn, rects=()):
        ok = (np.abs(xn) <= 1) & (np.abs(yn) <= 1)
        px, py = (xn + 1) * 0.5 * self.W, (1 - yn) * 0.5 * self.H
        for x0, y0, x1, y1 in rects:
            ok &= ~((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1))
        return ok

    @staticmethod
    def tol(ze):
        return 1.5 + 0.004 * np.abs(ze)

    def fraction(self, P, N, Zself_m, Zscene_m, pos, focal, rects=()):
        """(visible share or None, points counted, own-visible share of the front-facing points) for world
        points P with normals N; Z*_m are max-filtered depth images."""
        if len(P) == 0:
            return None, 0, 0.0
        pos = np.asarray(pos, float)
        xn, yn, ze = self.project(P, pos, focal)
        front = (np.einsum("ij,ij->i", N, pos - P) > 0) & (ze > 1.0)
        zs, inside = self.lookup(Zself_m, xn, yn)
        own = front & (~inside | (ze <= zs + self.tol(ze)))
        zc, _ = self.lookup(Zscene_m, xn, yn)
        vis = own & inside & (ze <= zc + self.tol(ze)) & self.in_frame(xn, yn, rects)
        den = int(own.sum())
        exposure = float(own.sum()) / max(1, len(P))
        return (float(vis.sum()) / den if den else None), den, exposure

    def screen_share(self, Z) -> float:
        """Share of the frame (the wide image's central part) covered by drawn surfaces."""
        r0, r1 = int(self.Hv * (1 - 1 / K_WIDE) / 2), int(self.Hv * (1 + 1 / K_WIDE) / 2)
        c0, c1 = int(self.Wv * (1 - 1 / K_WIDE) / 2), int(self.Wv * (1 + 1 / K_WIDE) / 2)
        return float(np.isfinite(Z[r0:r1, c0:c1]).mean())

    def measure(self, scene: dict, act_keys, joint_keys, act_pts, joint_pts, pos, focal, rects=()):
        """Visible fractions of the active part and of the joint in a frame. scene: {key: (M, planes)} of the
        actors that hide what is behind them; act_pts, joint_pts: (P, N) world arrays."""
        Zs = self.maxf(self.depth(scene, pos, focal))
        Za_raw = self.depth({k: scene[k] for k in act_keys if k in scene}, pos, focal)
        out = dict(part=None, mate=None, n_part=0, n_mate=0, size=self.screen_share(Za_raw))
        out["part"], out["n_part"], out["exp_part"] = self.fraction(*act_pts, self.maxf(Za_raw), Zs, pos, focal, rects)
        if joint_pts is not None and len(joint_pts[0]):
            Zj = self.maxf(self.depth({k: scene[k] for k in joint_keys if k in scene}, pos, focal))
            out["mate"], out["n_mate"], out["exp_mate"] = self.fraction(*joint_pts, Zj, Zs, pos, focal, rects)
        return out

    def occluders(self, scene: dict, candidates, pts, pos, focal, min_share: float = 0.01) -> dict:
        """{key: points it hides} for each candidate actor that lies in front of any of the points (P, N),
        each tested alone (so one behind another is found too). Prefilters by projected bounding box."""
        P, N = pts
        if len(P) == 0:
            return {}
        pos = np.asarray(pos, float)
        xn, yn, ze = self.project(P, pos, focal)
        front = (np.einsum("ij,ij->i", N, pos - P) > 0) & (ze > 1.0)
        _, inside = self.lookup(np.zeros((self.Hv, self.Wv)), xn, yn)
        live = front & inside
        if not live.any():
            return {}
        x0, x1, y0, y1 = xn[live].min(), xn[live].max(), yn[live].min(), yn[live].max()
        zmax = ze[live].max()
        out = {}
        for k in candidates:
            st = scene.get(k)
            if st is None:
                continue
            lo, hi = world_box(np.asarray(self.meshes[k].bounds, float), st[0])
            corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
            cx, cy, cz = self.project(corners, pos, focal)
            if cz.max() <= 1.0 or cz.min() > zmax:
                continue
            if (cz > 1.0).all() and (cx.max() < x0 or cx.min() > x1 or cy.max() < y0 or cy.min() > y1):
                continue
            Zk = self.depth({k: st}, pos, focal)
            zk, _ = self.lookup(Zk, xn, yn)
            hid = live & (zk < ze - self.tol(ze))
            if hid.sum() >= max(2, min_share * live.sum()):
                out[k] = int(hid.sum())
        return out


# --- framing and candidate scoring -------------------------------------------------------------------------
def safe_ndc(rect_px, W, H):
    x0, y0, x1, y1 = rect_px
    return (2 * x0 / W - 1, 1 - 2 * y1 / H, 2 * x1 / W - 1, 1 - 2 * y0 / H)


def frame(center, radius, u, safe, aspect, fill: float = 0.90, dmin: float = 110.0) -> Shot:
    """Shot from direction u whose view holds a sphere (center, radius) inside the safe rectangle (NDC)."""
    sx0, sy0, sx1, sy1 = safe
    shx, shy = (sx1 - sx0) / 2, (sy1 - sy0) / 2
    t = fill * min(shy * TAN_HALF, shx * TAN_HALF * aspect)
    d = max(radius * math.sqrt(1 + 1 / (t * t)), dmin)
    return Shot(np.asarray(center, float), unit(u), d, ((sx0 + sx1) / 2, (sy0 + sy1) / 2))


@dataclass
class Sample:
    """The scene at one instant of a move, for planning: scene {key: (M, planes)} drawn opaque, the active
    keys and points, the joint keys and points (world)."""
    scene: dict
    act_keys: list
    act_pts: tuple
    joint_keys: list
    joint_pts: tuple | None
    weight: float = 1.0


def plan(dv: DepthView, samples: list, center, radius, safe, prev: Shot | None, insert_dir=None,
         solids: list = (), elevations=(-10.0, 15.0, 35.0, 60.0), azimuths=None, el_pref: float = 30.0,
         fill: float = 0.90, dmin: float = 110.0, prefer=None, zmin: float | None = None):
    """Best shot for a move or a step, and the scored table of candidates (best first).

    solids: [(lo, hi)] world boxes the camera must not stand in; zmin: lowest camera height (the floor);
    prefer: extra directions to try."""
    azimuths = azimuths if azimuths is not None else list(range(0, 360, 30))
    dirs = [direction(a, e) for e in elevations for a in azimuths]
    if prev is not None:
        dirs.append(unit(prev.u))
    for p in (prefer or []):
        dirs.append(unit(p))
    ins = unit(insert_dir) if insert_dir is not None and np.linalg.norm(insert_dir) > 0 else None
    rows = []
    for u in dirs:
        s = frame(center, radius, u, safe, dv.aspect, fill, dmin)
        pos, focal = s.pos_focal(dv.aspect)
        if any(np.all(pos > lo - 15.0) and np.all(pos < hi + 15.0) for lo, hi in solids):
            continue
        if zmin is not None and pos[2] < zmin:
            continue
        vp = vm = sz = ej = 0.0
        wsum = 0.0
        for smp in samples:
            m = dv.measure(smp.scene, smp.act_keys, smp.joint_keys, smp.act_pts, smp.joint_pts, pos, focal)
            w = smp.weight
            wsum += w
            vp += w * (m["part"] or 0.0)
            vm += w * (m["mate"] if m["mate"] is not None else (m["part"] or 0.0))
            sz += w * m["size"]
            ej += w * m.get("exp_mate", m.get("exp_part", 0.0))
        vp, vm, sz, ej = vp / wsum, vm / wsum, sz / wsum, ej / wsum
        az, el = az_el(u)
        motion = math.sqrt(max(0.0, 1 - float(u @ ins) ** 2)) if ins is not None else 1.0
        turn = angle_deg(prev.u, u) / 180.0 if prev is not None else 0.0
        elev = max(0.0, 1 - abs(el - el_pref) / 60.0)
        size = min(1.0, sz / 0.05)
        score = 1.0 * vp + 1.2 * vm + 0.5 * size + 0.4 * min(1.0, ej / 0.35) + 0.3 * motion + 0.25 * elev - 0.45 * turn
        s.info = dict(score=score, vp=vp, vm=vm, size=sz, exposure=ej, motion=motion, turn=turn * 180, az=az, el=el)
        rows.append(s)
    rows.sort(key=lambda s: -s.info["score"])
    return (rows[0] if rows else None), rows
