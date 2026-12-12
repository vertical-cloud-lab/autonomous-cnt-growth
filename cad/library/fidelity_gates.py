"""Shared gates and measurements for check_fidelity.py and check_mating.py (issue 48: hundredths of a millimeter).

Every gate is absolute first (percent only where noted), and these are the defaults of both scripts:

  mating features   bores, holes, bolt circles, flange and tube ODs and IDs, knife-edge tips and their cone angles,
                    groove walls, port axes and the part's mating faces (planes on its DATUMS):
                    diameter within 0.025 mm (0.0125 mm in radius), axis or center within 0.05 mm, plane within
                    0.05 mm, axis direction and cone angle within 0.1 deg;
  envelope          every bounding-box length, and each face of the box, within 0.1 mm or 0.1 %, whichever is larger;
  surface           the vendor's faces sampled densely (area-uniform points plus every mesh node), the distance from
                    each point to our surface: max within 0.1 mm on mating faces and 0.25 mm elsewhere, RMS reported;
  volume            within 0.5 %.

A part.yaml `fidelity.exceptions` list exempts what is honestly cosmetic (lettering, knurls, thread helices) or where the
vendor file contradicts its own drawing, one entry per reason:

    fidelity:
      exceptions:
        - gates: [surface]                 # any of mating, surface, envelope, volume
          region: [x0, x1, y0, y1, z0, z1] # optional box in the part frame (mm); omitted = the whole part
          face_types: [bspline]            # optional (surface): plane cylinder cone sphere torus bspline revolution ...
          near_edges: 0.55                 # optional (surface): only points within this many mm of a vendor face edge
          kinds: [cylinder]                # optional (mating): cylinder, knife, plane
          d_range: [6.0, 7.0]              # optional (mating): the vendor feature's diameter (mm)
          axes: [z]                        # optional (envelope): which box lengths
          what: thread helices on the stem
          kind: cosmetic                   # cosmetic | file vs drawing | file detail
          reason: the file draws the thread form; ours draws the major diameter

and `fidelity.mating_faces` (same selectors: region, face_types) adds faces to the 0.1 mm surface gate, for a mating
face the census does not find by itself (a KF taper, a clamp's bearing flank).

Units mm. Vendor files are only read: nothing here writes geometry, and the reports carry differences, never the maker's
sizes.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

GATES = dict(
    mating_d_mm=0.025,       # diameter (radius 0.0125)
    mating_pos_mm=0.05,      # axis line, circle center, mating plane
    mating_axis_deg=0.1,     # axis direction, normal, knife-edge cone angle
    env_mm=0.1, env_pct=0.1,  # box lengths and faces: max(mm, pct of that length)
    surf_mating_mm=0.1, surf_other_mm=0.25,
    vol_pct=0.5,
)
R_MIN = 1.0          # mm: smaller cylinders are fillets, thread roots and pins (as before)
R_TOL = 1e-4         # mm: a radius this far under R_MIN still counts (a 2.0 mm hole built at r 0.99995)
PLANE_MIN_AREA = 0.5  # mm2: smaller planar faces are not mating faces
DATUM_NEAR = 0.5     # mm: a vendor plane this close to a datum plane is that datum's mating face
LIN_DEFL = 0.004     # mm: mesh deflection for the surface check (both shapes); adds at most 2x this to a distance
SPACING = (0.1, 0.6)  # mm: sample spacing, from dense on small parts to this on the largest
TARGET_SAMPLES = 400_000

FACE_TYPES = ("plane", "cylinder", "cone", "sphere", "torus", "bezier", "bspline", "revolution", "extrusion",
              "offset", "other")


# ------------------------------------------------------------------------------------------------ shapes
def shapes_of(wp) -> list:
    """The shapes to compare: solids (or the shells of a surface file), without unbounded construction geometry."""
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)] if hasattr(wp, "vals") else [wp]
    solids = [s for sh in shapes for s in sh.Solids()]

    def size(xs):
        if not xs:
            return 0.0
        b = cq.Compound.makeCompound(xs).BoundingBox()
        return max(b.xlen, b.ylen, b.zlen)
    finite = [sh for sh in shapes if size([sh]) < 1e5]
    if solids and finite and size(solids) < 0.2 * size(finite):     # a surface file with one stray small solid
        keep = finite
    else:
        keep = solids or finite or shapes
    return [s for s in keep if size([s]) < 1e5] or keep


def compound(wp):
    import cadquery as cq
    return cq.Compound.makeCompound(shapes_of(wp))


def exact_box(shape) -> tuple:
    """(xmin, xmax, ymin, ymax, zmin, zmax) from the exact geometry (no tolerance, no triangulation)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, b, False, False)
    x0, y0, z0, x1, y1, z1 = b.Get()
    return (x0, x1, y0, y1, z0, z1)


