#!/usr/bin/env python3
"""A plane section through option C's solid parts (CalculiX's quadratic tets, csolid.py), colored by temperature:
the close-up the figures and the clip pair with their curves. Each tet's corner nodes are cut by the plane y = y0
(axis 1, the vertical plane through the tube's axis; polygons in (x, z)) or x = x0 (axis 0, across the tube through
the coupon and the window's slots; polygons in (y, z)); the cut is a triangle or a quadrilateral whose corners carry
the temperature interpolated along the tet's edges.

    from section_c import Section
    sec = Section()                       # the coarse model in <CHT_RUNS>/_csolid_coarse/model.npz
    polys, T, parts = sec.cut(temps)      # temps: {node id: K}; polys in mm (x, z)
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
EDGES = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


class Section:
    def __init__(self, level="coarse", y0=0.0, parts=("TUBE", "SLED", "CARRIER", "COUPON"), axis=1):
        z = np.load(RUNS / f"_csolid_{level}" / "model.npz", allow_pickle=True)
        nodes, elems = z["nodes"].item(), z["elems"].item()
        self.ids = np.array(sorted(nodes))
        self.index = {n: i for i, n in enumerate(self.ids)}
        xyz = np.array([nodes[n] for n in self.ids], float)
        self.scale = 1e3 if np.abs(xyz).max() < 5.0 else 1.0          # to mm
        xyz = xyz * self.scale
        tets, part = [], []
        for p in parts:
            for _, c in elems[p]:
                tets.append([self.index[n] for n in c[:4]])
                part.append(p)
        tets = np.array(tets)
        part = np.array(part)
        dy = xyz[tets, axis] - y0
        cut = (dy.min(axis=1) < 0) & (dy.max(axis=1) > 0)
        self.tets, self.part, self.xyz, self.y0 = tets[cut], part[cut], xyz, y0
        keep = [0, 2] if axis == 1 else [1, 2]
        # per tet: the edges the plane crosses, their weights, ordered around the cut's centroid
        self.cuts = []
        for t in self.tets:
            d = self.xyz[t, axis] - y0
            pts = []
            for a, b in EDGES:
                if (d[a] < 0) != (d[b] < 0):
                    w = d[a] / (d[a] - d[b])
                    pts.append((t[a], t[b], w))
            P = np.array([(1 - w) * self.xyz[a, keep] + w * self.xyz[b, keep] for a, b, w in pts])
            c = P.mean(axis=0)
            order = np.argsort(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]))
            self.cuts.append(([pts[i] for i in order], P[order]))

    def cut(self, temps: dict):
        """temps: {node id: T}. Returns (list of (k, 2) polygons in mm, mean T per polygon, part per polygon)."""
        Tn = np.array([temps.get(int(n), np.nan) for n in self.ids])
        polys, vals = [], []
        for pts, P in self.cuts:
            vals.append(np.mean([(1 - w) * Tn[a] + w * Tn[b] for a, b, w in pts]))
            polys.append(P)
        return polys, np.array(vals), self.part
