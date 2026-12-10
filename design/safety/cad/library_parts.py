"""Library parts of the control and safety hardware (fidelity task 7): generate, check and render.

    /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --regenerate   # needs the vendor cache
    /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --check        # reconstruction vs vendor file
    xvfb-run -a /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --render

--regenerate reads vendor_parts.json and each part's cached vendor STEP (cad/library/fetch_vendor_cad.py
fetches them), moves the file into the part frame, measures it (bounding box; the side silhouette of a
DIN-rail device; the radius profile of a round device) and writes the part's part.yaml and build.py
in the shared library format (cad/library/README.md). The reconstruction in build.py is that measured
silhouette or profile, so the committed fallback matches the vendor envelope without committing the
vendor file. --check compares build("drawing") with build("vendor") and with the maker's drawing and
writes design/safety/out/cad/library_fidelity.md. --render writes each part's render.png. Units mm.
"""
from __future__ import annotations

import argparse
import json
import math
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

DIN_FRAME = ("DIN-rail library frame: X along the rail, Y up the panel, Z out of the panel (toward the door); "
             "origin on the rail centerline at the rail's front (top-hat) face, centered along the rail. "
             "Place on a 35 x 7.5 mm rail with the rail's front face at the part's z = 0.")
ROUND_FRAME = "+Z along the part's axis; origin on the axis at the reference face named in `datums`."


def mesh_points(wp, tol=0.15):
    pts, tris = [], []
    for v in wp.vals():
        for s in (v.Solids() if hasattr(v, "Solids") else [v]):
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


def check():
    rows = []
    refs = [f"{p['slug']}/{p['pn']}" for p in DATA["parts"]] + HAND
    for ref in refs:
        m = load(ref)
        dwg, _ = m.build("drawing")
        bd = L.bbox_dims(dwg)
        row = {"ref": ref, "recon": bd, "vendor": None}
        try:
            ven, _ = m.build("vendor")
            row["vendor"] = L.bbox_dims(ven)
        except FileNotFoundError:
            pass
        p = next((q for q in DATA["parts"] if f"{q['slug']}/{q['pn']}" == ref), None)
        row["drawing"] = (p["drawing"]["width"], p["drawing"]["height"], p["drawing"]["depth"]) if p else None
        rows.append(row)
    lines = ["# Library parts of the control and safety hardware: fidelity (generated by `design/safety/cad/library_parts.py --check`)", "",
             "Bounding boxes in each part's frame (mm). `vendor` is the maker's STEP (cached, not committed); `reconstruction` is the committed",
             "build(\"drawing\"); `drawing` is the maker's dimensioned drawing or datasheet. Differences are reconstruction minus reference, in percent.", "",
             "| Part | Reconstruction (X x Y x Z) | Vendor STEP | Recon vs vendor | Drawing (W x H x D) | Vendor vs drawing |",
             "|---|---|---|---|---|---|"]
    worst = 0.0
    for r in rows:
        rc = " x ".join(f"{x:.1f}" for x in r["recon"])
        if r["vendor"]:
            vd = " x ".join(f"{x:.1f}" for x in r["vendor"])
            diff = [100 * (a - b) / b for a, b in zip(r["recon"], r["vendor"])]
            worst = max(worst, max(abs(x) for x in diff))
            dv = ", ".join(f"{x:+.1f}" for x in diff)
        else:
            vd, dv = "not cached", "n/a"
        if r["drawing"]:
            dw = " x ".join(str(x) for x in r["drawing"])
            ref = r["vendor"] or r["recon"]
            vdd = []
            for a, b in zip(ref, r["drawing"]):
                try:
                    vdd.append(f"{100 * (a - float(b)) / float(b):+.1f}")
                except (TypeError, ValueError):
                    vdd.append("n/a")
            vdd = ", ".join(vdd)
        else:
            dw, vdd = "see part.yaml", "n/a"
        lines.append(f"| `{r['ref']}` | {rc} | {vd} | {dv} | {dw} | {vdd} |")
    lines += ["", f"Largest reconstruction-vs-vendor difference: {worst:.2f} %.",
              "Vendor-vs-drawing differences above 2 % come from what each one includes (DIN clips, latch tabs, terminal plugs and",
              "connectors that the drawing's overall dimension leaves out); the part.yaml `drawing.note` says which."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "library_fidelity.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if worst <= 2.0 else 1


def render():
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    refs = [f"{p['slug']}/{p['pn']}" for p in DATA["parts"]] + HAND

    def mesh(wp):
        P, T = mesh_points(wp, 0.1)
        return pv.PolyData(P, np.hstack([[3, *t] for t in T]))

    for ref in refs:
        m = load(ref)
        panes = [("reconstruction (committed)", m.build("drawing")[0])]
        try:
            panes.insert(0, ("maker's STEP (not committed)", m.build("vendor")[0]))
        except FileNotFoundError:
            pass
        W, H = 560, 560
        ims = []
        for title, wp in panes:
            msh = mesh(wp)
            b = msh.bounds
            c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
            r = max(b[1] - b[0], b[3] - b[2], b[5] - b[4])
            pl = pv.Plotter(off_screen=True, window_size=(W, H))
            pl.set_background("white")
            pl.enable_anti_aliasing("ssaa")
            pl.add_mesh(msh, color="#9aa7b4", smooth_shading=False, specular=0.2)
            pl.add_mesh(msh.extract_feature_edges(35), color="#2c3e50", line_width=1)
            pl.camera.focal_point = c
            pl.camera.position = c + np.array([0.9, 0.55, 1.25]) * r * 3
            pl.camera.up = (0, 1, 0)
            pl.enable_parallel_projection()
            pl.camera.parallel_scale = r * 0.62
            im = Image.fromarray(pl.screenshot(return_img=True))
            pl.close()
            dr = ImageDraw.Draw(im)
            dr.text((10, 8), title, fill=(20, 20, 20), font=ImageFont.truetype(F, 17))
            dr.text((10, H - 26), f"{b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm (X x Y x Z)", fill=(60, 60, 60), font=ImageFont.truetype(F, 15))
            ims.append(im)
        out = Image.new("RGB", (W * len(ims), H + 40), "white")
        for i, im in enumerate(ims):
            out.paste(im, (i * W, 40))
        ImageDraw.Draw(out).text((10, 8), f"{ref}: render, not a photo", fill=(10, 10, 10), font=ImageFont.truetype(F, 20))
        out.save(LIB / ref / "render.png")
        print("rendered", ref, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--regenerate", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="*", help="part numbers to regenerate or render (default all)")
    a = ap.parse_args()
    rc = 0
    if a.regenerate:
        regenerate(a.only)
    if a.check:
        rc = check()
    if a.render:
        render()
    return rc


if __name__ == "__main__":
    sys.exit(main())
