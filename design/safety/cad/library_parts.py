"""Library parts of the control and safety hardware (fidelity task 7): generate, check and render.

    /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --regenerate   # needs the vendor cache
    /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --check --out /tmp/lib-check  # vs vendor file
    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --check --sheet  # committed sheet
    xvfb-run -a /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --render

--regenerate reads vendor_parts.json and each part's cached vendor STEP (cad/library/fetch_vendor_cad.py
fetches them), moves the file into the part frame, measures it (bounding box; the side silhouette of a
DIN-rail device; the radius profile of a round device) and writes the part's part.yaml and build.py
in the shared library format (cad/library/README.md). The reconstruction in build.py is that measured
silhouette or profile, so the committed fallback matches the vendor envelope without committing the
vendor file. --check compares build("drawing") with build("vendor") and with the maker's drawing and
writes design/safety/out/cad/library_fidelity.md (limit 2 %; a part past it whose part.yaml gives a
`fidelity_note` counts as explained, as in cad/library/check_fidelity.py; part.yaml `fidelity` rows may give
the reference as drawing_mm or published_mm, and `fidelity` may also be a mapping or a sentence). With
CNT_VENDOR_CAD=off it loads no vendor file, so the committed sheet carries no number measured on a maker's
file; run it without, with --out in /tmp, for the reconstruction-vs-vendor gate. --render
writes each part's render.png and --sheet (also run by
--render) their contact sheet, out/cad/library_renders.png. Units mm.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "cad" / "library"
sys.path.insert(0, str(LIB))
import libcad as L  # noqa: E402

DATA = json.loads((HERE / "vendor_parts.json").read_text())
OUT = HERE.parent / "out" / "cad"
# Parts whose build.py is written by hand (reconstructions from drawings), rendered and checked here too
HAND = ["banner/TL50GYRAQ"]
# The rest of this task's library folders: written by hand from drawings and tables (enclosure, rail, duct,
# breakers, Pi case) or by the safety-parts fork (detectors, e-stop, gas cabinet, valves, signs, HEPA, battery)
OWN = [
    "automationdirect/WMZS1C04", "automationdirect/WMZT2C10", "automationdirect/SCE-30P24", "automationdirect/SCE-30H2408LP",
    "automationdirect/DN-R35S1", "automationdirect/T1-1515W-1", "waveshare/PI5-CASE-DIN-RAIL-B",
    "idec/XW1E-BV402M-R", "idec/FB1W-111Y", "idec/FB1W-111Z", "idec/HW1B-M1F10-S", "macurco/GD-6", "macurco/OX-6",
    "dwyer/ADPS-08-2-N", "matheson/1179F", "sherwood/807435065", "swagelok/SS-CHS8-1-3", "mcmaster-carr/2283T1",
    "mcmaster-carr/14035T22", "mcmaster-carr/7592T663", "accuform/MCHL273VA", "labconco/3887320", "labconco/3924401",
    "power-sonic/PS-1270F2",
]
# Parts whose frame has +Z up (cabinets, enclosures, the battery) or along a round part's axis: rendered Z up
Z_UP = {"matheson/1179F", "labconco/3887320", "labconco/3924401", "power-sonic/PS-1270F2", "sherwood/807435065",
        "banner/TL50GYRAQ", "automationdirect/PSD25-0P-0145H"}
# Overall dimensions on the maker's drawing, datasheet or table, in the part frame (X, Y, Z); None where the drawing
# gives no overall on that axis or the frame's extent includes features the drawing's overall leaves out.
KEYDIMS = {
    "banner/TL50GYRAQ": ((50.0, 50.0, 200.7), "datasheet 142406: 50 dia; H 173.4 above the base, plus the 19 mm M30 base and the 8.3 mm M12 QD"),
    "automationdirect/WMZS1C04": ((17.8, 80.0, 71.1), "drawing WMZS1C04.pdf: 0.70 x 3.15 x 2.80 in."),
    "automationdirect/WMZT2C10": ((35.4, 105.0, 73.0), "drawing WMZT2C10.pdf: 1.39 x 4.13 x 2.88 in. (issue 48: was 3.15 x 2.80, the WMZS1C04 housing)"),
    "automationdirect/SCE-30P24": ((533.4, 685.8, None), "drawing SCE-30P24.pdf: 21 x 27 in. nominal; the plate measures 531.8 x 684.2 on Saginaw's STEP"),
    "automationdirect/SCE-30H2408LP": ((609.6, None, None), "drawing: 24 x 30 x 8 in. body; the frame's Y includes the mounting feet (825.5) and Z the door and latch (237.4)"),
    "automationdirect/DN-R35S1": ((None, 35.0, 7.5), "drawing DN-R35S1.pdf: 35 x 7.5 x 1.0 rail; X is the cut length"),
    "automationdirect/T1-1515W-1": ((2000.0, 40.0, 40.0), "cutsheet: 2 m piece; 40 x 40 mm channel on AutomationDirect's STEP"),
    "waveshare/PI5-CASE-DIN-RAIL-B": ((71.0, 90.0, 62.0), "Waveshare outline-dimension image: 71 x 90 x 62"),
}

DIN_FRAME = ("DIN-rail library frame: X along the rail, Y up the panel, Z out of the panel (toward the door); "
             "origin on the rail centerline at the rail's front (top-hat) face, centered along the rail. "
             "Place on a 35 x 7.5 mm rail with the rail's front face at the part's z = 0.")
ROUND_FRAME = "+Z along the part's axis; origin on the axis at the reference face named in `datums`."


def mesh_points(wp, tol=0.15):
    pts, tris = [], []
    for v in wp.vals():
        for s in ((v.Solids() if hasattr(v, "Solids") else []) or [v]):  # shells-only vendor files too
            vv, ff = s.tessellate(tol, 0.3)
            off = len(pts)
            pts += [(p.x, p.y, p.z) for p in vv]
            tris += [(a + off, b + off, c + off) for a, b, c in ff]
    return np.array(pts), np.array(tris)


def side_silhouette(P, T, simplify=0.25):
    """Outline of the part seen along X (in the Y-Z plane), as a list of (y, z) points."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    polys = []
    for a, b, c in T:
        tri = Polygon([(P[i][1], P[i][2]) for i in (a, b, c)])
        if tri.area > 1e-4:
            polys.append(tri)
    u = unary_union(polys).buffer(0.3).buffer(-0.3)
    pieces = list(u.geoms) if u.geom_type == "MultiPolygon" else [u]
    out, area = [], 0.0
    for g in sorted(pieces, key=lambda g: -g.area):
        if g.area < 2.0:
            continue
        g = g.simplify(simplify, preserve_topology=True)
        out.append([(round(x, 2), round(y, 2)) for x, y in list(g.exterior.coords)[:-1]])
        area += g.area
    return out, area