def volume(wp) -> float:
    shapes = shapes_of(wp)
    solids = [s for sh in shapes for s in sh.Solids()]
    if not solids:
        return float("nan")
    return float(sum(abs(s.Volume()) for s in solids))


# ------------------------------------------------------------------------------------------------ exceptions
def _in_box(p, box) -> bool:
    return box is None or all(box[2 * i] - 1e-9 <= p[i] <= box[2 * i + 1] + 1e-9 for i in range(3))


def exceptions(meta: dict) -> list[dict]:
    fid = meta.get("fidelity") if isinstance(meta.get("fidelity"), dict) else {}
    out = []
    for e in fid.get("exceptions") or []:
        if not isinstance(e, dict):
            continue
        g = e.get("gates") or e.get("gate") or []
        e = dict(e, gates=[g] if isinstance(g, str) else list(g))
        out.append(e)
    return out


def mating_selectors(meta: dict) -> list[dict]:
    fid = meta.get("fidelity") if isinstance(meta.get("fidelity"), dict) else {}
    return [e for e in fid.get("mating_faces") or [] if isinstance(e, dict)]


def _regions(e):
    r = e.get("region")
    rs = e.get("regions")
    if rs:
        return [list(map(float, x)) for x in rs]
    return [list(map(float, r))] if r else [None]


def feature_excepted(exc: list[dict], kind: str, d: float, center) -> dict | None:
    for e in exc:
        if "mating" not in e["gates"]:
            continue
        if e.get("kinds") and kind not in e["kinds"]:
            continue
        dr = e.get("d_range")
        if dr and not (float(dr[0]) - 1e-9 <= d <= float(dr[1]) + 1e-9):
            continue
        if any(_in_box(center, b) for b in _regions(e)):
            return e
    return None


def gate_excepted(exc: list[dict], gate: str, axis: str | None = None) -> dict | None:
    """The first entry that covers a whole-part gate (envelope, volume); its region and face types, if any, only
    scope the surface and mating gates of the same entry. `axes` limits an envelope entry to those box lengths."""
    for e in exc:
        if gate in e["gates"]:
            if axis and e.get("axes") and axis not in e["axes"]:
                continue
            return e
    return None


def surface_mask(exc_or_sel: list[dict], pts: np.ndarray, ftype: np.ndarray, gate: str | None = "surface",
                 edge_dist: np.ndarray | None = None) -> tuple:
    """Boolean mask of sample points covered by any entry (with gate `gate`, or every entry when gate is None), and
    the entries that covered at least one point. `near_edges: x` (mm) limits an entry to points within x of one of the
    vendor's face edges (an edge break: a chamfer or round one file draws and the other doesn't)."""
    m = np.zeros(len(pts), dtype=bool)
    used = []
    for e in exc_or_sel:
        if gate is not None and gate not in e.get("gates", []):
            continue
        sel = np.ones(len(pts), dtype=bool)
        if e.get("near_edges") is not None:
            if edge_dist is None:
                continue
            sel &= edge_dist <= float(e["near_edges"]) + 1e-9
        if e.get("face_types"):
            sel &= np.isin(ftype, [FACE_TYPES.index(t) if t in FACE_TYPES else -1 for t in e["face_types"]])
        regs = _regions(e)
        if regs != [None]:
            inr = np.zeros(len(pts), dtype=bool)
            for b in regs:
                inr |= ((pts[:, 0] >= b[0]) & (pts[:, 0] <= b[1]) & (pts[:, 1] >= b[2]) & (pts[:, 1] <= b[3])
                        & (pts[:, 2] >= b[4]) & (pts[:, 2] <= b[5]))
            sel &= inr
        if sel.any():
            used.append(e)
        m |= sel
    return m, used


