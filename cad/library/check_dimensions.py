#!/usr/bin/env python3
"""Check a reconstruction's dimensions against the maker's drawing or spec table, one measured dimension at a time.

    python cad/library/check_dimensions.py --all                 # every part with fidelity.dimension_checks
    python cad/library/check_dimensions.py --no-vendor-cad       # every part without a 3D vendor file (issue 48, item 3)
    python cad/library/check_dimensions.py swagelok/SS-400-3 --json /tmp/dims.json

For parts with no vendor CAD, the drawing or spec table is the reference. Each part.yaml lists the dimensions it states
under `fidelity.dimension_checks`, each with its value, the tolerance (the drawing's own, or 0.05 mm where it gives
none), the source (document, page, table or view) and how to measure it on build("drawing"):

    fidelity:
      dimension_checks:
        - name: hex across flats
          stated_mm: 12.7
          tol_mm: 0.05                     # the drawing's tolerance, or 0.05 mm when none is given
          source: Swagelok MS-01-140 rev AJ p. 17, F 1/2 in.
          measure: {plane_gap: {normal: [1, 0, 0], near: [[6.35, 0, 8], [-6.35, 0, 8]]}}

Measures (all in the part frame, mm; `near` points pick the face nearest them; `axis` and `normal` are directions):

    {bbox: x}                                       length of the whole part's bounding box along x, y or z
    {bbox: {axis: z, region: [x0, x1, y0, y1, z0, z1]}}  the same, for the part cut to a box
    {bbox_face: {axis: z, side: max}}               the coordinate of that face of the box
    {cyl_d: {near: [x, y, z], axis: [0, 0, 1]}}     diameter of the cylindrical face nearest the point (axis optional)
    {plane_pos: {near: [x, y, z], normal: [0, 0, 1]}}  normal . point of the planar face nearest the point
    {plane_gap: {near: [p, q], normal: [1, 0, 0]}}  distance between the planar faces nearest p and q (parallel)
    {axis_gap: {near: [p, q]}}                      distance between the axes of the cylinders nearest p and q
    {axis_radius: {near: [x, y, z], about: [0, 0, 1]}}  distance of the nearest cylinder's axis from the line through
                                                    the origin along `about` (half a bolt circle; doubled with `x2: true`)
    {cone_angle: {near: [x, y, z]}}                 included angle (deg) of the conical face nearest the point
    {radius_max: {about: [0, 0, 1], region: [...]}} largest distance of the part from that axis (an OD / 2)
    {volume: true}                                  the solids' volume (mm3)
    {value: 12.7}                                   a number the model states but nothing measures (a thread pitch,
                                                    a mass): checked as stated, flagged "not measured"

A measure may add `x2: true` (report twice the value: a diameter from a radius). A dimension the model does not
represent on purpose (`represented: false`, with a `why`) is listed, not checked. Exit 1 if any measured dimension is
outside its tolerance. build.py is only built; nothing is written but the report.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fidelity_gates as F  # noqa: E402
import libcad as L  # noqa: E402

DEFAULT_TOL = 0.05


def _faces(shape, kind: str):
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    out = []
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = F._ftype(s)
        if (kind == "cylinder" and t == 1) or (kind == "plane" and t == 0) or (kind == "cone" and t == 2):
            out.append((f, s))
    return out


def _dist(f, p) -> float:
    import cadquery as cq
    return f.distance(cq.Vertex.makeVertex(*p))


def _unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


def _parallel(a, b, tol_deg=0.5) -> bool:
    return F._angle_deg(_unit(a), _unit(b)) <= tol_deg


def _nearest(shape, kind, p, direction=None):
    best = None
    for f, s in _faces(shape, kind):
        if direction is not None:
            if kind == "cylinder":
                d = s.Cylinder().Axis().Direction()
            elif kind == "plane":
                d = s.Plane().Axis().Direction()
            else:
                d = s.Cone().Axis().Direction()
            if not _parallel((d.X(), d.Y(), d.Z()), direction):
                continue
        dd = _dist(f, p)
        if best is None or dd < best[0]:
            best = (dd, f, s)
    if best is None:
        raise ValueError(f"no {kind} face" + (f" along {direction}" if direction else ""))
    return best


def _clip(shape, region):
    import cadquery as cq
    b = cq.Solid.makeBox(region[1] - region[0], region[3] - region[2], region[5] - region[4],
                         cq.Vector(region[0], region[2], region[4]))
    return shape.intersect(b)


def measure(shape, spec: dict) -> tuple[float, str]:
    """(value, what was measured)."""
    (kind, arg), = [(k, v) for k, v in spec.items() if k != "x2"]
    x2 = 2.0 if spec.get("x2") else 1.0
    if kind == "value":
        return float(arg), "stated in the model (not measured)"
    if kind == "volume":
        return sum(abs(s.Volume()) for s in shape.Solids()), "volume"
    if kind == "bbox":
        a = arg if isinstance(arg, dict) else {"axis": arg}
        sh = _clip(shape, a["region"]) if a.get("region") else shape
        b = F.exact_box(sh)
        i = "xyz".index(a["axis"])
        return x2 * (b[2 * i + 1] - b[2 * i]), f"box length along {a['axis']}"
    if kind == "bbox_face":
        b = F.exact_box(shape)
        i = "xyz".index(arg["axis"])
        return x2 * b[2 * i + (1 if arg.get("side", "max") == "max" else 0)], f"box {arg.get('side', 'max')} {arg['axis']}"
    if kind == "cyl_d":
        dd, f, s = _nearest(shape, "cylinder", arg["near"], arg.get("axis"))
        return 2 * s.Cylinder().Radius(), f"cylinder nearest {arg['near']} ({dd:.3f} mm away)"
    if kind == "plane_pos":
        n = _unit(arg["normal"])
        dd, f, s = _nearest(shape, "plane", arg["near"], n)
        loc = s.Plane().Location()
        return x2 * (n[0] * loc.X() + n[1] * loc.Y() + n[2] * loc.Z()), f"plane nearest {arg['near']} ({dd:.3f} mm away)"
    if kind == "plane_gap":
        n = _unit(arg["normal"])
        vals = []
        for p in arg["near"]:
            dd, f, s = _nearest(shape, "plane", p, n)
            loc = s.Plane().Location()
            vals.append(n[0] * loc.X() + n[1] * loc.Y() + n[2] * loc.Z())
        return x2 * abs(vals[0] - vals[1]), "gap between the planes nearest the two points"
    if kind in ("axis_gap", "axis_radius"):
        pts = arg["near"] if kind == "axis_gap" else [arg["near"]]
        axes = []
        for p in pts:
            dd, f, s = _nearest(shape, "cylinder", p, arg.get("axis"))
            a = s.Cylinder().Axis()
            axes.append(((a.Location().X(), a.Location().Y(), a.Location().Z()),
                         (a.Direction().X(), a.Direction().Y(), a.Direction().Z())))
        if kind == "axis_radius":
            about = _unit(arg.get("about", [0, 0, 1]))
            q = axes[0][0]
            t = sum(q[i] * about[i] for i in range(3))
            r = math.sqrt(sum((q[i] - t * about[i]) ** 2 for i in range(3)))
            return x2 * r, "axis distance from the part axis"
        (q1, u1), (q2, _) = axes
        w = [q2[i] - q1[i] for i in range(3)]
        t = sum(w[i] * u1[i] for i in range(3))
        return x2 * math.sqrt(sum((w[i] - t * u1[i]) ** 2 for i in range(3))), "distance between the two axes"
    if kind == "cone_angle":
        dd, f, s = _nearest(shape, "cone", arg["near"])
        return x2 * 2 * abs(math.degrees(s.Cone().SemiAngle())), "cone included angle (deg)"
    if kind == "radius_max":
        about = _unit(arg.get("about", [0, 0, 1]))
        sh = _clip(shape, arg["region"]) if arg.get("region") else shape
        import numpy as np
        faces = F.mesh_faces(sh, lin=0.002)
        V = np.vstack([fc[0] for fc in faces if len(fc[0])])
        t = V @ np.array(about)
        r = np.linalg.norm(V - t[:, None] * np.array(about)[None, :], axis=1)
        return x2 * float(r.max()), f"largest distance from the axis {about}"
    raise ValueError(f"unknown measure {kind}")


def check_part(ref: str) -> dict:
    mod = L.load_module(ref)
    d = Path(mod.__file__).resolve().parent
    meta = L.info(d)
    fid = meta.get("fidelity") if isinstance(meta.get("fidelity"), dict) else {}
    items = fid.get("dimension_checks") or []
    row = dict(ref=L.ref_of(d), n=len(items), rows=[])
    if not items:
        row["status"] = "no dimension_checks"
        return row
    res = mod.build("drawing")
    wp = res[0] if isinstance(res, tuple) else res
    shape = F.compound(wp)
    bad = 0
    for it in items:
        r = dict(name=it.get("name"), stated=it.get("stated_mm"), tol=float(it.get("tol_mm", DEFAULT_TOL)),
                 source=it.get("source"))
        if it.get("represented") is False:
            r.update(status="not represented", why=it.get("why"))
        elif not it.get("source"):
            r.update(status="FAIL", why="no source")
            bad += 1
        else:
            try:
                v, how = measure(shape, it["measure"])
                diff = v - float(it["stated_mm"])
                ok = abs(diff) <= r["tol"] + 1e-9
                r.update(model=round(v, 4), diff=round(diff, 4), how=how,
                         status=("pass" if ok else "FAIL") + (" (not measured)" if "not measured" in how else ""))
                bad += 0 if ok else 1
            except Exception as e:  # noqa: BLE001
                r.update(status="FAIL", why=f"{type(e).__name__}: {e}"[:160])
                bad += 1
        row["rows"].append(r)
    row["status"] = "FAIL" if bad else "pass"
    row["worst"] = max((abs(r.get("diff", 0.0)) for r in row["rows"] if "diff" in r), default=0.0)
    return row


def refs_without_vendor_cad() -> list[str]:
    out = []
    for y in sorted(HERE.glob("*/*/part.yaml")):
        if not F.part_frame_files(L.info(y.parent)):
            out.append(L.ref_of(y.parent))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="*")
    ap.add_argument("--all", action="store_true", help="every part with fidelity.dimension_checks")
    ap.add_argument("--no-vendor-cad", action="store_true", help="every part without a 3D vendor file")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--out", type=Path, help="markdown table")
    a = ap.parse_args()
    refs = list(a.refs)
    if a.no_vendor_cad:
        refs += refs_without_vendor_cad()
    if a.all:
        refs += [L.ref_of(y.parent) for y in sorted(HERE.glob("*/*/part.yaml"))
                 if ((L.info(y.parent).get("fidelity") or {}) if isinstance(L.info(y.parent).get("fidelity"), dict)
                     else {}).get("dimension_checks")]
    rows = []
    for ref in dict.fromkeys(refs):
        try:
            rows.append(check_part(ref))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(ref=ref, status=f"error: {type(e).__name__}: {e}"[:200], rows=[], n=0))
        r = rows[-1]
        fails = [x for x in r["rows"] if x["status"].startswith("FAIL")]
        print(f"{r['status']:<20} {ref:<44} {r['n']} dimensions" + (f", worst {r['worst']:.3f} mm" if r.get("worst") else "")
              + "".join(f"\n    FAIL {x['name']}: stated {x['stated']}, model {x.get('model')}, tol {x['tol']} "
                        f"{x.get('why', '')}" for x in fails), flush=True)
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1, default=str))
    if a.out:
        lines = ["| Part | Status | Dimensions checked | Worst difference (mm) | Failing |", "|---|---|---|---|---|"]
        for r in rows:
            fails = [x["name"] for x in r["rows"] if x["status"].startswith("FAIL")]
            lines.append(f"| {r['ref']} | {r['status']} | {r['n']} | {r.get('worst', 0):.3f} | {', '.join(fails)} |")
        a.out.write_text("\n".join(lines) + "\n")
    return 1 if any(r["status"] == "FAIL" or r["status"].startswith("error") for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
