#!/usr/bin/env python3
"""Issue 48's fidelity targets, applied by hand to one part at a time (issue 50: SS-400-3; issue 59: MKS 0248D-10000SV)
until issue 48's PR and its scripts merge.

    /tmp/cadvenv/bin/python scripts/traceparts/tight_gates.py swagelok/SS-400-3 [--json out.json] [--kw '{}']

Targets (issue 50's list of issue 48's gates): mating features within 0.025 mm in radius and 0.05 mm in position;
every bounding-box length within 0.1 mm (or 0.1 %, whichever is larger); surface deviation max 0.1 mm on mating
faces; volume within 0.5 %. This script only measures and prints differences (never the maker's sizes), reads the
vendor file from the gitignored cache through libcad, and writes nothing but the optional JSON of differences.

  * Box: the exact lengths of both shapes' boxes in the part frame, and how far each box face moved.
  * Volume: the sum of the solids' volumes.
  * Mating features: every cylinder of radius 1 mm or more in the vendor file (cad/library/check_mating.py's census),
    matched to ours with the same axis direction (within 0.1 deg): the radius and axis-line differences.
  * Surface: points sampled on the vendor's faces (area-uniform, 0.1 mm apart, plus every mesh node), and the
    distance from each to our surface (both meshed with 0.004 mm deflection, so a distance is good to about
    0.01 mm; trimesh closest point). Max and RMS for all faces and for the mating faces this part names in MATING.

MATING names each part's mating faces in the part frame (selectors on the vendor's faces). Add a part there before
running it.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "library"))
import libcad as L  # noqa: E402

GATES = dict(mating_r_mm=0.025, mating_pos_mm=0.05, box_mm=0.1, box_pct=0.1, surf_mating_mm=0.1, vol_pct=0.5)


def _port_axes_swagelok_tee():
    return [(-1, 0, 0), (1, 0, 0), (0, 0, 1)]


# Mating faces per part: a list of (name, test(face_kind, params, center)) on the vendor's faces in the part frame.
def _swagelok_tee_mating(kind, prm, c):
    """Union tee SS-400-3: the tube sockets (tube OD bore) and tube stops, the nut flats and the body flats."""
    if kind == "cylinder" and abs(prm["r"] - 3.175) < 0.2:
        return "tube socket"
    if kind == "plane":
        n = prm["n"]
        # tube stop: annular plane normal to a port axis, 11.68 mm from the center, inside r 3.3
        for ax in _port_axes_swagelok_tee():
            if abs(abs(sum(a * b for a, b in zip(n, ax))) - 1) < 1e-6:
                d = sum(a * b for a, b in zip(c, ax))
                if abs(d - 11.684) < 0.3 and prm["rmax"] < 3.4:
                    return "tube stop"
                # nut flats are not normal to the axis; the nut back face is
                if abs(d - 26.924) < 0.05:
                    return "nut back face"
        # body flats: planes normal to Y at |y| = 6.35
        if abs(abs(n[1]) - 1) < 1e-6 and abs(abs(c[1]) - 6.35) < 0.05:
            return "body flat"
        # nut hex flats: planes parallel to a port axis, at the across-flats half distance from it
        for ax in _port_axes_swagelok_tee():
            if abs(sum(a * b for a, b in zip(n, ax))) < 1e-6:
                along = sum(a * b for a, b in zip(c, ax))
                if 14.2 < along < 26.95:
                    radial = [ci - along * ai for ci, ai in zip(c, ax)]
                    if 6.9 < math.sqrt(sum(x * x for x in radial)) < 7.4:
                        return "nut flat"
    return None


def _mks_248_mating(kind, prm, c):
    """MKS 248 valve (issue 59): the mounting face and its two 10-24 holes, and each port's tube socket and stop."""
    if kind == "cylinder" and abs(prm["r"] - 3.175) < 0.2:
        return "tube socket"
    if kind == "cylinder" and abs(prm["r"] - 2.413) < 0.3 and abs(abs(c[1]) - 12.7) < 2.0 and c[2] < 8.0:
        return "mounting hole"
    if kind == "plane":
        n = prm["n"]
        if abs(abs(n[2]) - 1) < 1e-6 and abs(c[2]) < 0.01:
            return "mounting face"
        if abs(abs(n[0]) - 1) < 1e-6 and abs(abs(c[0]) - 28.397) < 0.3 and prm["rmax"] < 3.4:
            return "tube stop"
    return None


MATING = {"swagelok/SS-400-3": _swagelok_tee_mating, "mks-instruments/0248D-10000SV": _mks_248_mating}


def _swagelok_tee_fill():
    """Each port's joint zone, stop to nut back face, between the tube OD and the nut's thread major radius: the
    ferrules, thread flanks and nut cavity ours draws and a simplified file fills. Added to both shapes before the
    envelope volume is compared."""
    import cadquery as cq
    out = []
    for ax in _port_axes_swagelok_tee():
        base = cq.Vector(*[11.684 * a for a in ax])
        d = cq.Vector(*ax)
        out.append(cq.Solid.makeCylinder(5.6, 15.24, base, d).cut(cq.Solid.makeCylinder(3.175, 15.24, base, d)))
    return out