def body_x_range(P, T, step=0.25):
    """X range of the housing: slices whose Y-Z extent is at least 60 % of the largest; material outside it
    (side bus plugs, latches) is returned as boxes [x0, x1, y0, y1, z0, z1]."""
    import pyvista as pv
    m = pv.PolyData(P, np.hstack([[3, *t] for t in T]))
    xs = np.arange(P[:, 0].min() + step / 2, P[:, 0].max(), step)
    ext = []
    for x in xs:
        sl = m.slice(normal="x", origin=(x, 0, 0))
        if sl.n_points < 3:
            ext.append(0.0)
            continue
        b = sl.bounds
        ext.append((b[3] - b[2]) * (b[5] - b[4]))
    ext = np.array(ext)
    big = xs[ext >= 0.6 * ext.max()]
    x0, x1 = float(big.min() - step / 2), float(big.max() + step / 2)
    boxes = []
    for sel in (P[:, 0] < x0 - 0.05, P[:, 0] > x1 + 0.05):
        Q = P[sel]
        if len(Q) > 3:
            lo, hi = Q.min(axis=0), Q.max(axis=0)
            bx = [round(float(v), 2) for v in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])]
            if sel is not None and bx[1] - bx[0] > 0.3:
                bx[0], bx[1] = (bx[0], round(x0, 2)) if bx[1] <= x0 + 0.06 else (round(x1, 2), bx[1])
                boxes.append(bx)
    return round(x0, 2), round(x1, 2), boxes


def radius_profile(P, step=0.5):
    """Max radius about Z in bins along Z: [(r, z)] outline for libcad.revolve_profile."""
    z = P[:, 2]
    r = np.hypot(P[:, 0], P[:, 1])
    lo, hi = float(z.min()), float(z.max())
    edges = np.arange(lo, hi + step, step)
    prof = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (z >= a) & (z <= b + 1e-9)
        if m.any():
            prof.append((float(r[m].max()), float(a), float(min(b, hi))))
    # merge bins whose radius is within 0.3 mm
    merged = []
    for rr, a, b in prof:
        if merged and abs(merged[-1][0] - rr) <= 0.3:
            merged[-1] = (max(merged[-1][0], rr), merged[-1][1], b)
        else:
            merged.append((rr, a, b))
    pts = [(0.0, round(merged[0][1], 2))]
    for rr, a, b in merged:
        pts += [(round(rr, 2), round(a, 2)), (round(rr, 2), round(b, 2))]
    pts.append((0.0, round(merged[-1][2], 2)))
    return pts