# ------------------------------------------------------------------------------------------------ feature census
def _ftype(s) -> int:
    from OCP.GeomAbs import (GeomAbs_BezierSurface, GeomAbs_BSplineSurface, GeomAbs_Cone, GeomAbs_Cylinder,
                             GeomAbs_OffsetSurface, GeomAbs_Plane, GeomAbs_Sphere, GeomAbs_SurfaceOfExtrusion,
                             GeomAbs_SurfaceOfRevolution, GeomAbs_Torus)
    t = s.GetType()
    table = {GeomAbs_Plane: 0, GeomAbs_Cylinder: 1, GeomAbs_Cone: 2, GeomAbs_Sphere: 3, GeomAbs_Torus: 4,
             GeomAbs_BezierSurface: 5, GeomAbs_BSplineSurface: 6, GeomAbs_SurfaceOfRevolution: 7,
             GeomAbs_SurfaceOfExtrusion: 8, GeomAbs_OffsetSurface: 9}
    return table.get(t, 10)


def _canon(d):
    k = max(range(3), key=lambda i: abs(d[i]))
    return tuple(x if d[k] > 0 else -x for x in d)


def _angle_deg(a, b) -> float:
    c = abs(sum(x * y for x, y in zip(a, b)))
    return math.degrees(math.acos(min(1.0, c)))


def _face_center(f):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.Add_s(f, b, False)
    x0, y0, z0, x1, y1, z1 = b.Get()
    return ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def _area(f) -> float:
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(f, g)
    return abs(g.Mass())


def datum_planes(datums) -> list[tuple]:
    """(name, point, unit normal) for every datum with an origin and a normal (or axis)."""
    out = []
    for name, d in (datums or {}).items():
        if not isinstance(d, dict):
            continue
        n = d.get("normal") or d.get("axis")
        o = d.get("origin")
        if not (isinstance(n, (list, tuple)) and len(n) == 3 and isinstance(o, (list, tuple)) and len(o) == 3):
            continue
        try:
            n = np.array([float(x) for x in n])
            o = np.array([float(x) for x in o])
        except (TypeError, ValueError):
            continue
        if np.linalg.norm(n) < 1e-9:
            continue
        out.append((name, o, n / np.linalg.norm(n)))
    return out


def census(shape, datums=None) -> dict:
    """Mating features of a shape (a cq.Shape), in its own coordinates.

    cylinders  every cylindrical face of radius R_MIN or more: d (diameter), q (point on the axis nearest the origin),
               u (unit axis), c (center of the face's box), face ids; split faces of one cylinder are merged;
    knives     every circular edge between two conical faces: d, center, u (circle axis), the two cones' half angles;
    planes     planar faces (PLANE_MIN_AREA or more) lying within DATUM_NEAR of a datum plane, with normal parallel:
               n, offset (n . point), c, area, the datum's name.
    Face ids index shape.Faces() as TopExp lists them, the same order mesh_faces() uses.
    """
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cone
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp, TopExp_Explorer
    from OCP.TopoDS import TopoDS
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape, TopTools_IndexedMapOfShape

    fmap = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape.wrapped, TopAbs_FACE, fmap)
    cyl: dict = {}
    planes = []
    dps = datum_planes(datums)
    for i in range(1, fmap.Extent() + 1):
        f = TopoDS.Face_s(fmap.FindKey(i))
        s = BRepAdaptor_Surface(f)
        t = _ftype(s)
        if t == 1:
            c = s.Cylinder()
            r = c.Radius()
            if r < R_MIN - R_TOL:
                continue
            a = c.Axis()
            p, d = a.Location(), a.Direction()
            u = _canon((d.X(), d.Y(), d.Z()))
            tq = p.X() * u[0] + p.Y() * u[1] + p.Z() * u[2]
            q = (p.X() - tq * u[0], p.Y() - tq * u[1], p.Z() - tq * u[2])
            key = (round(r, 3), tuple(round(x, 2) for x in q), tuple(round(x, 4) for x in u))
            fc = _face_center(f)
            if key in cyl:
                cyl[key]["faces"].append(i - 1)
                cyl[key]["area"] += _area(f)
            else:
                cyl[key] = dict(d=2 * r, q=q, u=u, c=fc, faces=[i - 1], area=_area(f))
        elif t == 0 and dps:
            pl = s.Plane()
            ax = pl.Axis()
            n = np.array(_canon((ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z())))
            loc = np.array([ax.Location().X(), ax.Location().Y(), ax.Location().Z()])
            for name, o, dn in dps:
                if _angle_deg(n, dn) > 1.0:
                    continue
                if abs(float(np.dot(n, loc - o))) <= DATUM_NEAR:
                    ar = _area(f)
                    if ar >= PLANE_MIN_AREA:
                        planes.append(dict(n=tuple(n), off=float(np.dot(n, loc)), c=_face_center(f), area=ar,
                                           datum=name, faces=[i - 1]))
                    break
    knives = []
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    seen = set()
    for i in range(1, m.Extent() + 1):
        e = cq.Edge(TopoDS.Edge_s(m.FindKey(i)))
        if e.geomType() != "CIRCLE":
            continue
        faces = [TopoDS.Face_s(x) for x in m.FindFromIndex(i)]
        surfs = [BRepAdaptor_Surface(x) for x in faces]
        if len(surfs) != 2 or not all(x.GetType() == GeomAbs_Cone for x in surfs):
            continue
        # the same edge listed for each solid of a compound: one feature
        circ = e._geomAdaptor().Circle()
        p = circ.Location()
        ax = circ.Axis().Direction()
        key = (round(circ.Radius(), 3), round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2))
        if key in seen:
            continue
        seen.add(key)
        # half angles unsigned before sorting: OCC's sign follows how each cone is oriented, so sorting signed values
        # could pair one file's 20 deg flank with the other's 50 deg one
        angles = sorted(abs(math.degrees(x.Cone().SemiAngle())) for x in surfs)
        ids = [fmap.FindIndex(x) - 1 for x in faces]
        knives.append(dict(d=2 * circ.Radius(), center=(p.X(), p.Y(), p.Z()), u=_canon((ax.X(), ax.Y(), ax.Z())),
                           angles=angles, faces=ids))
    return dict(cylinders=list(cyl.values()), knives=knives, planes=planes, n_faces=fmap.Extent())


