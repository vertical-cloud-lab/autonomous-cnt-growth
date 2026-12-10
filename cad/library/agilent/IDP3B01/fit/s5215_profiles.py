#!/usr/bin/env python3
"""Measure Agilent (Varian) interface drawing S5215 rev 2 from its vector paths and write ../s5215_profiles.json.

S5215 ("Callisto interface & installation", the IDP-3 outline drawing) is printed in IDP-3 manual 699904350
Rev B (2007) and Rev D (2011) as vector paths generated from Varian's CAD: every visible edge of the five
orthographic views is a polyline. The sheet is a D-size drawing at 1:2, printed at 25 % on a letter page, so one
PDF point is exactly 8 mm / (72 / 25.4) -> 0.354331 pt/mm. This script

1. downloads the Rev D manual (a distributor's public copy; never committed) into /tmp,
2. turns page 11 (Figure 1, AC version) into polylines in sheet coordinates (u right, v up),
3. maps each view into the pump frame of build.py (mm): origin at the exhaust-end face, on the long centerline,
   on the base plane; +Y toward the power end, +Z up, the NW16 inlet on -X,
4. rasterizes each view at 20 px/mm and takes its outer silhouette (cv2), clips per-section silhouettes, and
5. reads the edge curves the CadQuery model is fitted to (cowling plan lines, round and chamfer edges).

    python cad/library/agilent/IDP3B01/fit/s5215_profiles.py [--pdf /tmp/idp3_manual_revD.pdf]

Needs PyMuPDF, numpy, opencv-python-headless and shapely (not needed by build.py itself).
"""
from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "s5215_profiles.json"
URL = "https://cdn.shopify.com/s/files/1/0598/4021/files/Agilent_IDP-3_Manual.pdf"   # Rev D (699904350D), June 2011
PAGE = 11
S = 72 / 25.4 / 2 / 4          # pt per mm: 1:2 drawing printed at 25 % -> 0.354331
U0, VB = -464.58, -321.67      # sheet u of the exhaust-end cowling face (358 dim extension line); v of the base plane
PX = 20.0                      # raster for silhouettes, px per mm