DIN_BUILD = '''"""{title}

Library part {ref}. Part frame: X along the 35 mm DIN rail, Y up the panel, Z out of the panel;
origin on the rail centerline at the rail's front face, centered along the rail. build("auto") uses
the maker's STEP when it is in cad/vendor-cache/ (cad/library/fetch_vendor_cad.py; not committed, see
part.yaml `vendor_cad.terms`); otherwise the reconstruction below: the side silhouette measured from
that STEP (simplified to 0.25 mm) extruded across the part's width, with the rail groove. Generated by
design/safety/cad/library_parts.py --regenerate; edit vendor_parts.json, not this file.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

WIDTH = {width}          # housing width along the rail (mm), x from {xmin} to {xmax}: the stacking pitch
SIDE_FEATURES = {side}  # material outside the housing (bus plugs, latches): [x0, x1, y0, y1, z0, z1] boxes
RIM = {rim}  # [x0, x1, width]: a rim around the body outline outside the housing, or None
SILHOUETTES = {sil}  # (y, z) outlines seen along X (body first, then clips and tabs)
DATUMS = {datums}
{drop}

def drawing() -> cq.Workplane:
    out = None
    for outline in SILHOUETTES:
        prof = cq.Workplane("YZ", origin=({xmin}, 0, 0)).polyline(outline).close().extrude(WIDTH)
        out = prof if out is None else out.union(prof)
    for x0, x1, y0, y1, z0, z1 in SIDE_FEATURES:
        out = out.union(L.box(x0, x1, y0, y1, z0, z1))
    if RIM:
        x0, x1, w = RIM
        ring = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(SILHOUETTES[0]).close().extrude(x1 - x0)
        ring = ring.cut(cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(SILHOUETTES[0]).close().offset2D(-w).extrude(x1 - x0))
        out = out.union(ring)
    return out


def build(source: str = "auto"):
    wp, used = L.choose(HERE, drawing, source)
    {post}
    return wp, used


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
'''

DROP_RAIL = '''
def _drop_rail(wp):
    """MEAN WELL's file includes a length of DIN rail; keep only the supply."""
    keep = []
    for v in wp.vals():
        for s in v.Solids():
            bb = s.BoundingBox()
            if bb.zmax <= 0.3 and bb.zmin >= -8.0 and bb.ylen <= 35.5 and bb.xlen >= 100:
                continue
            keep.append(s)
    return cq.Workplane("XY").add(cq.Compound.makeCompound(keep))
'''

ROUND_BUILD = '''"""{title}

Library part {ref}. Part frame: +Z along the part's axis, origin on the axis at {origin_note}.
build("auto") uses the maker's STEP when it is in cad/vendor-cache/ (cad/library/fetch_vendor_cad.py;
not committed, see part.yaml `vendor_cad.terms`); otherwise the reconstruction below: the radius
profile measured from that STEP, revolved. Generated by design/safety/cad/library_parts.py
--regenerate; edit vendor_parts.json, not this file.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

PROFILE = {prof}  # (r, z) outline
DATUMS = {datums}


HEX = {hex}  # wrench flats: across-flats, z0, z1, across-corners cap (or None)


def drawing() -> cq.Workplane:
    body = L.revolve_profile(PROFILE)
    if HEX:
        af, z0, z1, ac = HEX
        hexa = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0).translate((0, 0, z0))
        hexa = hexa.intersect(L.cyl(ac / 2, z0, z1))
        body = body.cut(L.cyl(ac / 2 + 1, z0, z1)).union(hexa)
    return body


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
'''


def fmt_list(pts, per_line=6, indent="    "):
    items = [f"({a}, {b})" for a, b in pts]
    lines = [", ".join(items[i:i + per_line]) for i in range(0, len(items), per_line)]
    return "[\n" + ",\n".join(indent + ln for ln in lines) + ",\n]"


