#!/usr/bin/env python3
"""Turned setups for the machining clips: fab/lathe.py's posted programs (G18 G7: X is a diameter, nose-center paths,
LinuxCNC tool orientation 9) cut on a half-section of the bar, which is revolved for the picture.

The bar is a grid over (r, z) in the first setup's frame (A1: z = 0 at the first faced end, the bar toward -z). Every
feed move sweeps its tool through the grid: a turning, boring or grooving insert as a disk of its nose radius along the
nose-center path, a drill or center drill as a point on the axis with its cone. The spindle turns the bar, so whatever
the tool sweeps in (r, z) is gone at every angle. A2 (the second end, re-chucked) is the same grid seen from the other
end: z_A1 = -L - z_A2, with L the finished length.

    used by fab/machining_clips.py (lathe+mill pieces: FP-01, FP-26)
"""
from __future__ import annotations

import math
import re

import numpy as np

RAPID_MM_MIN = 25400.0


def parse(text: str, tools: dict) -> list[dict]:
    """[{op, tool, rapid, a: (r, z), b: (r, z), seconds}] for every move of a lathe program (G0 and G1 only, as
    fab/lathe.py posts them). Feed is mm/rev (G95); the spindle is either constant surface speed (G96 S m/min, D rpm
    cap) or fixed rpm (G97), so a feed move's time uses the rpm at its mean diameter."""
    moves, op, tool = [], "", None
    x = z = None
    mode, f, css, smax, rpm = 0, 0.1, None, 3000.0, 500.0
    for raw in text.splitlines():
        m = re.match(r"\(begin operation: (.*)\)\s*$", raw.strip())
        if m:
            op = m.group(1)
            moves.append(dict(op=op, tool=tool, rapid=True, a=None, b=None, seconds=0.0, marker=True))
            continue
        line = re.sub(r"\(.*?\)", "", raw).strip().upper()
        if not line:
            continue
        words = dict((k, float(v)) for k, v in re.findall(r"([A-Z])(-?\d+\.?\d*)", line))
        gs = [int(v) for v in re.findall(r"G(\d+)", line)]
        if "T" in words and "M" in words and int(words["M"]) == 6:
            tool = int(words["T"])
        for gcode in gs:
            if gcode in (0, 1):
                mode = gcode
            elif gcode == 96:
                css, smax = words.get("S", css), words.get("D", smax)
            elif gcode == 97:
                css, rpm = None, words.get("S", rpm)
        if "F" in words:
            f = words["F"]
        if ("X" in words or "Z" in words) and not any(g_ in (43, 54) for g_ in gs if g_ not in (0, 1)):
            nx, nz = words.get("X", x), words.get("Z", z)
            if x is not None and z is not None:
                a, b = (x / 2.0, z), (nx / 2.0, nz)
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if mode == 0:
                    sec = L / RAPID_MM_MIN * 60.0
                else:
                    d_mean = max(1.0, abs(x + nx) / 2.0)
                    n = min(smax, 1000.0 * css / (math.pi * d_mean)) if css else rpm
                    sec = L / max(1e-6, f * n) * 60.0
                moves.append(dict(op=op, tool=tool, rapid=mode == 0, a=a, b=b, seconds=sec, marker=False))
            x, z = nx, nz
    return moves


def tool_kind(name: str) -> str:
    n = name.lower()
    if "center drill" in n:
        return "center"
    if "drill" in n:
        return "drill"
    if "boring" in n:
        return "bore"
    if "groov" in n or "parting" in n:
        return "groove"
    return "turn"


def nose_radius(name: str) -> float:
    m = re.search(r"([\d.]+) mm nose", name)
    if m:
        return float(m.group(1))
    if "groov" in name.lower() or "parting" in name.lower():
        return 1.5
    return 0.4


def drill_d(name: str) -> float:
    m = re.match(r"\s*([\d.]+) mm drill", name)
    if m:
        return float(m.group(1))
    m = re.search(r"\(([\d.]+) mm body\)", name)
    return float(m.group(1)) if m else 3.0