def _line_offset(qv, uv, c, qd, ud) -> float:
    """Distance from the vendor axis point at the feature (the foot of c on the vendor axis) to our axis line."""
    qv, uv, c, qd, ud = map(np.asarray, (qv, uv, c, qd, ud))
    p = qv + np.dot(c - qv, uv) * uv
    w = p - qd
    return float(np.linalg.norm(w - np.dot(w, ud) * ud))


def match(vc: dict, dc: dict, gates: dict = GATES, exc: list | None = None) -> list[dict]:
    """Match every vendor mating feature to the reconstruction's. One row per vendor feature: kind, size, the best
    counterpart's differences (dd = diameter, pos = axis/center/plane offset, ang = direction or cone angle), ok,
    and the exception that covers it (if it misses)."""
    td, tp, ta = gates["mating_d_mm"], gates["mating_pos_mm"], gates["mating_axis_deg"]
    exc = exc or []
    rows = []
    for f in vc["cylinders"]:
        best = None
        for g in dc["cylinders"]:
            ang = _angle_deg(f["u"], g["u"])
            if ang > 5.0:
                continue
            dd = g["d"] - f["d"]
            pos = _line_offset(f["q"], f["u"], f["c"], g["q"], g["u"])
            score = abs(dd) / td + pos / tp + ang / ta
            if best is None or score < best[0]:
                best = (score, dd, pos, ang)
        row = dict(kind="cylinder", d=round(f["d"], 4), c=[round(x, 3) for x in f["c"]], u=[round(x, 4) for x in f["u"]],
                   faces=f["faces"], area=round(f["area"], 2))
        if best is None:
            row.update(dd=None, pos=None, ang=None, ok=False)
        else:
            row.update(dd=round(best[1], 4), pos=round(best[2], 4), ang=round(best[3], 4),
                       ok=abs(best[1]) <= td + 1e-9 and best[2] <= tp + 1e-9 and best[3] <= ta + 1e-9)
        rows.append(row)
    for f in vc["knives"]:
        best = None
        for g in dc["knives"]:
            ang = max([_angle_deg(f["u"], g["u"])] + [abs(a - b) for a, b in zip(f["angles"], g["angles"])])
            dd = g["d"] - f["d"]
            pos = math.dist(f["center"], g["center"])
            score = abs(dd) / td + pos / tp + ang / ta
            if best is None or score < best[0]:
                best = (score, dd, pos, ang)
        row = dict(kind="knife", d=round(f["d"], 4), c=[round(x, 3) for x in f["center"]], u=[round(x, 4) for x in f["u"]],
                   angles=[round(a, 3) for a in f["angles"]], faces=f["faces"])
        if best is None:
            row.update(dd=None, pos=None, ang=None, ok=False)
        else:
            row.update(dd=round(best[1], 4), pos=round(best[2], 4), ang=round(best[3], 4),
                       ok=abs(best[1]) <= td + 1e-9 and best[2] <= tp + 1e-9 and best[3] <= ta + 1e-9)
        rows.append(row)
    for f in vc["planes"]:
        best = None
        for g in dc.get("all_planes", []):
            ang = _angle_deg(f["n"], g["n"])
            if ang > 5.0:
                continue
            pos = abs(g["off"] * (1 if np.dot(f["n"], g["n"]) > 0 else -1) - f["off"])
            # the faces must overlap in the plane: our face's box reaches the vendor face's center
            lo, hi = g["box"][0::2], g["box"][1::2]
            reach = all(lo[i] - 1.0 <= f["c"][i] <= hi[i] + 1.0 for i in range(3) if abs(f["n"][i]) < 0.9)
            if not reach:
                continue
            score = pos / tp + ang / ta
            if best is None or score < best[0]:
                best = (score, pos, ang)
        row = dict(kind="plane", d=None, c=[round(x, 3) for x in f["c"]], u=[round(x, 4) for x in f["n"]],
                   datum=f["datum"], faces=f["faces"], area=round(f["area"], 2))
        if best is None:
            row.update(dd=None, pos=None, ang=None, ok=False)
        else:
            row.update(dd=0.0, pos=round(best[1], 4), ang=round(best[2], 4),
                       ok=best[1] <= tp + 1e-9 and best[2] <= ta + 1e-9)
        rows.append(row)
    for r in rows:
        r["excepted"] = None
        if not r["ok"]:
            e = feature_excepted(exc, r["kind"], r["d"] if r["d"] is not None else 0.0, r["c"])
            if e is not None:
                r["excepted"] = e.get("what") or e.get("reason")
    return rows