FILL = {"swagelok/SS-400-3": _swagelok_tee_fill}


def _filled_volume(s, fill):
    import cadquery as cq
    shape = cq.Compound.makeCompound(list(s.Solids()))
    for f in fill:
        shape = shape.fuse(f)
    return sum(abs(x.Volume()) for x in shape.Solids())


def _load(ref, kw_override=None):
    import cadquery as cq
    mod = L.load_module(ref)
    d = Path(mod.__file__).resolve().parent
    meta = L.info(d)
    files = (meta.get("vendor_cad") or {}).get("files") or []
    kw = (files[0].get("build_kwargs") if files and isinstance(files[0], dict) else None) or {}
    if kw_override is not None:
        kw = kw_override
    v = L.vendor_shape(d)
    if v is None:
        raise SystemExit(f"{ref}: no vendor file cached")
    vs = cq.Compound.makeCompound([x for x in v.vals() if isinstance(x, cq.Shape)])
    w = mod.build("drawing", **kw)
    w = w[0] if isinstance(w, tuple) else w
    ds = cq.Compound.makeCompound([x for x in w.vals() if isinstance(x, cq.Shape)])
    return vs, ds


def _box(s):
    b = s.BoundingBox()
    return [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]


def _vol(s):
    return sum(abs(x.Volume()) for x in s.Solids())


def _mesh(shape, defl):
    """(vertices, triangles, face index per triangle, faces) of a shape meshed face by face."""
    import numpy as np
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopAbs import TopAbs_REVERSED
    BRepMesh_IncrementalMesh(shape.wrapped, defl, False, 0.1, True)
    V, T, FI, faces = [], [], [], list(shape.Faces())
    off = 0
    for i, f in enumerate(faces):
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if tri is None:
            continue
        tr = loc.Transformation()
        pts = [tri.Node(k).Transformed(tr) for k in range(1, tri.NbNodes() + 1)]
        V += [(p.X(), p.Y(), p.Z()) for p in pts]
        rev = f.wrapped.Orientation() == TopAbs_REVERSED
        for k in range(1, tri.NbTriangles() + 1):
            a, b, c = tri.Triangle(k).Get()
            T.append((off + a - 1, off + c - 1, off + b - 1) if rev else (off + a - 1, off + b - 1, off + c - 1))
            FI.append(i)
        off += len(pts)
    return np.array(V), np.array(T), np.array(FI), faces


def _face_info(f):
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
    a = BRepAdaptor_Surface(f.wrapped)
    c = f.Center()
    c = (c.x, c.y, c.z)
    if a.GetType() == GeomAbs_Cylinder:
        return "cylinder", {"r": a.Cylinder().Radius()}, c
    if a.GetType() == GeomAbs_Plane:
        n = a.Plane().Axis().Direction()
        bb = f.BoundingBox()
        # largest distance of the face's box corners from the center, as a rough outer radius
        rmax = max(math.dist(c, (x, y, z)) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax))
        return "plane", {"n": (n.X(), n.Y(), n.Z()), "rmax": rmax / math.sqrt(2)}, c
    return "other", {}, c


def surface(vs, ds, mating_fn, spacing=0.1, defl=0.004, seed=0, near_edge=0.6):
    import numpy as np
    import trimesh
    Vd, Td, _, _ = _mesh(ds, defl)
    ours = trimesh.Trimesh(Vd, Td, process=False)
    Vv, Tv, FIv, faces = _mesh(vs, defl)
    roles = [mating_fn(*_face_info(f)) if mating_fn else None for f in faces]
    tri = Vv[Tv]
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    rng = np.random.default_rng(seed)
    n = int(area.sum() / spacing ** 2)
    pick = rng.choice(len(area), size=n, p=area / area.sum())
    u, v = rng.random(n), rng.random(n)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    t = tri[pick]
    pts = t[:, 0] + u[:, None] * (t[:, 1] - t[:, 0]) + v[:, None] * (t[:, 2] - t[:, 0])
    pts = np.vstack([pts, Vv])                                   # every mesh node too
    fid = np.concatenate([FIv[pick], np.full(len(Vv), -1)])
    dist = np.concatenate([trimesh.proximity.closest_point(ours, pts[i:i + 4000])[1]
                           for i in range(0, len(pts), 4000)])        # chunks: trimesh caps candidates per call
    edist = _edge_distance(faces, pts)
    away = edist > near_edge
    out = {"n_points": int(len(pts)), "near_edge_mm": near_edge,
           "all": {"max": float(dist.max()), "rms": float(np.sqrt((dist ** 2).mean()))}}
    by_role = {}
    for i, role in enumerate(roles):
        if role:
            by_role.setdefault(role, []).append(i)
    mating_mask = np.zeros(len(pts), bool)
    for role, ids in by_role.items():
        m = np.isin(fid, ids)
        mating_mask |= m
        if m.any():
            out[role] = _stats(dist, m, away)
            out[role]["faces"] = len(ids)
    if mating_mask.any():
        out["mating"] = _stats(dist, mating_mask, away)
    return out


