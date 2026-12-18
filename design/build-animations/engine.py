#!/usr/bin/env python3
"""Build-animation engine for the custom pieces of the CNT growth instrument (PR 70, ping B).

A clip (clips/<slug>.py) loads one subsystem model's parts (meshcache.py, from the model's own `build()`) and walks
through the build in the order a person would do it: raw stock or the bare part first, then each part, gasket,
fastener and mating vendor part along its real insertion direction, with the step, the parts and the tool on
screen, and a torque where the repo has a source for one.

What the viewer sees follows issue 41's rules (as PR 46's design/integrated/visibility.py implements them):

- the part being fitted keeps its own color and an orange outline; parts already fitted are muted toward gray;
- any fitted part between the camera and the part being fitted (or its joint) is drawn see-through, at 15 %
  opacity with its edges, or cut away by a section plane (red edge) when it encloses the part;
- the camera for each step is chosen from 37 directions to show the most of the part and its joint, with the
  least turning from the last view, and moves smoothly (smootherstep) between steps;
- at the moment each part seats, the visible share of its surface (target 70 %) and of its mating surfaces
  (90 %) is measured with a depth and part-id pass and logged per step (out/<slug>/steps.json).

Frames are 1920 x 1080 (doumont-figures skill): a title band (the step, 64 px), the 3-D view (1920 x 736), and a
bottom band with the parts and the tool on the first line and the tag (RENDER) and the torque or a note on the
second (48 px). Text never overlaps the view, and each step's subject is framed whole.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/<slug>.py [--quick]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import meshcache  # noqa: E402

pv.OFF_SCREEN = True
W, H = 1920, 1080
TOP, BOT = 176, 168                 # title band and bottom band, px
VW, VH = W, H - TOP - BOT           # the 3-D view: 1920 x 736
AW, AH = 640, 245                   # analysis passes (depth and part ids): a third of the view
MARGIN = 40                         # text keeps this far from the frame edge (doumont-figures)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TITLE_PX, TEXT_PX = 64, 48
INK, DARK, GRAY = (26, 26, 26), (77, 77, 77), (140, 140, 140)
EMPH = (0, 114, 178)                # doumont-figures' one emphasis color (Okabe-Ito blue)

# the transparency language (issue 41; PR 46 visibility.py values)
GHOST_OPACITY = 0.15
GHOST_EDGE_OPACITY = 0.55
SEE_THROUGH_MAX = 0.30
MUTE_TOWARD = np.array([0.93, 0.935, 0.94])
MUTE_AMOUNT = 0.50
ACTIVE_EDGE = (0.90, 0.42, 0.00)
GHOST_EDGE = (0.38, 0.40, 0.44)
SECTION_EDGE = (0.78, 0.08, 0.08)
TARGET_PART, TARGET_MATE = 0.70, 0.90
JOINT_ZONE = 4.0                    # mm: joint points lie this close to the other side of the joint
VIEW_ANGLE = 30.0                   # degrees, vertical
TV = math.tan(math.radians(VIEW_ANGLE / 2))
TH = TV * VW / VH


# ------------------------------------------------------------------ small helpers
def hex2rgb(h) -> np.ndarray:
    if isinstance(h, str):
        h = h.lstrip("#")
        return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(h, float)


def unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def direction(az: float, el: float) -> np.ndarray:
    a, e = math.radians(az), math.radians(el)
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


def angle_deg(a, b) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(unit(a), unit(b)))))))


def smootherstep(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def slerp(a, b, x: float) -> np.ndarray:
    a, b = unit(a), unit(b)
    om = math.acos(max(-1.0, min(1.0, float(np.dot(a, b)))))
    if om < 1e-6:
        return a
    if abs(om - math.pi) < 1e-3:                       # opposite: go round through the vertical
        b = unit(b + np.array([0, 0, 0.2]))
        om = math.acos(max(-1.0, min(1.0, float(np.dot(a, b)))))
    return (math.sin((1 - x) * om) * a + math.sin(x * om) * b) / math.sin(om)


def T(v) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = v
    return m


def rot_about(axis, deg, c) -> np.ndarray:
    a = unit(axis)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    m = np.eye(4)
    m[:3, :3] = R
    c = np.asarray(c, float)
    m[:3, 3] = c - R @ c
    return m


def mesh_of(solids) -> pv.PolyData:
    pts, tris, off = [], [], 0
    for p, t, _ in solids:
        pts.append(p)
        tris.append(t + off)
        off += len(p)
    P = np.vstack(pts).astype(float)
    Tr = np.vstack(tris)
    faces = np.hstack([np.full((len(Tr), 1), 3, dtype=np.int64), Tr.astype(np.int64)]).ravel()
    return pv.PolyData(P, faces)


def sample_surface(mesh: pv.PolyData, n: int, seed: int = 0) -> np.ndarray:
    """n area-weighted random points on a triangle mesh."""
    tri = mesh.faces.reshape(-1, 4)[:, 1:]
    P = mesh.points
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    if area.sum() <= 0:
        return P[:n]
    rng = np.random.default_rng(seed)
    k = rng.choice(len(tri), size=n, p=area / area.sum())
    u, v = rng.random(n), rng.random(n)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    return a[k] + u[:, None] * (b[k] - a[k]) + v[:, None] * (c[k] - a[k])


def font(px: int, bold: bool = False):
    return ImageFont.truetype(FONT_B if bold else FONT, px)


def wrap(text: str, f, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ the scene
@dataclass
class Item:
    name: str
    mesh: pv.PolyData
    color: np.ndarray
    opacity: float
    label: str = ""
    actor: object = None
    an_actor: object = None
    edge_actor: object = None
    cut_actor: object = None
    cut_an: object = None
    cut_edge: object = None
    shown: bool = False
    M: np.ndarray = field(default_factory=lambda: np.eye(4))
    state: str = "fitted"            # fitted | active | ghost | plain
    flash: float = 0.0               # 0..1 orange outline pulse (tightening)
    fade: float = 1.0                # 0..1 opacity multiplier (fade in/out)
    color_now: np.ndarray | None = None


class Clip:
    def __init__(self, slug: str, name: str, quick: bool = False, fps: int = 25, aa: str = "ssaa"):
        self.slug, self.name, self.quick, self.fps = slug, name, quick, fps
        self.out = HERE / "out" / slug
        (self.out / "keys").mkdir(parents=True, exist_ok=True)
        self.items: dict[str, Item] = {}
        self.pl = self._plotter((VW, VH), "white", aa)
        self.an = self._plotter((AW, AH), "black", None)
        self.cam = None                       # (u: unit vector focal -> camera, focal, distance)
        self.log: list[dict] = []
        self.n_step = 0
        self.ff = None
        self.nframes = 0
        self.top = self.bot = None
        self.sec_t0 = time.time()
        self.data: dict[str, dict] = {}
        self.overlay = None                   # callable(PIL image of the 3-D view) for insets
        self.id_of: dict[int, str] = {}
        self.ground: set[str] = set()         # context items never made see-through for being cut by the frame

    @staticmethod
    def _plotter(size, bg, aa):
        """An off-screen plotter that has rendered once. On the runner the first render of a GL context
        sometimes fails (the anti-aliasing pass cannot build its shader); a fresh plotter then works."""
        last = None
        for attempt in range(6):
            pl = pv.Plotter(off_screen=True, window_size=size)
            pl.set_background(bg)
            if aa:
                pl.enable_anti_aliasing(aa)
            else:
                pl.disable_anti_aliasing()
            try:
                a = pl.add_mesh(pv.Sphere(), color="gray")
                pl.screenshot(return_img=True)
                pl.render()
                pl.screenshot(return_img=True)
                pl.remove_actor(a)
                return pl
            except Exception as e:  # noqa: BLE001
                last = e
                print(f"  plotter warm-up failed ({type(e).__name__}), new plotter (try {attempt + 2})", flush=True)
                try:
                    pl.close()
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(2.0)
        raise RuntimeError(f"no working plotter: {last}")

    # ---------------------------------------------------------------- items
    def load(self, model: str) -> dict:
        d = meshcache.get(model)
        self.data[model] = d
        return d

    def add(self, name: str, mesh: pv.PolyData, color, opacity: float = 1.0, label: str = "") -> str:
        if name in self.items:
            raise KeyError(name)
        it = Item(name, mesh, hex2rgb(color), float(opacity), label)
        it.actor = self.pl.add_mesh(mesh, color=it.color, opacity=it.opacity, specular=0.25, specular_power=20,
                                    diffuse=0.85, ambient=0.18)
        it.actor.SetVisibility(False)
        i = len(self.id_of) + 1
        self.id_of[i] = name
        it.an_actor = self.an.add_mesh(mesh, color=[(i & 255) / 255, ((i >> 8) & 255) / 255, ((i >> 16) & 255) / 255],
                                       lighting=False, show_scalar_bar=False)
        it.an_actor.SetVisibility(False)
        self.items[name] = it
        return name

    def part(self, model: str, part: str, name: str | None = None, color=None, opacity=None, label="",
             where=None) -> str:
        """One model part as one item (optionally only the solids whose center passes `where`)."""
        d = self.data[model][part]
        sol = [s for s in d["solids"] if where is None or where(np.asarray(s[2]))]
        if not sol:
            raise ValueError(f"{part}: no solids selected")
        return self.add(name or part, mesh_of(sol), color or d["color"], d["opacity"] if opacity is None else opacity,
                        label)

    def parts(self, model: str, names, **kw) -> list[str]:
        return [self.part(model, n, **kw) for n in names if n in self.data[model]]

    def fasteners(self, model: str, part: str, axis, prefix: str, where=None, tol: float = 2.5,
                  color=None) -> dict:
        """Split a part drawn as a compound of joint hardware into gaskets and fastener sets.
        axis: the insertion direction (head side -> nut side). Solids are grouped by their center's position
        across the axis; a group whose largest solid is short along the axis and wide across it is a gasket.
        Each fastener set splits into the 'head' items (the bolt or stud and anything on its head side) and the
        'nut' items (nut and washer on the far side). Returns dict(gaskets=[...], heads=[...], nuts=[...])."""
        ax = unit(axis)
        d = self.data[model][part]
        sol = [s for s in d["solids"] if where is None or where(np.asarray(s[2]))]
        # an orthonormal basis across the axis
        e1 = unit(np.cross(ax, [0, 0, 1] if abs(ax[2]) < 0.9 else [1, 0, 0]))
        e2 = np.cross(ax, e1)
        groups: list[list] = []
        cents = []
        for s in sol:
            c = np.asarray(s[2])
            q = np.array([c @ e1, c @ e2])
            for gi, g in enumerate(groups):
                if np.linalg.norm(cents[gi] - q) < tol:
                    g.append(s)
                    break
            else:
                groups.append([s])
                cents.append(q)
        out = dict(gaskets=[], heads=[], nuts=[])
        col = color or d["color"]
        for gi, g in enumerate(groups):
            ext = []
            for s in g:
                p = s[0] @ ax
                r = np.linalg.norm(s[0] - np.outer(s[0] @ ax, ax) - (np.asarray(s[2]) - (np.asarray(s[2]) @ ax) * ax), axis=1)
                ext.append((p.max() - p.min(), r.max()))
            big = int(np.argmax([e[0] * 10 + e[1] for e in ext]))
            if len(g) == 1 and ext[0][1] > 4 * ext[0][0]:
                out["gaskets"].append(self.add(f"{prefix}-gasket{gi}", mesh_of(g), "#c98a52"))
                continue
            mid = float(np.asarray(g[big][2]) @ ax)
            head = [s for j, s in enumerate(g) if j == big or float(np.asarray(s[2]) @ ax) < mid]
            nut = [s for j, s in enumerate(g) if j != big and float(np.asarray(s[2]) @ ax) >= mid]
            out["heads"].append(self.add(f"{prefix}-bolt{gi}", mesh_of(head), col))
            if nut:
                out["nuts"].append(self.add(f"{prefix}-nut{gi}", mesh_of(nut), col))
        return out

    def clusters(self, model: str, part: str, prefix: str, radius: float = 25.0, where=None, color=None) -> list:
        """Split a part into items of solids whose centers lie within `radius` of each other (one KF joint's
        centering ring and clamp, one claw clamp). Returns [(item name, center)]."""
        d = self.data[model][part]
        sol = [s for s in d["solids"] if where is None or where(np.asarray(s[2]))]
        groups, cents = [], []
        for s in sol:
            c = np.asarray(s[2])
            for gi, g in enumerate(groups):
                if np.linalg.norm(cents[gi] - c) < radius:
                    g.append(s)
                    break
            else:
                groups.append([s])
                cents.append(c)
        return [(self.add(f"{prefix}{gi}", mesh_of(g), color or d["color"]), cents[gi]) for gi, g in enumerate(groups)]

    def solids(self, model: str, part: str, prefix: str, where=None, color=None) -> list[str]:
        """One item per solid of a part (each screw of a compound), in a stable order."""
        d = self.data[model][part]
        sol = [s for s in d["solids"] if where is None or where(np.asarray(s[2]))]
        return [self.add(f"{prefix}{k}", mesh_of([s]), color or d["color"]) for k, s in enumerate(sol)]

    def screw_dir(self, name: str) -> np.ndarray:
        """Travel direction of a screw drawn seated: along its longest bounding-box axis, from the head (the wider
        end) toward the tip."""
        P = self.items[name].mesh.points
        lo, hi = P.min(0), P.max(0)
        k = int(np.argmax(hi - lo))
        o = [i for i in range(3) if i != k]
        t = (P[:, k] - lo[k]) / max(1e-9, hi[k] - lo[k])
        c = (lo + hi) / 2
        rad = np.hypot(P[:, o[0]] - c[o[0]], P[:, o[1]] - c[o[1]])
        r_lo = rad[t < 0.2].max() if (t < 0.2).any() else 0
        r_hi = rad[t > 0.8].max() if (t > 0.8).any() else 0
        d = np.zeros(3)
        d[k] = 1.0 if r_lo > r_hi else -1.0          # head at the low end: travel toward +k
        return d

    def box(self, name, b, color="#cfd4d9", opacity=1.0) -> str:
        """A drawn block (raw stock): b = (x0, x1, y0, y1, z0, z1)."""
        return self.add(name, pv.Box(bounds=b).triangulate(), color, opacity)

    def rod(self, name, p0, axis, r, length, color="#cfd4d9", opacity=1.0) -> str:
        c = np.asarray(p0, float) + unit(axis) * length / 2
        return self.add(name, pv.Cylinder(center=c, direction=axis, radius=r, height=length, resolution=72)
                        .triangulate(), color, opacity)

    def bounds(self, names, M=True) -> np.ndarray:
        pts = []
        for n in names:
            it = self.items[n]
            b = it.mesh.bounds
            cs = np.array([[x, y, z, 1] for x in b[0:2] for y in b[2:4] for z in b[4:6]])
            if M:
                cs = cs @ it.M.T
            pts.append(cs[:, :3])
        return np.vstack(pts)

    def center(self, names) -> np.ndarray:
        P = self.bounds(names, M=False)
        return (P.min(0) + P.max(0)) / 2

    def show(self, names, state="fitted"):
        for n in names:
            it = self.items[n]
            it.shown, it.state, it.M, it.fade = True, state, np.eye(4), 1.0

    def hide(self, names):
        for n in names:
            self.items[n].shown = False

    def shown(self) -> list[str]:
        return [n for n, it in self.items.items() if it.shown]

    # ---------------------------------------------------------------- per-frame state
    def _edges(self, it: Item, color, opacity, width):
        if it.edge_actor is None:
            e = it.mesh.extract_feature_edges(feature_angle=35, boundary_edges=True, non_manifold_edges=False,
                                              manifold_edges=False)
            if e.n_points == 0:
                e = it.mesh.extract_feature_edges(feature_angle=25)
            it.edge_actor = self.pl.add_mesh(e, color=color, line_width=width, opacity=opacity, lighting=False)
        it.edge_actor.prop.color = color
        it.edge_actor.prop.opacity = opacity
        it.edge_actor.prop.line_width = width
        it.edge_actor.user_matrix = it.M
        it.edge_actor.SetVisibility(True)

    def apply(self):
        for it in self.items.values():
            cut = it.cut_actor is not None
            v = it.shown and it.fade > 0.01
            it.actor.SetVisibility(v and not cut)
            it.actor.user_matrix = it.M
            it.an_actor.user_matrix = it.M
            if cut:
                it.cut_actor.SetVisibility(v)
                it.cut_edge.SetVisibility(v)
            col, op = it.color, it.opacity
            if it.state == "fitted":
                col = (1 - MUTE_AMOUNT) * it.color + MUTE_AMOUNT * MUTE_TOWARD
            elif it.state == "ghost":
                op = min(op, GHOST_OPACITY)
            if it.color_now is not None:
                col = it.color_now
            op *= it.fade
            it.actor.prop.color = col
            it.actor.prop.opacity = op
            if cut:
                it.cut_actor.prop.color = col
            edge = None
            if v and it.state == "active":
                edge = (ACTIVE_EDGE, min(1.0, 0.25 + it.fade), 2.5)
            elif v and it.flash > 0:
                edge = (ACTIVE_EDGE, it.flash, 3.0)
            elif v and it.state == "ghost" and not cut:
                edge = (GHOST_EDGE, GHOST_EDGE_OPACITY * it.fade, 1.2)
            if edge:
                self._edges(it, *edge)
            elif it.edge_actor is not None:
                it.edge_actor.SetVisibility(False)

    def section(self, name: str, normal, origin):
        """Cut away the part of `name` on the +normal side of the plane (toward the camera), red section edge."""
        it = self.items[name]
        self.uncut(name)
        clipped = it.mesh.clip(normal=tuple(unit(normal)), origin=tuple(origin), invert=True)
        if clipped.n_points == 0:
            return
        if not isinstance(clipped, pv.PolyData):
            clipped = clipped.extract_surface()
        sl = it.mesh.slice(normal=tuple(unit(normal)), origin=tuple(origin))
        it.cut_actor = self.pl.add_mesh(clipped, color=it.color, opacity=it.opacity, specular=0.25, diffuse=0.85,
                                        ambient=0.18)
        it.cut_edge = self.pl.add_mesh(sl if sl.n_points else pv.PolyData(), color=SECTION_EDGE, line_width=3.0,
                                       lighting=False)
        i = [k for k, v in self.id_of.items() if v == name][0]
        it.cut_an = self.an.add_mesh(clipped, color=[(i & 255) / 255, ((i >> 8) & 255) / 255, ((i >> 16) & 255) / 255],
                                     lighting=False, show_scalar_bar=False)
        it.cut_an.SetVisibility(False)

    def uncut(self, name: str):
        it = self.items[name]
        for a in (it.cut_actor, it.cut_edge):
            if a is not None:
                self.pl.remove_actor(a)
        if it.cut_an is not None:
            self.an.remove_actor(it.cut_an)
        it.cut_actor = it.cut_edge = it.cut_an = None

    # ---------------------------------------------------------------- camera
    def frame(self, pts: np.ndarray, u, margin: float = 1.10, dmin: float = 150.0, left: float | None = None):
        """Camera (u, focal, distance) that keeps every point inside the view with a margin. left: keep the
        subject in that share of the view's width, from the left edge (room for an inset on the right)."""
        u = unit(u)
        f = -u
        up = np.array([0.0, 0.0, 1.0])
        r = unit(np.cross(f, up))
        v = np.cross(r, f)
        c = (pts.min(0) + pts.max(0)) / 2
        X, Y = (pts - c) @ r, (pts - c) @ v
        c = c + r * (X.max() + X.min()) / 2 + v * (Y.max() + Y.min()) / 2
        X, Y, Z = (pts - c) @ r, (pts - c) @ v, (pts - c) @ u
        th = TH * (left if left else 1.0)
        d = max(np.max(np.abs(X) * margin / th + Z), np.max(np.abs(Y) * margin / TV + Z), dmin)
        if left:
            c = c + r * (1 - left) * d * TH
        return (u, c, float(d))

    def _set(self, pl, shot):
        u, c, d = shot
        pl.camera.focal_point = tuple(c)
        pl.camera.position = tuple(c + u * d)
        pl.camera.up = (0.0, 0.0, 1.0)
        pl.camera.view_angle = VIEW_ANGLE
        pl.camera.clipping_range = (max(1.0, d * 0.02), d * 6 + 5000)

    def move_cam(self, shot, seconds: float | None = None):
        """Smooth move from the current shot (smootherstep on direction, focal point and log distance)."""
        if self.cam is None:
            self.cam = shot
            return
        u0, c0, d0 = self.cam
        u1, c1, d1 = shot
        ang = angle_deg(u0, u1)
        shift = np.linalg.norm(c1 - c0) / max(d0, d1) * 60 + abs(math.log(d1 / d0)) * 40
        if seconds is None:
            seconds = 0.0 if ang + shift < 2 else min(2.2, 0.7 + (ang + shift) / 60)
        n = self.nf(seconds)
        for k in range(1, n + 1):
            x = smootherstep(k / n)
            self.cam = (slerp(u0, u1, x), c0 + (c1 - c0) * x, math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * x))
            self.shoot()
        self.cam = shot

    # ---------------------------------------------------------------- visibility (issue 41 metric)
    def _proj(self, shot, P):
        """Pixel (col, row) in the analysis image and depth along the view axis for each point."""
        u, c, d = shot
        cam = self.an.camera
        M = cam.GetCompositeProjectionTransformMatrix(AW / AH, -1, 1)
        A = np.array([[M.GetElement(i, j) for j in range(4)] for i in range(4)])
        Ph = np.hstack([P, np.ones((len(P), 1))]) @ A.T
        ndc = Ph[:, :3] / Ph[:, 3:4]
        col = (ndc[:, 0] + 1) / 2 * AW
        row = (1 - ndc[:, 1]) / 2 * AH
        pos = c + u * d
        depth = (P - pos) @ (-u)
        return col, row, depth

    def _pass(self, shot, names):
        """Depth and part-id images with only `names` drawn (flat id colors, no lighting, no anti-aliasing)."""
        for n, it in self.items.items():
            on = n in names
            cut = it.cut_an is not None
            it.an_actor.SetVisibility(on and not cut)
            if cut:
                it.cut_an.SetVisibility(on)
                it.cut_an.user_matrix = it.M
        self._set(self.an, shot)
        self.an.render()
        img = self.an.screenshot(return_img=True)
        z = self.an.get_image_depth(fill_value=np.nan, reset_camera_clipping_range=False)
        ids = img[..., 0].astype(np.int64) + 256 * img[..., 1].astype(np.int64) + 65536 * img[..., 2].astype(np.int64)
        depth = -z
        depth = np.where(np.isnan(depth), np.inf, depth)
        return depth, ids

    def _visible(self, shot, P, depth):
        col, row, dp = self._proj(shot, P)
        inside = (col >= 0) & (col < AW) & (row >= 0) & (row < AH) & (dp > 0)
        ci = np.clip(col.astype(int), 0, AW - 1)
        ri = np.clip(row.astype(int), 0, AH - 1)
        dmax = maximum_filter(np.where(np.isinf(depth), 1e12, depth), size=3)
        tol = 1.5 + 0.004 * dp
        vis = inside & (dp <= dmax[ri, ci] + tol)
        return vis, inside, ri, ci

    def opaque(self, exclude=()) -> list[str]:
        """Shown items drawn above the see-through limit (the ones that hide what is behind them)."""
        return [n for n, it in self.items.items() if it.shown and n not in exclude and it.state != "ghost"
                and it.opacity > SEE_THROUGH_MAX]

    def measure(self, shot, active: list[str], mates: list[str], P_part, P_joint):
        """(part fraction, mate fraction, occluder counts) for the active items seated, in this shot."""
        own_d, _ = self._pass(shot, set(active))
        vis_own, inside, _, _ = self._visible(shot, P_part, own_d)
        all_d, ids = self._pass(shot, set(self.opaque()) | set(active))
        vis_all, _, ri, ci = self._visible(shot, P_part, all_d)
        own_n = int(vis_own.sum()) or 1
        pf = float((vis_own & vis_all).sum()) / own_n
        occ = {}
        hid = vis_own & ~vis_all
        for r_, c_ in zip(ri[hid], ci[hid]):
            n = self.id_of.get(int(ids[r_, c_]))
            if n and n not in active:
                occ[n] = occ.get(n, 0) + 1
        mf = None
        if len(P_joint):
            jd, _ = self._pass(shot, set(active) | set(mates))
            vj_own, _, _, _ = self._visible(shot, P_joint, jd)
            vj_all, _, rj, cj = self._visible(shot, P_joint, all_d)
            mf = float((vj_own & vj_all).sum()) / int(vj_own.sum()) if int(vj_own.sum()) >= 5 else None
            for r_, c_ in zip(rj[vj_own & ~vj_all], cj[vj_own & ~vj_all]):
                n = self.id_of.get(int(ids[r_, c_]))
                if n and n not in active and n not in mates:
                    occ[n] = occ.get(n, 0) + 1
        frac_in = float(inside.mean())
        return pf, mf, occ, own_n / max(1, len(P_part)), frac_in

    def joint(self, active: list[str]):
        """Sample points of the active items and the joint points between them and the fitted parts they touch."""
        A = [self.items[n] for n in active]
        P_part = np.vstack([sample_surface(it.mesh, max(60, 500 // len(A)), seed=i) for i, it in enumerate(A)])
        lo, hi = P_part.min(0) - JOINT_ZONE, P_part.max(0) + JOINT_ZONE
        mates, P_joint = [], []
        tree_a = cKDTree(P_part)
        for n in self.opaque(exclude=active):
            b = np.array(self.items[n].mesh.bounds)
            if np.any(b[1::2] < lo) or np.any(b[0::2] > hi):
                continue
            Q = sample_surface(self.items[n].mesh, 3000, seed=7)
            dq, _ = tree_a.query(Q, distance_upper_bound=JOINT_ZONE)
            near_q = Q[np.isfinite(dq)]
            if len(near_q) < 5:
                continue
            mates.append(n)
            tq = cKDTree(Q)
            da, _ = tq.query(P_part, distance_upper_bound=JOINT_ZONE)
            P_joint.append(P_part[np.isfinite(da)])
            P_joint.append(near_q[:: max(1, len(near_q) // 150)])
        P_joint = np.vstack(P_joint) if P_joint else np.zeros((0, 3))
        return P_part, P_joint, mates

    def plan(self, active, focus, along=None, prefer=None, fixed=None, spread=None, margin=1.10):
        """Pick the shot for a step and ghost what still hides the active items or their joint."""
        for n in self.items:
            if self.items[n].state == "ghost":
                self.items[n].state = "fitted"
        P_part, P_joint, mates = self.joint(active)
        pts = self.bounds(focus)
        if fixed is not None:
            cands = [direction(*fixed)]
        else:
            cands = [direction(az, el) for az in range(0, 360, 30) for el in (15, 30, 50)]
            if self.cam is not None:
                cands.append(self.cam[0])
            if prefer is not None:
                cands.append(direction(*prefer))
        best = None
        for u in cands:
            el = math.degrees(math.asin(max(-1, min(1, u[2]))))
            if fixed is None and prefer is not None:
                dv = angle_deg(u, direction(*prefer))
                if dv > (spread or 70):
                    continue
            shot = self.frame(pts, u, margin)
            pf, mf, occ, _, frac_in = self.measure(shot, active, mates, P_part, P_joint)
            score = pf + 0.5 * (1.0 if mf is None else mf)
            if self.cam is not None:
                score -= 0.25 * angle_deg(u, self.cam[0]) / 180
            if along is not None:
                score += 0.15 * math.sin(math.radians(angle_deg(u, along)))
            if prefer is not None:
                score -= 0.2 * angle_deg(u, direction(*prefer)) / 180
            score -= 0.1 * abs(el - 30) / 60
            if best is None or score > best[0]:
                best = (score, shot, pf, mf, occ)
        _, shot, pf0, mf0, occ = best
        total = max(1, len(P_part))
        ghosts = sorted(n for n, k in occ.items() if k >= max(3, 0.02 * total))
        self._set(self.an, shot)
        fpts = self.bounds(focus)
        _, _, dfc = self._proj(shot, ((fpts.min(0) + fpts.max(0)) / 2)[None])
        edge = []
        for n in self.opaque(exclude=list(active) + list(focus)):
            if n in self.ground or n in ghosts:
                continue
            col, row, dp = self._proj(shot, self.bounds([n]))
            ins = (col >= 0) & (col < AW) & (row >= 0) & (row < AH)
            if dp.min() < dfc[0] and ins.any() and not ins.all():
                edge.append(n)
        for n in ghosts + edge:
            self.items[n].state = "ghost"
        pf, mf, occ2, own, frac_in = self.measure(shot, active, mates, P_part, P_joint)
        r3 = (lambda v: None if v is None else round(v, 3))
        return shot, dict(part=round(pf, 3), mate=r3(mf), part_before_ghosts=round(pf0, 3),
                          mate_before_ghosts=r3(mf0), ghosts=ghosts, edge_ghosts=edge, mates=mates,
                          in_frame=round(frac_in, 3), joint_points=int(len(P_joint)))

    # ---------------------------------------------------------------- text bands
    def bands(self, title: str, line1: str = "", line2: str = "", tag: str = "RENDER"):
        top = Image.new("RGB", (W, TOP), "white")
        d = ImageDraw.Draw(top)
        ft = font(TITLE_PX, True)
        lines = wrap(title, ft, W - 2 * MARGIN)
        if len(lines) > 2:
            raise ValueError(f"title over two lines at {TITLE_PX} px: {title!r}")
        lh = TITLE_PX + 12
        y0 = (TOP - lh * len(lines)) // 2 + 2
        for k, ln in enumerate(lines):
            d.text((MARGIN, y0 + k * lh), ln, font=ft, fill=INK)
        bot = Image.new("RGB", (W, BOT), "white")
        d = ImageDraw.Draw(bot)
        fx = font(TEXT_PX)
        for txt in (line1,):
            if txt and fx.getlength(txt) > W - 2 * MARGIN:
                raise ValueError(f"bottom line too long at {TEXT_PX} px: {txt!r}")
        d.text((MARGIN, 14), line1, font=fx, fill=INK)
        tw = fx.getlength(tag + "   ")
        if line2 and tw + fx.getlength(line2) > W - 2 * MARGIN:
            raise ValueError(f"second line too long at {TEXT_PX} px: {line2!r}")
        d.text((MARGIN, 14 + TEXT_PX + 26), tag, font=fx, fill=GRAY)
        d.text((MARGIN + tw, 14 + TEXT_PX + 26), line2, font=fx, fill=DARK)
        self.top, self.bot = np.asarray(top), np.asarray(bot)

    # ---------------------------------------------------------------- frames
    def nf(self, seconds: float) -> int:
        n = max(1, int(round(seconds * self.fps)))
        return max(1, min(n, 3)) if self.quick else n

    def _open(self):
        if self.ff is None:
            self.mp4 = self.out / f"{self.slug}.mp4"
            self.ff = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                 "-r", str(self.fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(self.mp4)], stdin=subprocess.PIPE)

    def compose(self, view: np.ndarray) -> np.ndarray:
        fr = np.empty((H, W, 3), dtype=np.uint8)
        fr[:TOP] = self.top
        fr[TOP:TOP + VH] = view
        fr[TOP + VH:] = self.bot
        return fr

    def render_view(self) -> np.ndarray:
        self.apply()
        self._set(self.pl, self.cam)
        img = None
        for attempt in range(5):              # the first render of a second GL context on the runner can fail
            try:
                self.pl.render()              # pyvista only renders on the first screenshot() of a plotter
                img = self.pl.screenshot(return_img=True)
                break
            except Exception as e:  # noqa: BLE001
                print(f"  [{self.slug}] render retry {attempt + 1}: {type(e).__name__}", flush=True)
                time.sleep(1.0)
                try:
                    self.pl.render_window.MakeCurrent()
                    self.pl.render_window.Render()
                except Exception:  # noqa: BLE001
                    pass
        if img is None:
            raise RuntimeError("render failed five times")
        if self.overlay is not None:
            im = Image.fromarray(img)
            self.overlay(im)
            img = np.asarray(im)
        return img

    def shoot(self, n: int = 1, key: str | None = None):
        self._open()
        fr = self.compose(self.render_view())
        b = fr.tobytes()
        for _ in range(n):
            self.ff.stdin.write(b)
            self.nframes += 1
        if key:
            Image.fromarray(fr).save(self.out / "keys" / f"{key}.jpg", quality=88)

    def card(self, title: str, body: list[str], seconds: float = 3.5):
        """Opening card: what the clip shows."""
        im = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(im)
        ft, fx = font(TITLE_PX, True), font(TEXT_PX)
        y = 300
        for ln in wrap(title, ft, W - 2 * MARGIN - 160):
            d.text((MARGIN + 80, y), ln, font=ft, fill=INK)
            y += TITLE_PX + 14
        y += 30
        for para in body:
            for ln in wrap(para, fx, W - 2 * MARGIN - 160):
                d.text((MARGIN + 80, y), ln, font=fx, fill=DARK)
                y += TEXT_PX + 14
            y += 14
        if y > H - 120:
            raise ValueError("card text runs off the frame")
        d.text((MARGIN, H - MARGIN - TEXT_PX), "RENDER", font=fx, fill=GRAY)
        self._open()
        b = np.asarray(im).tobytes()
        for _ in range(self.nf(seconds)):
            self.ff.stdin.write(b)
            self.nframes += 1
        im.save(self.out / "keys" / "00-card.jpg", quality=88)

    # ---------------------------------------------------------------- steps
    def begin(self, title, line1="", line2="", tag="RENDER"):
        self.n_step += 1
        self.bands(f"{self.n_step}  {title}", line1, line2, tag)

    def _record(self, kind, title, active, info, extra=None):
        rec = dict(step=self.n_step, kind=kind, title=title, active=active, **info)
        m = info.get("mate", 1)
        rec["meets_targets"] = bool(info.get("part", 1) >= TARGET_PART and (m is None or m >= TARGET_MATE))
        if extra:
            rec.update(extra)
        self.log.append(rec)
        print(f"  [{self.slug}] {self.n_step:2d} {title[:60]:60s} part {info.get('part', '-')} "
              f"mate {info.get('mate', '-')} ghosts {len(info.get('ghosts', []))}", flush=True)

    def fit(self, names, along, dist: float, title: str, line1: str = "", line2: str = "", focus=None,
            prefer=None, fixed=None, spread=None, seconds: float = 1.6, hold: float = 0.6, margin=1.10,
            spin=None, sections=(), key=True, tag="RENDER"):
        """Fit items along `along` (their direction of travel into the seat) from `dist` mm away.
        Several names move together (a sub-assembly); spin=(axis, center, degrees) turns them while they travel."""
        names = [names] if isinstance(names, str) else list(names)
        dirs = ({n: unit(along[n]) for n in names} if isinstance(along, dict) else {n: unit(along) for n in names})
        along = dirs[names[0]]
        self.begin(title, line1, line2, tag)
        for n in names:
            it = self.items[n]
            it.shown, it.state, it.fade = True, "active", 1.0
            it.M = np.eye(4)
        for (n, nrm, org) in sections:
            self.section(n, nrm, org)
        f = list(focus) if focus else list(names)
        # frame the seated items and their start positions together
        for n in names:
            self.items[n].M = T(-dirs[n] * dist)
        pts_start = self.bounds(names)
        for n in names:
            self.items[n].M = np.eye(4)
        shot, info = self.plan(names, f, along=along, prefer=prefer, fixed=fixed, spread=spread, margin=margin)
        wide = self.frame(np.vstack([self.bounds(f), pts_start]), shot[0], margin)
        if wide[2] <= 1.3 * shot[2]:
            shot = wide                       # else the part flies in from outside the frame
        # hide the items while the camera moves there
        for n in names:
            self.items[n].fade = 0.0
        self.move_cam(shot)
        n_in = self.nf(seconds)
        for k in range(n_in + 1):
            x = smootherstep(k / n_in)
            for n in names:
                it = self.items[n]
                it.fade = min(1.0, 0.15 + 3 * k / n_in)
                m = T(-dirs[n] * dist * (1 - x))
                if spin is not None:
                    ax, cen, deg = spin
                    m = m @ rot_about(ax, deg * (1 - x), cen)
                it.M = m
            self.shoot(key=f"{self.n_step:02d}" if (key and k == n_in) else None)
        self.shoot(self.nf(hold))
        self._record("fit", title, names, info)
        for n in names:
            self.items[n].state = "fitted"
        return info

    def fasten(self, heads, nuts, axis, title, line1="", line2="", focus=None, prefer=None, fixed=None,
               spread=None, star=True, each: float = 0.40, margin=1.18, key=True, tag="RENDER", thread=12.0):
        """Bolts (or studs) in along `axis`, then nuts on from the far side, spinning; then a star-pattern
        tightening pass (each nut's outline pulses in turn)."""
        ax = unit(axis)
        self.begin(title, line1, line2, tag)
        allv = list(heads) + list(nuts)
        for n in allv:
            it = self.items[n]
            it.shown, it.state, it.fade, it.M = True, "active", 1.0, np.eye(4)
        f = list(focus) if focus else allv
        shot, info = self.plan(allv, f, along=ax, prefer=prefer, fixed=fixed, spread=spread, margin=margin)
        for n in allv:
            self.items[n].fade = 0.0
        self.move_cam(shot)

        def order(names):
            if not star or len(names) < 4:
                return list(names)
            C = np.array([self.center([n]) for n in names])
            c0 = C.mean(0)
            e1 = unit(np.cross(ax, [0, 0, 1] if abs(ax[2]) < 0.9 else [1, 0, 0]))
            e2 = np.cross(ax, e1)
            ang = np.arctan2((C - c0) @ e2, (C - c0) @ e1)
            ring = [names[i] for i in np.argsort(ang)]
            k = len(ring)
            seq, used = [], set()
            for i in [0, k // 2, k // 4, 3 * k // 4, k // 8, 5 * k // 8, 3 * k // 8, 7 * k // 8]:
                if ring[i % k] not in used:
                    seq.append(ring[i % k])
                    used.add(ring[i % k])
            seq += [n for n in ring if n not in used]
            return seq

        def drive(names, sign, deg):
            if not names:
                return
            per = self.nf(each)
            stride = max(1, per // 2)
            total = stride * (len(names) - 1) + per
            for fidx in range(total + 1):
                for j, n in enumerate(names):
                    it = self.items[n]
                    u = (fidx - j * stride) / per
                    if u <= 0:
                        it.fade = 0.0
                        continue
                    u = min(u, 1.0)
                    it.fade = 1.0
                    c = self.center([n])
                    off = thread + 30 * (1 - min(u / 0.4, 1)) if u < 0.4 else thread * (1 - (u - 0.4) / 0.6)
                    spin = 0 if u < 0.4 else deg * (1 - (u - 0.4) / 0.6)
                    it.M = T(-sign * ax * off) @ rot_about(ax, spin, c)
                self.shoot()

        drive(order(heads), +1, 0 if nuts else 540)
        drive(order(nuts), -1, 540)
        if star and len(nuts or heads) >= 4:
            seq = order(list(nuts or heads))
            per = self.nf(0.14)
            for n in seq:
                for k in range(per):
                    self.items[n].flash = 1.0 - k / per
                    self.shoot()
                self.items[n].flash = 0.0
        for n in allv:
            self.items[n].state = "active"
            self.items[n].M = np.eye(4)
            self.items[n].fade = 1.0
        self.shoot(self.nf(0.4), key=f"{self.n_step:02d}" if key else None)
        self._record("fasten", title, allv, info, dict(count=len(heads)))
        for n in allv:
            self.items[n].state = "fitted"
        return info

    def stock(self, names, blanks, title, line1="", line2="", prefer=None, fixed=None, seconds=1.4, hold=0.8,
              margin=1.15, layout: dict | None = None, keep: bool = True):
        """Raw stock first: the blanks (drawn blocks or rods) are shown, then fade to the finished parts.
        layout: name -> offset (mm) to lay a part and its blank out on the bench for this step only;
        keep=False hides the parts again afterward (they are fitted in later steps)."""
        names = [names] if isinstance(names, str) else list(names)
        blanks = [blanks] if isinstance(blanks, str) else list(blanks)
        layout = layout or {}
        self.begin(title, line1, line2)
        for b in blanks:
            it = self.items[b]
            it.shown, it.state, it.fade, it.M = True, "plain", 1.0, T(layout.get(b, (0, 0, 0)))
        for n_ in names:
            it = self.items[n_]
            it.shown, it.state, it.fade, it.M = True, "plain", 0.0, T(layout.get(n_, (0, 0, 0)))
        u = direction(*(fixed or prefer or (235, 30)))
        shot = self.frame(self.bounds(blanks + names), u, margin)
        self.move_cam(shot)
        self.shoot(self.nf(0.6))
        n = self.nf(seconds)
        for k in range(n + 1):
            x = smootherstep(k / n)
            for b in blanks:
                self.items[b].fade = 1 - x
            for n_ in names:
                self.items[n_].fade = x
            self.shoot(key=f"{self.n_step:02d}" if k == n else None)
        for b in blanks:
            self.items[b].shown = False
        for n_ in names:
            self.items[n_].state = "active"
        self.shoot(self.nf(hold))
        self._record("stock", title, names, dict(part=1.0, mate=1.0, ghosts=[], mates=[]))
        for n_ in names:
            it = self.items[n_]
            it.state, it.M = "fitted", np.eye(4)
            if not keep:
                it.shown = False

    def look(self, names, title, line1="", line2="", seconds=2.0, prefer=(235, 30), margin=1.10, state="plain",
             key=True, tag="RENDER", unmute=False):
        """Hold a view of the named items (no new part): an inspection or a check."""
        self.begin(title, line1, line2, tag)
        if unmute:
            for n in self.shown():
                self.items[n].state = "plain"
        shot = self.frame(self.bounds(names), direction(*prefer), margin)
        self.move_cam(shot)
        self.shoot(self.nf(seconds), key=f"{self.n_step:02d}" if key else None)
        self._record("look", title, list(names), dict(part=1.0, mate=1.0, ghosts=[], mates=[]))

    def orbit(self, title, line1="", line2="", seconds=6.0, degrees=120, el=25, names=None, margin=1.08,
              az0=None):
        """Closing orbit of the finished assembly in its own colors."""
        self.bands(title, line1, line2)
        for n in self.shown():
            it = self.items[n]
            it.state = "plain"
            it.flash = 0.0
        for n in list(self.items):
            if self.items[n].cut_actor is not None:
                self.uncut(n)
        names = names or self.shown()
        a0 = az0 if az0 is not None else (math.degrees(math.atan2(self.cam[0][1], self.cam[0][0])) if self.cam else 235)
        pts = self.bounds(names)
        n = self.nf(seconds)
        shots = [self.frame(pts, direction(a0 + degrees * k / max(1, n), el), margin) for k in range(n + 1)]
        dmax = max(s[2] for s in shots)
        shots = [(s[0], s[1], dmax) for s in shots]
        self.move_cam(shots[0])
        for k, s in enumerate(shots):
            self.cam = s
            self.shoot(key="99-final" if k == n // 2 else None)
        self.log.append(dict(step="end", kind="orbit", title=title))

    # ---------------------------------------------------------------- finish
    def close(self, meta: dict | None = None):
        if self.ff is not None:
            self.ff.stdin.close()
            self.ff.wait()
        secs = self.nframes / self.fps
        res = dict(slug=self.slug, name=self.name, fps=self.fps, frames=self.nframes, seconds=round(secs, 1),
                   size=[W, H], quick=self.quick, render_seconds=round(time.time() - self.sec_t0),
                   targets=dict(part=TARGET_PART, mate=TARGET_MATE), steps=self.log, **(meta or {}))
        met = [s for s in self.log if "meets_targets" in s]
        res["steps_meeting_targets"] = f"{sum(s['meets_targets'] for s in met)} of {len(met)}"
        (self.out / "steps.json").write_text(json.dumps(res, indent=1))
        self.contact_sheet()
        print(f"[{self.slug}] {self.nframes} frames, {secs:.1f} s of video in {res['render_seconds']} s; "
              f"targets met in {res['steps_meeting_targets']} steps", flush=True)
        return res

    def contact_sheet(self, cols: int = 4, w: int = 480):
        keys = sorted((self.out / "keys").glob("*.jpg"))
        if not keys:
            return
        h = int(w * H / W)
        rows = math.ceil(len(keys) / cols)
        sheet = Image.new("RGB", (cols * w, rows * h), "white")
        for i, k in enumerate(keys):
            im = Image.open(k).resize((w, h), Image.LANCZOS)
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        sheet.save(self.out / "contact_sheet.jpg", quality=85)


def args_quick() -> bool:
    return "--quick" in sys.argv