def all_planes(shape) -> list[dict]:
    """Every planar face of ours (for matching the vendor's mating planes): n, offset, box."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.TopTools import TopTools_IndexedMapOfShape
    fmap = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape.wrapped, TopAbs_FACE, fmap)
    out = []
    for i in range(1, fmap.Extent() + 1):
        f = TopoDS.Face_s(fmap.FindKey(i))
        s = BRepAdaptor_Surface(f)
        if _ftype(s) != 0:
            continue
        ax = s.Plane().Axis()
        n = _canon((ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()))
        loc = (ax.Location().X(), ax.Location().Y(), ax.Location().Z())
        b = Bnd_Box()
        BRepBndLib.Add_s(f, b, False)
        x0, y0, z0, x1, y1, z1 = b.Get()
        out.append(dict(n=n, off=sum(a * b for a, b in zip(n, loc)), box=(x0, x1, y0, y1, z0, z1)))
    return out


# ------------------------------------------------------------------------------------------------ surface deviation
OFF_SURFACE = 0.01   # mm: a mesh node farther than this from its own analytic face is a triangulation artifact


def _residual(s, t: int, P):
    """Distance of points P (n x 3) from the analytic surface of the adaptor s (type id t), or None (not analytic)."""
    if t == 0:
        pl = s.Plane()
        o, n = pl.Location(), pl.Axis().Direction()
        return np.abs((P - (o.X(), o.Y(), o.Z())) @ np.array((n.X(), n.Y(), n.Z())))
    if t not in (1, 2, 3, 4):
        return None
    g = (s.Cylinder, s.Cone, s.Sphere, s.Torus)[t - 1]()
    ax = g.Position()
    o, dd = ax.Location(), ax.Direction()
    o, dd = np.array((o.X(), o.Y(), o.Z())), np.array((dd.X(), dd.Y(), dd.Z()))
    v = P - o
    a = v @ dd
    rho = np.linalg.norm(v - np.outer(a, dd), axis=1)
    if t == 1:
        return np.abs(rho - g.Radius())
    if t == 3:
        return np.abs(np.linalg.norm(v, axis=1) - g.Radius())
    if t == 4:
        return np.abs(np.hypot(rho - g.MajorRadius(), a) - g.MinorRadius())
    al = g.SemiAngle()                                  # cone: radius RefRadius + a tan(SemiAngle) along the axis
    return np.abs((rho - g.RefRadius()) * math.cos(al) - a * math.sin(al))


def mesh_faces(shape, lin: float = LIN_DEFL, ang: float = 0.25):
    """Triangulate a shape; per face (TopExp map order): nodes (n x 3), triangles (m x 3, 0-based), surface type id,
    torus minor radius (or 0). Triangles with a corner more than OFF_SURFACE, or a centroid more than 3 deflections,
    from the face's own plane, cylinder, cone, sphere or torus are triangulation artifacts (OCC sometimes spans a trimmed
    cylinder with triangles that cut across its bore) and are dropped; mesh_faces.dropped holds the last call's count
    and area."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    from OCP.TopTools import TopTools_IndexedMapOfShape
    BRepMesh_IncrementalMesh(shape.wrapped, lin, False, ang, True)
    fmap = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape.wrapped, TopAbs_FACE, fmap)
    out, dropped = [], [0, 0.0]
    for i in range(1, fmap.Extent() + 1):
        f = TopoDS.Face_s(fmap.FindKey(i))
        s = BRepAdaptor_Surface(f)
        t = _ftype(s)
        minor = s.Torus().MinorRadius() if t == 4 else 0.0
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is None or tri.NbTriangles() == 0:
            out.append((np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64), t, minor))
            continue
        tr = loc.Transformation()
        nodes = np.empty((tri.NbNodes(), 3))
        for k in range(1, tri.NbNodes() + 1):
            p = tri.Node(k).Transformed(tr)
            nodes[k - 1] = (p.X(), p.Y(), p.Z())
        tris = np.empty((tri.NbTriangles(), 3), dtype=np.int64)
        for k in range(1, tri.NbTriangles() + 1):
            tris[k - 1] = tri.Triangle(k).Get()
        tris -= 1
        res = _residual(s, t, nodes)
        if res is not None and len(tris):
            cen = _residual(s, t, nodes[tris].mean(axis=1))      # a triangle cutting across its face (corners on it)
            badt = (res[tris] > OFF_SURFACE).any(axis=1) | (cen > max(OFF_SURFACE, 3 * lin))
        if res is not None and len(tris) and badt.any():
            p0, p1, p2 = nodes[tris[badt, 0]], nodes[tris[badt, 1]], nodes[tris[badt, 2]]
            dropped[0] += int(badt.sum())
            dropped[1] += float(0.5 * np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1).sum())
            tris = tris[~badt]
        out.append((nodes, tris, t, minor))
    mesh_faces.dropped = tuple(dropped)
    return out