def _stats(dist, m, away):
    """Max and RMS over the masked points, and the same away from the vendor face edges (edge breaks: chamfers
    and fillets a simplified file leaves sharp), with the point count each."""
    import numpy as np
    out = {"max": float(dist[m].max()), "rms": float(np.sqrt((dist[m] ** 2).mean())), "n": int(m.sum())}
    k = m & away
    if k.any():
        out.update(max_away=float(dist[k].max()), rms_away=float(np.sqrt((dist[k] ** 2).mean())), n_away=int(k.sum()))
    return out


def _edge_distance(faces, pts, step=0.05):
    """Distance from each point to the nearest edge of any vendor face (edges sampled every `step` mm)."""
    import numpy as np
    from scipy.spatial import cKDTree
    ep, seen = [], set()
    for f in faces:
        for e in f.Edges():
            h = e.hashCode() if hasattr(e, "hashCode") else id(e)
            if h in seen:
                continue
            seen.add(h)
            n = max(2, int(e.Length() / step) + 1)
            ep += [tuple(e.positionAt(i / (n - 1))) for i in range(n)]
    d, _ = cKDTree(np.array(ep)).query(pts)
    return d


R_MIN = 1.0      # mm: smaller cylinders are fillets, thread roots and pins


# check_mating.features() as it stood when the tight_gates records were made (issues 50 and 59); issue 48's rewrite
# (PR 57) replaced it with fidelity_gates.census(), so it is kept here to reproduce those records
def _features(shape):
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




def mating_features(vs, ds):
    fv, fd = _features(vs), _features(ds)
    rows = []
    for r, q, u in fv[0]:
        best = None
        for r2, q2, u2 in fd[0]:
            dot = abs(sum(a * b for a, b in zip(u, u2)))
            if dot < math.cos(math.radians(0.1)):
                continue
            w = [a - b for a, b in zip(q2, q)]
            along = sum(a * b for a, b in zip(w, u))
            off = math.sqrt(max(0.0, sum(x * x for x in w) - along * along))
            score = abs(r2 - r) + off
            if best is None or score < best[0]:
                best = (score, r2 - r, off)
        rows.append({"r_vendor_class": round(r, 1), "axis": [round(x, 3) for x in u],
                     "dr": None if best is None else round(best[1], 4), "axis_offset": None if best is None else round(best[2], 4)})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--spacing", type=float, default=0.1)
    ap.add_argument("--kw", type=json.loads, help="build kwargs instead of part.yaml's build_kwargs, as JSON "
                    "('{}': the default, e.g. the catalog variant)")
    a = ap.parse_args()
    vs, ds = _load(a.ref, a.kw)
    bv, bd = _box(vs), _box(ds)
    lv = [bv[1] - bv[0], bv[3] - bv[2], bv[5] - bv[4]]
    ld = [bd[1] - bd[0], bd[3] - bd[2], bd[5] - bd[4]]
    dlen = [d - v for d, v in zip(ld, lv)]
    dface = [d - v for d, v in zip(bd, bv)]
    box_ok = all(abs(x) <= max(GATES["box_mm"], GATES["box_pct"] / 100 * l) for x, l in zip(dlen, lv)) and \
        all(abs(x) <= max(GATES["box_mm"], GATES["box_pct"] / 100 * max(lv)) for x in dface)
    vv, vd = _vol(vs), _vol(ds)
    dvol = 100.0 * (vd - vv) / vv
    env = None
    if a.ref in FILL:
        fill = FILL[a.ref]()
        ev, ed = _filled_volume(vs, fill), _filled_volume(ds, fill)
        env = {"diff_pct": round(100.0 * (ed - ev) / ev, 3), "pass": abs(100.0 * (ed - ev) / ev) <= GATES["vol_pct"],
               "how": "both shapes with each port's joint zone filled (FILL), so internal detail drops out"}
    feats = mating_features(vs, ds)
    surf = surface(vs, ds, MATING.get(a.ref), spacing=a.spacing)
    res = {"ref": a.ref, "gates": GATES, "build_kwargs": a.kw,
           "box": {"dlen_mm": [round(x, 4) for x in dlen], "dface_mm": [round(x, 4) for x in dface], "pass": box_ok},
           "volume": {"diff_pct": round(dvol, 3), "pass": abs(dvol) <= GATES["vol_pct"], "envelope": env},
           "mating_features": feats,
           "surface": surf}
    worst = max((abs(f["dr"]) for f in feats if f["dr"] is not None), default=None)
    res["mating_worst_dr_mm"] = worst
    print(json.dumps(res, indent=1))
    if a.json:
        a.json.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