class Section:
    """The bar's half-section: occ[i, j] is material at r = (i + 0.5) h, z = z0 + (j + 0.5) h (A1 frame)."""

    def __init__(self, R: float, z_lo: float, z_hi: float, h: float):
        self.h, self.z0 = h, z_lo
        self.nr = int(math.ceil((R + 1.0) / h))
        self.nz = int(math.ceil((z_hi - z_lo) / h))
        self.r = (np.arange(self.nr) + 0.5) * h
        self.z = z_lo + (np.arange(self.nz) + 0.5) * h
        self.occ = (self.r[:, None] <= R) & (self.z[None, :] <= z_hi) & (self.z[None, :] >= z_lo)

    def _window(self, r0, r1, z0, z1):
        i0, i1 = max(0, int((r0) / self.h) - 1), min(self.nr, int(math.ceil(r1 / self.h)) + 1)
        j0 = max(0, int((z0 - self.z0) / self.h) - 1)
        j1 = min(self.nz, int(math.ceil((z1 - self.z0) / self.h)) + 1)
        return i0, i1, j0, j1

    def capsule(self, a, b, rad):
        """remove what a disk of radius rad sweeps from a to b ((r, z) points)"""
        (ra, za), (rb, zb) = a, b
        i0, i1, j0, j1 = self._window(min(ra, rb) - rad, max(ra, rb) + rad, min(za, zb) - rad, max(za, zb) + rad)
        if i0 >= i1 or j0 >= j1:
            return
        R, Z = np.meshgrid(self.r[i0:i1], self.z[j0:j1], indexing="ij")
        dr, dz = rb - ra, zb - za
        L2 = dr * dr + dz * dz
        t = np.zeros_like(R) if L2 < 1e-12 else np.clip(((R - ra) * dr + (Z - za) * dz) / L2, 0.0, 1.0)
        d2 = (R - (ra + t * dr)) ** 2 + (Z - (za + t * dz)) ** 2
        self.occ[i0:i1, j0:j1] &= d2 > rad * rad

    def axial(self, z_from, z_tip, d, point_deg):
        """remove a drill's hole: radius d/2 down to its cone, tip at z_tip (z_tip below z_from)"""
        half = math.radians(point_deg / 2.0)
        cone = (d / 2.0) / math.tan(half)
        # the drill comes in from the face: its body clears everything behind its cone, back out to the face
        lo, hi = min(z_from, z_tip), self.z0 + self.nz * self.h
        i0, i1, j0, j1 = self._window(0.0, d / 2.0, lo, hi + 1.0)
        if i0 >= i1 or j0 >= j1:
            return
        R, Z = np.meshgrid(self.r[i0:i1], self.z[j0:j1], indexing="ij")
        r_at = np.clip((Z - lo) / cone, 0.0, 1.0) * (d / 2.0) if cone > 0 else np.full_like(Z, d / 2.0)
        self.occ[i0:i1, j0:j1] &= ~((Z >= lo) & (Z <= hi) & (R <= r_at))

    def cut(self, kind, a, b, name):
        if kind in ("turn", "bore", "groove"):
            self.capsule(a, b, nose_radius(name))
        elif kind == "drill":
            if abs(a[0]) < 1e-6 and abs(b[0]) < 1e-6 and b[1] < a[1]:
                self.axial(a[1], b[1], drill_d(name), 118.0)
        elif kind == "center":
            if abs(a[0]) < 1e-6 and abs(b[1]) < abs(a[1]) + 1e9 and b[1] < a[1]:
                self.axial(a[1], b[1], 2.0 * min(drill_d(name) / 2.0, (a[1] - b[1]) * math.tan(math.radians(30))
                                                 + 0.5), 60.0)

    def profile(self):
        """closed (r, z) loops around the material, for revolving (cv2 contours on the grid, slightly simplified)"""
        import cv2
        img = np.zeros((self.nr + 2, self.nz + 2), np.uint8)
        img[1:-1, 1:-1] = self.occ.astype(np.uint8) * 255
        cs, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        out = []
        for c in cs:
            if cv2.contourArea(c) < 4:
                continue
            c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(float)     # (col = z index, row = r index)
            rz = np.column_stack([(c[:, 1] - 1 + 0.5) * self.h, self.z0 + (c[:, 0] - 1 + 0.5) * self.h])
            rz[:, 0] = np.where(rz[:, 0] < 0.75 * self.h, 0.0, rz[:, 0])    # the axis
            out.append(rz)
        return out


def revolve(loops, x_of_z, th0, th1, n, caps=True):
    """A surface of revolution about the world x axis from (r, z) loops: x = x_of_z(z), the angle th from +y toward
    +z, from th0 to th1 (radians) in n steps; caps close a partial revolve with the two section faces.
    Returns (points, triangles, is_cap per point, (r, z) per point)."""
    pts_all, tris_all, base, cap_all, rz_all = [], [], 0, [], []
    ths = np.linspace(th0, th1, n + 1)
    for rz in loops:
        m = len(rz)
        r, x = rz[:, 0], x_of_z(rz[:, 1])
        P = np.stack([np.repeat(x[None, :], n + 1, 0), np.cos(ths)[:, None] * r[None, :],
                      np.sin(ths)[:, None] * r[None, :]], -1).reshape(-1, 3)
        T = []
        for k in range(n):
            for i in range(m):
                a, b = k * m + i, k * m + (i + 1) % m
                c, d = (k + 1) * m + i, (k + 1) * m + (i + 1) % m
                T += [(a, b, d), (a, d, c)]
        pts_all.append(P)
        tris_all.append(np.array(T, np.int64) + base)
        cap_all.append(np.zeros(len(P), bool))
        rz_all.append(np.tile(rz, (n + 1, 1)))
        base += len(P)
        if caps and abs(th1 - th0) < 2 * math.pi - 1e-6:
            ear = _ear_clip(rz)
            for th in (th0, th1):
                if len(ear):
                    Q = np.column_stack([x, math.cos(th) * r, math.sin(th) * r])
                    pts_all.append(Q)
                    tris_all.append(np.array(ear, np.int64) + base)
                    cap_all.append(np.ones(len(Q), bool))
                    rz_all.append(rz.copy())
                    base += len(Q)
    if not pts_all:
        return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros(0, bool), np.zeros((0, 2))
    return np.concatenate(pts_all), np.concatenate(tris_all), np.concatenate(cap_all), np.concatenate(rz_all)


def _ear_clip(poly):
    """triangles of a simple (possibly concave) polygon, by VTK's polygon triangulation"""
    import pyvista as pv
    n = len(poly)
    if n < 3:
        return []
    face = pv.PolyData(np.column_stack([np.asarray(poly, float), np.zeros(n)]), faces=np.r_[n, np.arange(n)])
    tri = face.triangulate()
    if tri.n_points != n:
        return []
    return [tuple(t) for t in tri.faces.reshape(-1, 4)[:, 1:]]