mesh_faces.dropped = (0, 0.0)


def _stack(faces):
    V, F, off = [], [], 0
    for nodes, tris, _, _ in faces:
        if len(tris):
            V.append(nodes)
            F.append(tris + off)
            off += len(nodes)
    if not V:
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    return np.vstack(V), np.vstack(F)


def sample(faces, spacing: float, seed: int = 0):
    """Area-uniform points on every face (at least one per triangle's worth of area / spacing^2), plus every mesh node.
    Returns points, face id per point, uniform flag (True for the area-uniform ones, used for the RMS). A face with no
    area (under 1e-6 mm2: the empty point-sized shells some exports leave inside the solid) gives no points."""
    rng = np.random.default_rng(seed)
    P, Fi, U = [], [], []
    for fid, (nodes, tris, _, _) in enumerate(faces):
        if not len(tris):
            continue
        a, b, c = nodes[tris[:, 0]], nodes[tris[:, 1]], nodes[tris[:, 2]]
        ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        tot = ar.sum()
        if tot < 1e-6:
            continue
        n = int(math.ceil(tot / spacing ** 2)) if tot > 0 else 0
        if n:
            k = rng.choice(len(tris), size=n, p=ar / tot) if tot > 0 else np.zeros(n, dtype=int)
            r1, r2 = rng.random(n), rng.random(n)
            s1 = np.sqrt(r1)
            pts = (1 - s1)[:, None] * a[k] + (s1 * (1 - r2))[:, None] * b[k] + (s1 * r2)[:, None] * c[k]
            P.append(pts)
            Fi.append(np.full(n, fid))
            U.append(np.ones(n, dtype=bool))
        P.append(nodes)
        Fi.append(np.full(len(nodes), fid))
        U.append(np.zeros(len(nodes), dtype=bool))
    if not P:
        return np.zeros((0, 3)), np.zeros(0, dtype=int), np.zeros(0, dtype=bool)
    return np.vstack(P), np.concatenate(Fi), np.concatenate(U)


