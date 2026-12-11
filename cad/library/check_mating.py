#!/usr/bin/env python3
"""Mating-surface census: does the reconstruction have every bore, boss, hole and knife edge the maker's file has?

    python cad/library/check_mating.py kurt-j-lesker/C6-0450 kurt-j-lesker/QF40-150-6X --json /tmp/mating.json

check_fidelity.py compares boxes and section outlines, which miss what lies inside a section: a bolt hole's size,
a bolt circle, a knife edge, a tube bore. This script lists the functional surfaces of the cached vendor file in the
part frame (part.yaml `to_part_frame`, built with the entry's `build_kwargs`):

  * every cylindrical face of radius 1 mm or more, as (radius, axis line): bores, bosses, flange and tube ODs,
    through and tapped holes, pins;
  * every circular edge between two conical faces: a CF knife edge's tip, and the like,

and matches each one against the reconstruction's: same axis direction, radius within max(0.05 mm, 1 %), axis
(or circle center) within max(0.1 mm, 1 % of the radius). Chamfers, fillets and threads are cones, tori and
helices, so they are not counted. A vendor feature with no counterpart is listed with the nearest candidate's
radius and axis offsets. Reported, not gated: makers' files carry details a reconstruction leaves out (wing nuts,
pins, fittings) and simplify others, so each unmatched feature is read by hand. Vendor files are only read.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import libcad as L  # noqa: E402

R_MIN = 1.0      # mm: smaller cylinders are fillets, thread roots and pins
TOL_R = 0.01     # fraction of the radius (or 0.05 mm, whichever is larger)


def features(shape):
    """(cylinders [(r, point on axis nearest the origin, unit direction)], knife tips [(r, center)])."""
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    cyl, tips = {}, {}
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder()
        r = c.Radius()
        if r < R_MIN:
            continue
        a = c.Axis()
        p, d = a.Location(), a.Direction()
        dd = (d.X(), d.Y(), d.Z())
        k = max(range(3), key=lambda i: abs(dd[i]))
        dd = tuple(x if dd[k] > 0 else -x for x in dd)
        t = p.X() * dd[0] + p.Y() * dd[1] + p.Z() * dd[2]
        q = (p.X() - t * dd[0], p.Y() - t * dd[1], p.Z() - t * dd[2])
        cyl[(round(r, 2), tuple(round(x, 1) for x in q), tuple(round(x, 2) for x in dd))] = (r, q, dd)
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    for i in range(1, m.Extent() + 1):
        e = cq.Edge(TopoDS.Edge_s(m.FindKey(i)))
        if e.geomType() != "CIRCLE":
            continue
        kinds = [BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType() for f in m.FindFromIndex(i)]
        if len(kinds) == 2 and all(k == GeomAbs_Cone for k in kinds):
            c = e._geomAdaptor().Circle()
            p = c.Location()
            tips[(round(c.Radius(), 2), round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1))] = (c.Radius(), (p.X(), p.Y(), p.Z()))
    return list(cyl.values()), list(tips.values())


def unmatched(vend, drawn) -> list[dict]:
    (vc, vt), (dc, dt) = vend, drawn
    out = []
    for r, q, d in vc:
        best = None
        for r2, q2, d2 in dc:
            if max(abs(d[i] - d2[i]) for i in range(3)) > 0.02:
                continue
            off = math.dist(q, q2)
            if best is None or abs(r2 - r) + off < best[0]:
                best = (abs(r2 - r) + off, r2 - r, off)
        if best is None or abs(best[1]) > max(0.05, TOL_R * r) or best[2] > max(0.1, TOL_R * r):
            out.append(dict(kind="cylinder", r=round(r, 3), axis_point=[round(x, 2) for x in q], axis=[round(x, 2) for x in d],
                            nearest=None if best is None else dict(dr=round(best[1], 3), axis_offset=round(best[2], 3))))
    for r, p in vt:
        best = None
        for r2, p2 in dt:
            off = math.dist(p, p2)
            if best is None or abs(r2 - r) + off < best[0]:
                best = (abs(r2 - r) + off, r2 - r, off)
        if best is None or abs(best[1]) > max(0.05, TOL_R * r) or best[2] > max(0.1, TOL_R * r):
            out.append(dict(kind="knife tip", r=round(r, 3), center=[round(x, 2) for x in p],
                            nearest=None if best is None else dict(dr=round(best[1], 3), center_offset=round(best[2], 3))))
    return out


def census(ref: str) -> dict:
    import cadquery as cq
    mod = L.load_module(ref)
    d = Path(mod.__file__).resolve().parent
    meta = L.info(d)
    files = (meta.get("vendor_cad") or {}).get("files") or []
    kw = (files[0].get("build_kwargs") if files and isinstance(files[0], dict) else None) or {}
    v = L.vendor_shape(d)
    if v is None:
        return dict(ref=ref, status="not compared (no vendor CAD cached)")
    vs = cq.Compound.makeCompound([x for x in v.vals() if isinstance(x, cq.Shape)])
    w = mod.build("drawing", **kw)
    w = w[0] if isinstance(w, tuple) else w
    ds = cq.Compound.makeCompound([x for x in w.vals() if isinstance(x, cq.Shape)])
    fv, fd = features(vs), features(ds)
    un = unmatched(fv, fd)
    n = len(fv[0]) + len(fv[1])
    return dict(ref=ref, status="compared", vendor_features=n, cylinders=len(fv[0]), knife_tips=len(fv[1]),
                matched=n - len(un), unmatched=un)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="+", help="library refs (vendor/part)")
    ap.add_argument("--json", type=Path, help="write every row, with the unmatched features, here")
    a = ap.parse_args()
    rows = []
    for ref in a.refs:
        try:
            rows.append(census(ref))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(ref=ref, status=f"error: {type(e).__name__}: {e}"[:160]))
        r = rows[-1]
        print(f"{ref:<36} " + (f"{r['matched']}/{r['vendor_features']} matched" if "matched" in r else r["status"]), flush=True)
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