def sheet_polylines(pdf: Path):
    import pymupdf
    page = pymupdf.open(pdf)[PAGE - 1]
    polys = []
    for g in page.get_drawings():
        col = g.get("color")
        if not col or col[1] > 0.01:             # black geometry only (dimensions are blue)
            continue
        pts = []
        for it in g["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if pts and abs(pts[-1][0] - a.x) < 1e-6 and abs(pts[-1][1] - a.y) < 1e-6:
                    pts.append((b.x, b.y))
                else:
                    if len(pts) > 1:
                        polys.append(pts)
                    pts = [(a.x, a.y), (b.x, b.y)]
        if len(pts) > 1:
            polys.append(pts)
    return [np.array([(-y, -x) for x, y in p]) for p in polys]          # page is turned 90 deg: u = -y, v = -x


def views(polys):
    def region(u0, u1, v0, v1):
        return [P for P in polys if P[:, 0].min() >= u0 and P[:, 0].max() <= u1 and P[:, 1].min() >= v0 and P[:, 1].max() <= v1]
    right = region(-260, -175, -330, -250)
    A = np.vstack(right)
    ucr = (A[:, 0].min() + A[:, 0].max()) / 2
    spec = {
        "side": ((-470, -335, -330, -240), lambda P: np.c_[(P[:, 0] - U0) / S, (P[:, 1] - VB) / S]),          # from +X: (Y, Z)
        "top": ((-470, -335, -215, -140), lambda P: np.c_[(P[:, 0] - U0) / S, -(P[:, 1] + 174.195) / S]),   # (Y, X)
        "bottom": ((-470, -335, -450, -380), lambda P: np.c_[(P[:, 0] - U0) / S, (P[:, 1] + 413.36) / S]),  # (Y, X)
        "exhaust_end": ((-615, -555, -330, -250), lambda P: np.c_[(P[:, 0] + 584.33) / S, (P[:, 1] - VB) / S]),  # (X, Z)
        "power_end": ((-260, -175, -330, -250), lambda P: np.c_[-(P[:, 0] - ucr) / S, (P[:, 1] - VB) / S]),       # (X, Z)
    }
    return {k: [f(P) for P in region(*r)] for k, (r, f) in spec.items()}


def silhouette(P, eps=0.08):
    A = np.vstack(P)
    lo = A.min(0) - 3
    hi = A.max(0) + 3
    W, H = np.ceil((hi - lo) * PX).astype(int)
    img = np.zeros((H, W), np.uint8)
    for p in P:
        q = np.round((p - lo) * PX).astype(np.int32)
        q[:, 1] = H - 1 - q[:, 1]
        cv2.polylines(img, [q], False, 255, 2)
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    ff = img.copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 128)
    sil = (ff != 128).astype(np.uint8) * 255
    c = max(cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    c = cv2.approxPolyDP(c, eps * PX, True)[:, 0, :].astype(float)
    xy = np.c_[c[:, 0] / PX + lo[0], (H - 1 - c[:, 1]) / PX + lo[1]]
    return Polygon(xy).buffer(-1.0 / PX)          # the 2 px stroke puts the contour half a stroke outside the line


def clip(poly, *boxes, keep=None):
    g = poly.intersection(unary_union([box(*b) for b in boxes]))
    if keep is not None:
        g = g.union(poly.intersection(unary_union([box(*b) for b in keep])))
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    g = g.simplify(0.03)
    return [[round(x, 3), round(y, 3)] for x, y in list(g.exterior.coords)[:-1]]


def curve(P_list, y0, y1, a0, a1, minspan):
    """the longest polyline inside the window, sorted along its first coordinate"""
    best = None
    for P in P_list:
        if P[:, 0].min() >= y0 and P[:, 0].max() <= y1 and P[:, 1].min() >= a0 and P[:, 1].max() <= a1 and np.ptp(P[:, 0]) >= minspan:
            if best is None or np.ptp(P[:, 0]) > np.ptp(best[:, 0]):
                best = P
    if best is None:
        raise SystemExit(f"no polyline in window {(y0, y1, a0, a1)}")
    best = best[np.argsort(best[:, 0])]
    return [[round(float(x), 3), round(float(y), 3)] for x, y in best]


def corner3(P_list, y0, y1, a0, a1):
    """the 3-point polyline (end, corner, end) spanning the window"""
    for P in P_list:
        if len(P) == 3 and P[:, 0].min() >= y0 and P[:, 0].max() <= y1 and P[:, 1].min() >= a0 and P[:, 1].max() <= a1 \
                and np.ptp(P[:, 0]) > 100:
            return [[round(float(x), 3), round(float(y), 3)] for x, y in P]
    raise SystemExit("no 3-point outline")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="/tmp/idp3_manual_revD.pdf")
    a = ap.parse_args()
    pdf = Path(a.pdf)
    if not pdf.exists():
        urllib.request.urlretrieve(URL, pdf)
    V = views(sheet_polylines(pdf))
    side, top, end = silhouette(V["side"]), silhouette(V["top"]), silhouette(V["exhaust_end"])
    pw_end = silhouette(V["power_end"])
    Y_FC, Y_RC = 93.47, 207.78                     # cowl / frame joints (side and top views)
    out = dict(
        source="Agilent/Varian drawing S5215 rev 2, IDP-3 manual 699904350 Rev D p. 4 (PDF page 11), vector paths",
        scale_pt_per_mm=round(S, 6),
        coords="build.py: origin at the exhaust-end face on the long centerline on the base plane; +Y to the power end, +Z up, inlet on -X",
        silhouettes=dict(
            side_yz=clip(side, (-5, -1, 400, 200)), top_yx=clip(top, (-5, -80, 400, 80)),
            exhaust_end_xz=clip(end, (-80, -1, 80, 200)), power_end_xz=clip(pw_end, (-80, -1, 80, 200)),
            areas_mm2=dict(side=round(side.area, 1), top=round(top.area, 1), exhaust_end=round(end.area, 1), power_end=round(pw_end.area, 1))),
        front_cowl=dict(
            side_yz=clip(side, (0.0, 10.0, Y_FC, 178.0)),                                    # no barb, no plate
            plan_yx=clip(top, (0.0, -80, Y_FC, 80)),
            end_xz=clip(end, (-80, 10.0, 80, 174.6), keep=[(-16.0, 10.0, 16.0, 177.7)]),     # no inlet flange, keep the ballast boss
            top_edge_plan=curve(V["top"], 7, 68, 40, 63, 50) + curve(V["top"], 66, 94, 60, 63, 20),     # (Y, X) top face edge
            side_plan=curve(V["top"], 4, 68, 50, 70, 50) + curve(V["top"], 66, 94, 68, 70, 20),         # (Y, X) side face
            top_line=curve(V["side"], 7, 68, 170, 174, 50) + [max(curve(V["side"], 66, 94, 166, 175, 20), key=lambda q: q[1])],  # (Y, Z) top
            side_top_edge=curve(V["side"], 4, 68, 163, 167, 50) + curve(V["side"], 66, 94, 165, 167.5, 20)[-1:]),  # (Y, Z)
        rear_cowl=dict(
            side_yz=clip(side, (Y_RC, 6.97, 360, 170.0)),     # above the base plate
            top_edge_plan=curve(V["top"], 248, 354, 30, 56, 80),        # (Y, X) top face edge (upper chamfer)
            side_plan=curve(V["top"], 248, 354, 55, 59, 80),            # (Y, X) side face
            upper_chamfer_edge=curve(V["side"], 248, 354, 120, 146, 80),     # (Y, Z) on the side face
            lower_chamfer_edge=curve(V["side"], 251, 354, 58, 82, 80),       # (Y, Z) on the side face
            lower_scoop=curve(V["side"], 237, 252, 50, 59, 10),              # (Y, Z) S-curve into the scoop
            bottom_edge=curve(V["bottom"], 262, 310, 45, 47.5, 40) + curve(V["bottom"], 309, 355, 42, 46, 40)[1:]),  # (Y, X)
        frame=dict(                                                 # three-point outlines: end, corner, end
            side_plan=corner3(V["top"], 90, 212, 50, 64),              # (Y, X): side face with draft, then the top face edge
            top_line=corner3(V["side"], 90, 212, 157, 168)),           # (Y, Z): top with draft, then the side face top edge
    )
    rc = out["rear_cowl"]
    w = [(Y_RC, 59.7)] + [tuple(q) for q in rc["side_plan"]] + [(357.52, rc["side_plan"][-1][1])]
    half = [(y, x) for y, x in w]
    plan = Polygon(half + [(y, -x) for y, x in reversed(half)])
    rc["plan_yx"] = clip(top.intersection(plan), (Y_RC, -80, 360, 80))
    OUT.write_text(json.dumps(out, indent=1))
    print("wrote", OUT, {k: len(v) for k, v in out["silhouettes"].items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