def regenerate(only=None):
    for p in DATA["parts"]:
        if only and p["pn"] not in only:
            continue
        ref = f"{p['slug']}/{p['pn']}"
        d = LIB / ref
        d.mkdir(parents=True, exist_ok=True)
        cache = L.cache_dir(d) / p["file"]
        if not cache.exists():
            print(f"skip {ref}: {cache} not cached")
            continue
        rec = {"file": p["file"], "url": p["url"], "sha256": L.sha256(cache), "bytes": cache.stat().st_size,
               "to_part_frame": p["tf"]}
        if p.get("member"):
            rec["member"] = p["member"]
        meta = {
            "part_number": p["pn"], "vendor": p["vendor"], "manufacturer": p["manufacturer"], "description": p["desc"],
            "link": p["link"], "price_usd": p["price"], "used_in": p["used_in"],
            "frame": DIN_FRAME if p["kind"] == "din" else ROUND_FRAME,
            "vendor_cad": {"terms": DATA["terms"][p["slug"]], "files": [rec]},
            "drawing": {"url": p["drawing"]["url"], "note": p["drawing"].get("note", "")},
        }
        (d / "part.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, width=110, allow_unicode=True))
        vend, used = L.choose(d, lambda: None, "vendor")
        if p.get("drop_rail"):
            exec(DROP_RAIL, g := {"cq": __import__("cadquery")})
            vend = g["_drop_rail"](vend)
        P, T = mesh_points(vend)
        mn, mx = P.min(axis=0), P.max(axis=0)
        if p["kind"] == "din":
            sil, area = side_silhouette(P, T)
            bx0, bx1, side = body_x_range(P, T)
            if p.get("side_features") is not None:
                side = p["side_features"]
            datums = {
                "rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                               "note": "rail centerline at the rail's front face; " + p.get("rail_conf", "seat and centerline from slicing the vendor file (gap of the 35 mm rail groove)")},
                "front": {"origin": (0.0, round(float((mn[1] + mx[1]) / 2), 2), round(float(mx[2]), 2)), "normal": (0.0, 0.0, 1.0)},
                "left_side": {"origin": (bx0, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "note": "housing face; stacking pitch is the housing width"},
                "right_side": {"origin": (bx1, 0.0, 0.0), "normal": (1.0, 0.0, 0.0)},
                "top": {"origin": (0.0, round(float(mx[1]), 2), 0.0), "normal": (0.0, 1.0, 0.0)},
                "bottom": {"origin": (0.0, round(float(mn[1]), 2), 0.0), "normal": (0.0, -1.0, 0.0)},
            }
            src = DIN_BUILD.format(
                title=f"{p['manufacturer']} {p['pn']}: {p['desc']}.", ref=ref, width=round(bx1 - bx0, 2), side=json.dumps(side), rim=json.dumps(p.get("rim")).replace("null", "None"),
                xmin=bx0, xmax=bx1, sil="[\n" + ",\n".join(fmt_list(o, indent="        ") for o in sil) + ",\n]", datums=json.dumps(datums, indent=4).replace("[", "(").replace("]", ")"),
                drop=DROP_RAIL if p.get("drop_rail") else "",
                post="if used == \"vendor\":\n        wp = _drop_rail(wp)" if p.get("drop_rail") else "pass")
            recon = [
                {"feature": "envelope width x height x depth", "value_mm": f"{mx[0]-mn[0]:.2f} x {mx[1]-mn[1]:.2f} x {mx[2]-mn[2]:.2f}",
                 "source": "measured on the vendor STEP in the part frame (2026-12-10)", "confidence": "high"},
                {"feature": "side silhouette (Y-Z outlines seen along X), extruded across the width", "value_mm": f"{len(sil)} outline(s), {sum(len(o) for o in sil)} points, area {area:.0f} mm2",
                 "source": "measured on the vendor STEP, simplified to 0.25 mm", "confidence": "high for the outline; the front detail (terminals, LEDs, ports) is not reproduced"},
                {"feature": "housing width (stacking pitch) and side features", "value_mm": f"{bx1 - bx0:.2f} wide (x {bx0:.2f} to {bx1:.2f}); {len(side)} side feature box(es) outside it",
                 "source": "vendor STEP: slices whose Y-Z extent is at least 60 % of the largest", "confidence": "medium (the bus plug of one module enters its neighbor)"},
            ] + ([{"feature": "bus blade and side rim (left face)", "value_mm": p["side_note"], "source": "vendor STEP split outside the housing (2026-12-10)",
                   "confidence": "high for the blade; medium for the rim (width from its volume)"}] if p.get("side_note") else []) + [
                {"feature": "rail centerline and seat", "value_mm": f"rail center {-mn[1]:.2f} above the bottom edge; seat {-mn[2]:.2f} in front of the rearmost point",
                 "source": "vendor STEP: center of the 35 mm gap in the groove or clip, found by slicing", "confidence": p.get("rail_conf", "medium")},
                {"feature": "drawing check", "value_mm": f"drawing W {p['drawing']['width']} H {p['drawing']['height']} D {p['drawing']['depth']}",
                 "source": p["drawing"]["url"], "confidence": "drawing values; see design/safety/out/cad/library_fidelity.md"},
            ]
        else:
            if p.get("hex"):
                # the hex is drawn separately; its corners and corner chamfers must not leak into the round
                # profile in the bins that straddle its ends (PSD25: 28.3 instead of 27.0 just above the flats)
                af, z0, z1, _ = p["hex"]
                P = P.copy()
                rr = np.hypot(P[:, 0], P[:, 1])
                k = (P[:, 2] >= z0 - 1.5) & (P[:, 2] <= z1 + 1.5) & (rr > af / 2)
                P[k, 0] *= (af / 2) / rr[k]
                P[k, 1] *= (af / 2) / rr[k]
            prof = radius_profile(P)
            datums = {"axis_origin": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": p["drawing"].get("note", "")},
                      "top": {"origin": (0.0, 0.0, round(float(mx[2]), 2)), "normal": (0.0, 0.0, 1.0)}}
            src = ROUND_BUILD.format(title=f"{p['manufacturer']} {p['pn']}: {p['desc']}.", ref=ref,
                                     origin_note=p["drawing"].get("note", "its reference face"), prof=fmt_list(prof), hex=json.dumps(p.get("hex")).replace("null", "None").replace("[", "(").replace("]", ")"),
                                     datums=json.dumps(datums, indent=4).replace("[", "(").replace("]", ")"))
            recon = [
                {"feature": "envelope (diameter x length)", "value_mm": f"{2*max(r for r, _ in prof):.2f} x {mx[2]-mn[2]:.2f}",
                 "source": "measured on the vendor STEP in the part frame (2026-12-10)", "confidence": "high"},
                {"feature": "radius profile along the axis, revolved", "value_mm": f"{len(prof)} points",
                 "source": "measured on the vendor STEP (max radius in 0.5 mm bins)", "confidence": "high for the outline; flats, threads and connector keys are round"},
                {"feature": "drawing check", "value_mm": f"drawing {p['drawing']['width']} x {p['drawing']['height']} x {p['drawing']['depth']}",
                 "source": p["drawing"]["url"], "confidence": "drawing values"},
            ]
        meta["reconstruction"] = recon
        meta["datums"] = json.loads(json.dumps(datums))
        (d / "part.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, width=110, allow_unicode=True))
        (d / "build.py").write_text(src)
        print(f"wrote {ref}: bbox {mx - mn}", flush=True)


def load(ref):
    return L.load_module(ref)


def solids_volume(wp):
    tot = 0.0
    for v in wp.vals():
        for s in (v.Solids() if hasattr(v, "Solids") else [v]):
            try:
                tot += abs(s.Volume())
            except Exception:  # noqa: BLE001
                pass
    return tot


def mesh_dims(wp, tol=None):
    """Extents from the tessellation (OCC's bounding box is unbounded on some vendor files, e.g. P1-540)."""
    if tol is None:
        b = wp.val().BoundingBox() if len(wp.vals()) == 1 else None
        span = max(b.xlen, b.ylen, b.zlen) if b is not None and b.xlen < 1e6 else 500.0
        tol = max(0.05, span / 3000)
    P, _ = mesh_points(wp, tol)
    return tuple(float(x) for x in (P.max(axis=0) - P.min(axis=0)))


def all_refs():
    return [f"{p['slug']}/{p['pn']}" for p in DATA["parts"]] + HAND + OWN


def pct(a, b):
    return 100.0 * (a - b) / b


def _num(v):
    """A diff_pct as a float, or None (missing, or text such as 'n/a')."""
    try:
        return None if v is None else float(str(v).replace("%", "").strip())
    except ValueError:
        return None


def fidelity_rows(y: dict) -> tuple[list[dict], str]:
    """part.yaml `fidelity` as a list of rows, whatever its form, and any free text it carries.

    The library has three forms: a list of rows (feature, drawing_mm or published_mm, model_mm, diff_pct), a mapping
    (one row, or feature name -> row or text), and a sentence (waveshare/PI5-CASE-DIN-RAIL-B). The reference value is
    drawing_mm, else published_mm, so both spellings read the same."""
    f = y.get("fidelity")
    if isinstance(f, dict):                # issue 48: old rows under fidelity.checks; the new gate keys are not rows
        f = f["checks"] if "checks" in f else (
            {k: v for k, v in f.items() if k not in ("dimension_checks", "exceptions", "mating_faces", "scores_file")}
            or None)
    rows, text = [], ""
    if isinstance(f, list):
        rows = [dict(q) for q in f if isinstance(q, dict)]
        text = "; ".join(str(q) for q in f if not isinstance(q, dict))
    elif isinstance(f, dict):
        if "feature" in f or "diff_pct" in f:
            rows = [dict(f)]
        else:
            for k, v in f.items():
                if isinstance(v, dict):
                    rows.append({"feature": str(v.get("feature", k)), **{kk: vv for kk, vv in v.items() if kk != "feature"}})
                else:
                    text += ("; " if text else "") + f"{k}: {v}"
    elif f:
        text = str(f)
    for q in rows:
        q["feature"] = str(q.get("feature", ""))
        q["ref_mm"] = q.get("drawing_mm", q.get("published_mm"))
    return rows, text


def check(out=OUT):
    rows, worst_v, worst_d = [], 0.0, 0.0
    vendor_off = os.environ.get("CNT_VENDOR_CAD", "").strip().lower() == "off"
    for ref in all_refs():
        m = load(ref)
        dwg, _ = m.build("drawing")
        y = yaml.safe_load((LIB / ref / "part.yaml").read_text())
        registered = bool(((y.get("vendor_cad") or {}).get("files")) if isinstance(y.get("vendor_cad"), dict) else False)
        row = {"ref": ref, "recon": mesh_dims(dwg), "vendor": None, "dwg": None, "dwg_src": "", "rows": [],
               "vstate": ("not loaded (CNT_VENDOR_CAD=off)" if vendor_off else "not cached in this run")
               if registered else "not published"}
        if registered and not vendor_off:
            try:
                ven, _ = m.build("vendor")
                row["vendor"] = mesh_dims(ven)
            except FileNotFoundError:
                pass
        p = next((q for q in DATA["parts"] if f"{q['slug']}/{q['pn']}" == ref), None)
        if p:
            w, h, dp = (p["drawing"][k] for k in ("width", "height", "depth"))
            order = (w, dp, h) if p["kind"] == "revolve" else (w, h, dp)  # a round part's height runs along its Z axis
            row["dwg"] = tuple(float(x) if isinstance(x, (int, float)) else None for x in order)
            row["dwg_src"] = p["drawing"].get("note", "") or "maker's drawing"
            row["dwg_ref"] = "vendor"  # the generated reconstruction copies the vendor file; the drawing checks the file
        elif ref in KEYDIMS:
            row["dwg"], row["dwg_src"] = KEYDIMS[ref]
            row["dwg_ref"] = "recon"
        row["rows"], row["fid_text"] = fidelity_rows(y)
        row["fid_note"] = str(y.get("fidelity_note") or "").strip()
        rows.append(row)

    def fmt(t):
        return " x ".join("-" if x is None else f"{x:.1f}" for x in t)

    lines = ["# Control and safety library parts: fidelity", "",
             "Generated by `design/safety/cad/library_parts.py --check`. Extents in each part's own frame (mm, X x Y x Z), "
             "measured on the tessellated solid.", "",
             "- **Reconstruction** is the committed `build(\"drawing\")`.",
             "- **Vendor STEP** is the maker's file, cached in `cad/vendor-cache/` and never committed (the makers' terms "
             "do not allow redistribution); \"not published\" means the maker offers none, or none was reachable without "
             "signing in; \"not cached in this run\" means the part.yaml registers one that this run's cache lacks. The "
             "committed sheet is made with `CNT_VENDOR_CAD=off`, which loads no vendor file, so no number measured on a "
             "maker's file appears here; `--check --out /tmp/...` without it runs the reconstruction-vs-vendor gate.",
             "- **Drawing** is the maker's dimensioned drawing, datasheet or catalog table; a dash means that axis is not "
             "dimensioned, or the part's frame includes features the drawing's overall leaves out (see the note).",
             "- Differences are in percent. For a part rebuilt from its vendor file the drawing is compared with the vendor "
             "file; for a part drawn by hand it is compared with the reconstruction.", "",
             "| Part | Reconstruction | Vendor STEP | Recon vs vendor | Drawing | vs drawing | Note |",
             "|---|---|---|---|---|---|---|"]
    explained = []   # (ref, worst %, note): past 2 % for the reason the part's part.yaml gives (fidelity_note)
    for r in rows:
        part_v, part_d = 0.0, 0.0
        if r["vendor"]:
            dv = [pct(a, b) for a, b in zip(r["recon"], r["vendor"])]
            part_v = max(abs(x) for x in dv)
            vtxt, dvt = fmt(r["vendor"]), ", ".join(f"{x:+.2f}" for x in dv)
        else:
            vtxt, dvt = r["vstate"], "n/a"
        if r["dwg"]:
            base = r["vendor"] if (r.get("dwg_ref") == "vendor" and r["vendor"]) else r["recon"]
            dd = [None if b is None else pct(a, b) for a, b in zip(base, r["dwg"])]
            dtxt = fmt(r["dwg"])
            ddt = ", ".join("-" if x is None else f"{x:+.2f}" for x in dd)
            if r.get("dwg_ref") == "recon":
                part_d = max([0.0] + [abs(x) for x in dd if x is not None])
        elif r["rows"]:
            dtxt = "; ".join(f"{q['feature'][:48]}: {q['ref_mm']}" for q in r["rows"][:2])
            dims = [q for q in r["rows"] if _num(q.get("diff_pct")) is not None and "volume" not in q["feature"]]
            ddt = ", ".join(f"{_num(q['diff_pct']):+.2f}" for q in dims) or "n/a"
            part_d = max([0.0] + [abs(_num(q["diff_pct"])) for q in dims])
            vols = [q for q in r["rows"] if "volume" in q["feature"]]
            if vols:  # a volume row is not a key dimension: report it in the note
                r["dwg_src"] = "; ".join(f"volume {q.get('model_mm')} vs {q['ref_mm']} ({q.get('diff_pct')} %): {str(q.get('note', ''))[:120]}" for q in vols)
        else:
            dtxt, ddt = "see part.yaml", "n/a"
        note = r["dwg_src"] if (r["dwg"] or r["dwg_src"]) else ("rows from part.yaml `fidelity`" if r["rows"] else r["fid_text"][:160])
        if max(part_v, part_d) > 2.0 and r["fid_note"]:
            explained.append((r["ref"], max(part_v, part_d), r["fid_note"]))
            note = (note + "; " if note else "") + "explained (part.yaml `fidelity_note`): " + r["fid_note"].replace("|", "/")[:200]
        else:
            worst_v, worst_d = max(worst_v, part_v), max(worst_d, part_d)
        lines.append(f"| `{r['ref']}` | {fmt(r['recon'])} | {vtxt} | {dvt} | {dtxt} | {ddt} | {note} |")
    n_ven = sum(1 for r in rows if r["vendor"])
    lines += ["", (f"Largest reconstruction-vs-vendor difference: {worst_v:.2f} % over {n_ven} parts (limit 2 %)." if n_ven else
                   "Reconstruction vs vendor STEP: not compared in this run (no vendor file loaded)."),
              f"Largest hand-reconstruction-vs-drawing difference on a dimensioned axis: {worst_d:.2f} % (limit 2 %).",
              "Explained, outside the limit for the reason the part's part.yaml gives in `fidelity_note` (as "
              "`cad/library/check_fidelity.py` treats it): " +
              (", ".join(f"`{ref}` {w:.2f} %" for ref, w, _ in explained) or "none") + ".", "",
              "A drawing value differs from the vendor file where the two measure different things (DIN clips, latch tabs, "
              "terminal plugs and connectors that the drawing's overall dimension leaves out); the part.yaml `drawing.note` or "
              "the Note column says which. A hand reconstruction is built from its drawing, so agreement there checks the "
              "build against its own inputs; only the parts with a cached vendor STEP have an independent check. "
              "Low-confidence features (estimates) are listed in each part.yaml."]
    out.mkdir(parents=True, exist_ok=True)
    (out / "library_fidelity.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[-7:]))
    return 0 if (worst_v <= 2.0 and worst_d <= 2.0) else 1


def render(only=None, compare_dir=Path("/tmp/fid7-compare")):
    """render.png (committed): the reconstruction alone. The side-by-side with the vendor STEP goes to /tmp only."""
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    compare_dir.mkdir(parents=True, exist_ok=True)

    def shot(wp, title, W=640, H=600, zup=False):
        b0 = wp.val().BoundingBox() if len(wp.vals()) == 1 else None
        span = max(b0.xlen, b0.ylen, b0.zlen) if b0 is not None and b0.xlen < 1e6 else 300.0
        P, T = mesh_points(wp, max(0.05, span / 3000))
        msh = pv.PolyData(P, np.hstack([[3, *t] for t in T]))
        b = msh.bounds
        c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
        r = max(b[1] - b[0], b[3] - b[2], b[5] - b[4])
        pl = pv.Plotter(off_screen=True, window_size=(W, H))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        pl.add_mesh(msh, color="#c3ccd5", smooth_shading=False, specular=0.15, ambient=0.25)
        pl.add_mesh(msh.extract_feature_edges(35), color="#2c3e50", line_width=1)
        pl.camera.focal_point = c
        # wall and DIN parts: Y up, Z toward the viewer; cabinets, batteries and round parts on their axis: Z up
        pl.camera.position = c + (np.array([0.9, 1.25, 0.55]) if zup else np.array([0.9, 0.55, 1.25])) * r * 3
        pl.camera.up = (0, 0, 1) if zup else (0, 1, 0)
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = r * 0.62
        im = Image.fromarray(pl.screenshot(return_img=True))
        pl.close()
        dr = ImageDraw.Draw(im)
        dr.text((10, 8), title, fill=(20, 20, 20), font=ImageFont.truetype(F, 17))
        dr.text((10, H - 26), f"{b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm (X x Y x Z)", fill=(60, 60, 60),
                font=ImageFont.truetype(F, 15))
        return im

    for ref in all_refs():
        if only and ref.split("/")[1] not in only and ref not in only:
            continue
        m = load(ref)
        y = yaml.safe_load((LIB / ref / "part.yaml").read_text())
        cut = getattr(m, "cut", None)
        if cut is not None:      # rail and duct: show a short piece so the slots read
            wp, note = cut(250.0), "shown cut to 250 mm"
        else:
            wp, note = m.build("drawing")[0], ""
        zup = ref in Z_UP
        im = shot(wp, "reconstruction (committed build.py)" + (f", {note}" if note else ""), zup=zup)
        head = f"{ref}: render, not a photo"
        sub = str(y.get("description", ""))[:95]
        out = Image.new("RGB", (im.width, im.height + 62), "white")
        out.paste(im, (0, 62))
        dr = ImageDraw.Draw(out)
        dr.text((10, 8), head, fill=(10, 10, 10), font=ImageFont.truetype(F, 19))
        dr.text((10, 36), sub, fill=(70, 70, 70), font=ImageFont.truetype(F, 13))
        out.save(LIB / ref / "render.png")
        try:
            ven = m.build("vendor")[0]
            if cut is None:
                cmp_ = Image.new("RGB", (im.width * 2, im.height + 40), "white")
                cmp_.paste(shot(ven, "maker's STEP (cache, not committed)", zup=zup), (0, 40))
                cmp_.paste(im, (im.width, 40))
                ImageDraw.Draw(cmp_).text((10, 8), f"{ref}: comparison for the fidelity check (not committed)",
                                          fill=(10, 10, 10), font=ImageFont.truetype(F, 19))
                cmp_.save(compare_dir / (ref.replace("/", "__") + ".png"))
        except FileNotFoundError:
            pass
        print("rendered", ref, flush=True)


def contact_sheet(cols: int = 8, tw: int = 320, th: int = 331):
    """out/cad/library_renders.png: every committed render.png of this task's library parts, in BOM order."""
    from PIL import Image, ImageDraw, ImageFont
    refs = all_refs()
    rows = (len(refs) + cols - 1) // cols
    head = 44
    sheet = Image.new("RGB", (cols * tw, rows * th + head), "white")
    for i, ref in enumerate(refs):
        im = Image.open(LIB / ref / "render.png").convert("RGB").resize((tw, th))
        sheet.paste(im, ((i % cols) * tw, head + (i // cols) * th))
    ImageDraw.Draw(sheet).text((12, 10), f"Control and safety library parts ({len(refs)}): committed reconstructions, renders, not photos",
                               fill=(10, 10, 10), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "library_renders.png", optimize=True)
    print("wrote", OUT / "library_renders.png", sheet.size)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--regenerate", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--sheet", action="store_true", help="contact sheet of the committed render.png files")
    ap.add_argument("--only", nargs="*", help="part numbers to regenerate or render (default all)")
    ap.add_argument("--out", type=Path, default=OUT, help="where --check writes library_fidelity.md")
    a = ap.parse_args()
    rc = 0
    if a.regenerate:
        regenerate(a.only)
    if a.check:
        rc = check(a.out)
    if a.render:
        render(a.only)
    if a.render or a.sheet:
        contact_sheet()
    return rc


if __name__ == "__main__":
    sys.exit(main())