def edge_distance(faces, pts: np.ndarray, step: float = 0.05) -> np.ndarray:
    """Distance from each point to the nearest face-boundary edge of a meshed shape (the boundary of each face's
    triangulation, resampled every `step` mm)."""
    from scipy.spatial import cKDTree
    E = []
    for nodes, tris, _, _ in faces:
        if not len(tris):
            continue
        ed = np.sort(np.vstack([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1)
        u, cnt = np.unique(ed, axis=0, return_counts=True)
        b = u[cnt == 1]
        a, c = nodes[b[:, 0]], nodes[b[:, 1]]
        ln = np.linalg.norm(c - a, axis=1)
        k = np.maximum(1, np.ceil(ln / step).astype(int))
        for j in range(int(k.max()) + 1):
            t = np.minimum(j / k, 1.0)[:, None]
            E.append(a + t * (c - a))
    if not E:
        return np.full(len(pts), np.inf)
    tree = cKDTree(np.vstack(E))
    return tree.query(pts)[0]


def distances(V: np.ndarray, F: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Unsigned distance from each point to the triangle mesh (V, F): exact point-to-triangle in double precision
    (libigl's AABB tree; `pip install libigl`). open3d's float32 scene was tried first and overstated distances to long,
    thin triangles (a tube's side) by up to 0.04 mm, so it is not used."""
    if not len(F) or not len(pts):
        return np.full(len(pts), np.inf)
    try:
        import igl
        d2 = igl.point_mesh_squared_distance(np.ascontiguousarray(pts, dtype=np.float64),
                                             np.ascontiguousarray(V, dtype=np.float64),
                                             np.ascontiguousarray(F, dtype=np.int64))[0]
        return np.sqrt(np.maximum(d2, 0.0))
    except ImportError:  # slower, same result
        import trimesh
        m = trimesh.Trimesh(V, F, process=False)
        return trimesh.proximity.closest_point(m, pts)[1]


def contact_mask(shape, faces, fid: np.ndarray, pts: np.ndarray, tol: float = 0.01) -> np.ndarray:
    """True for sample points on a face where one solid of a multi-body file touches another (a tube end in its
    flange's socket, a nut on its washer): within `tol` of another solid's surface, or on a face two solids share.
    Those faces are inside the part as built, so the surface gate leaves them out (the count is reported)."""
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopTools import TopTools_IndexedMapOfShape
    solids = shape.Solids()
    out = np.zeros(len(pts), dtype=bool)
    if len(solids) < 2:
        return out
    fmap = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape.wrapped, TopAbs_FACE, fmap)
    f2s = np.full(fmap.Extent(), -1)
    shared = np.zeros(fmap.Extent(), dtype=bool)
    for si, so in enumerate(solids):
        for f in so.Faces():
            k = fmap.FindIndex(f.wrapped) - 1
            if k < 0:
                continue
            if f2s[k] >= 0 and f2s[k] != si:
                shared[k] = True
            f2s[k] = si
    out |= shared[fid]
    meshes = []
    for si in range(len(solids)):
        ids = np.flatnonzero(f2s == si)
        V, Fc = _stack([faces[i] for i in ids])
        if len(Fc):
            meshes.append((si, V, Fc, V.min(axis=0) - tol, V.max(axis=0) + tol))
    for si, V, Fc, lo, hi in meshes:
        sel = np.flatnonzero(f2s[fid] == si)
        if not len(sel):
            continue
        nb = [(V2, F2) for sj, V2, F2, lo2, hi2 in meshes if sj != si and np.all(lo2 <= hi) and np.all(lo <= hi2)]
        if not nb:
            continue
        Vs, Fs, off = [], [], 0
        for V2, F2 in nb:
            Vs.append(V2)
            Fs.append(F2 + off)
            off += len(V2)
        d = distances(np.vstack(Vs), np.vstack(Fs), pts[sel])
        out[sel[d <= tol]] = True
    return out


def surface_deviation(vend_shape, drawn_shape, mating_face_ids: set, meta: dict, gates: dict = GATES,
                      exc: list | None = None) -> dict:
    """Max and RMS distance from the vendor's faces to ours (and ours to the vendor's, reported), split into mating faces
    and the rest, with exceptions removed from the gated maxima."""
    fv = mesh_faces(vend_shape)
    dropped_v = mesh_faces.dropped
    fd = mesh_faces(drawn_shape)
    dropped_d = mesh_faces.dropped
    Vv, Fv = _stack(fv)
    Vd, Fd = _stack(fd)
    area = 0.0
    if len(Fv):
        a, b, c = Vv[Fv[:, 0]], Vv[Fv[:, 1]], Vv[Fv[:, 2]]
        area = float(0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1).sum())
    spacing = min(max(math.sqrt(area / TARGET_SAMPLES), SPACING[0]), SPACING[1]) if area else SPACING[0]
    pts, fid, uni = sample(fv, spacing)
    d = distances(Vd, Fd, pts)
    ftype = np.array([fv[i][2] for i in fid]) if len(fid) else np.zeros(0, dtype=int)
    minor = np.array([fv[i][3] for i in fid]) if len(fid) else np.zeros(0)
    mating = np.isin(fid, list(mating_face_ids)) | ((ftype == 4) & (minor >= R_MIN - R_TOL))
    want_edges = any(e.get("near_edges") is not None for e in list(exc or []) + mating_selectors(meta))
    edist = edge_distance(fv, pts) if want_edges else None
    msel, _ = surface_mask(mating_selectors(meta), pts, ftype, gate=None, edge_dist=edist)
    mating |= msel
    exm, used = surface_mask(exc or [], pts, ftype, gate="surface", edge_dist=edist)
    contact = contact_mask(vend_shape, fv, fid, pts)
    exm_all = exm | contact

    def stat(mask):
        if not mask.any():
            return dict(max=0.0, rms=0.0, n=0, at=None, type=None)
        dm = d[mask]
        k = int(np.argmax(dm))
        um = mask & uni
        rms = float(np.sqrt(np.mean(d[um] ** 2))) if um.any() else float(np.sqrt(np.mean(dm ** 2)))
        idx = np.flatnonzero(mask)[k]
        return dict(max=float(dm[k]), rms=rms, n=int(mask.sum()), at=[round(float(x), 2) for x in pts[idx]],
                    type=FACE_TYPES[int(ftype[idx])])
    allm = np.ones(len(d), dtype=bool)
    res = dict(spacing=round(spacing, 3), samples=int(len(d)), deflection=LIN_DEFL,
               all=stat(~contact), mating=stat(mating & ~exm_all), other=stat(~mating & ~exm_all),
               excepted=stat(exm & ~contact), excepted_share=float(exm[uni].mean()) if uni.any() else 0.0,
               contact=stat(contact), contact_share=float(contact[uni].mean()) if uni.any() else 0.0,
               mating_share=float(mating[uni].mean()) if uni.any() else 0.0,
               exceptions_used=[e.get("what") or e.get("reason") for e in used],
               mesh_artifacts=dict(vendor_triangles=dropped_v[0], vendor_area_mm2=round(dropped_v[1], 3),
                                   ours_triangles=dropped_d[0], ours_area_mm2=round(dropped_d[1], 3)))
    # the reverse direction (ours to the vendor's), reported only
    pts2, fid2, uni2 = sample(fd, spacing, seed=1)
    d2 = distances(Vv, Fv, pts2)
    if len(d2):
        k = int(np.argmax(d2))
        res["reverse"] = dict(max=float(d2[k]), rms=float(np.sqrt(np.mean(d2[uni2] ** 2))) if uni2.any() else 0.0,
                              at=[round(float(x), 2) for x in pts2[k]])
    else:
        res["reverse"] = dict(max=0.0, rms=0.0, at=None)
    # histogram of the vendor-to-ours distances, for the report
    res["share_over"] = {str(t): float((d[uni] > t).mean()) if uni.any() else 0.0 for t in (0.01, 0.025, 0.05, 0.1, 0.25)}
    res["ok_mating"] = res["mating"]["max"] <= gates["surf_mating_mm"] + 1e-9
    res["ok_other"] = res["other"]["max"] <= gates["surf_other_mm"] + 1e-9
    return res


def vendor_in_part_frame(mod, part_dir):
    """The maker's file in the part frame: the part's own vendor() when its build.py defines one that loads the file
    (fourteen Thorlabs, Edmund and Accu-Glass parts do, some moving a carriage or plunger to the reconstruction's
    default position), else libcad.vendor_shape() with part.yaml's to_part_frame. None if not cached."""
    import libcad as L
    fn = getattr(mod, "vendor", None)
    v = None
    if callable(fn):
        try:
            v = fn()
        except TypeError:
            v = None
    if v is not None and not isinstance(v, tuple):
        L.VENDOR_USED.add(L.ref_of(part_dir))
        return v
    return L.vendor_shape(part_dir)


def part_frame_files(meta: dict) -> list[dict]:
    files = (meta.get("vendor_cad") or {}).get("files") or []
    return [r for r in files if isinstance(r, dict) and not (r.get("kind") == "2D drawing" or
            Path(str(r.get("file", ""))).suffix.lower() in (".dxf", ".dwg", ".pdf"))]
