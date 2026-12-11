#!/usr/bin/env python3
"""Section properties of the McMaster 5537T902 rail (30 mm, 8 mm slot) from the library's reconstruction.

    /tmp/sv/bin/python simulation/structural/sections.py     # writes out/section_5537T902.json

The section face comes from cad/library/mcmaster-carr/5537T902/build.py (_section_face: the drawing's
dimensions plus the maker's viewer model, sliced at mid-length), discretized to polygons and analyzed with
sectionproperties (FE warping analysis: area, second moments, St. Venant torsion constant J, shear areas).
A second process slices McMaster's cached STEP (cad/vendor-cache, never committed) the same way and returns
only its numbers; the output keeps just the percentage differences (the fidelity row), never the vendor's values.
Mesh convergence: J and the shear areas are recomputed on three mesh sizes.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "cad" / "library"))


def face_polygons(face, tol=0.02):
    """Outer polygon and hole polygons of a planar cq.Face (mm), by discretizing each wire."""
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_CompCurve
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection

    def wire_pts(w):
        ad = BRepAdaptor_CompCurve(w.wrapped)
        d = GCPnts_QuasiUniformDeflection(ad, tol)
        pts = [ad.Value(d.Parameter(i)) for i in range(1, d.NbPoints() + 1)]
        xy = [(p.X(), p.Y()) for p in pts]
        out = []
        for q in xy:
            if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-6:
                out.append(q)
        if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-6:
            out.pop()
        return out
    outer = wire_pts(face.outerWire())
    holes = [wire_pts(w) for w in face.innerWires()]
    return outer, holes


def analyze(outer, holes, mesh_sizes=(1.0, 0.5, 0.25)):
    from shapely.geometry import Polygon
    from sectionproperties.analysis.section import Section
    from sectionproperties.pre.geometry import Geometry
    poly = Polygon(outer, holes).buffer(0)
    res = []
    for ms in mesh_sizes:
        g = Geometry(poly)
        g.create_mesh(mesh_sizes=[ms])
        s = Section(g)
        s.calculate_geometric_properties()
        s.calculate_warping_properties()
        A = s.get_area()
        ixx, iyy, ixy = s.get_ic()
        J = s.get_j()
        a_sx, a_sy = s.get_as()
        res.append(dict(mesh_mm2=ms, A=A, Ixx=ixx, Iyy=iyy, Ixy=ixy, J=J, As_x=a_sx, As_y=a_sy,
                        n_el=len(s.mesh["triangles"]) if hasattr(s, "mesh") else None))
    return res


def vendor_cache() -> Path:
    """cad/vendor-cache of this checkout, or of the main checkout when this is a git worktree (the cache is gitignored)."""
    here = ROOT / "cad" / "vendor-cache"
    if here.exists():
        return here
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    return Path(common).resolve().parent / "cad" / "vendor-cache"


def vendor_numbers():
    """Slice the cached vendor STEP in a child process; returns its numbers or None (no file, no write)."""
    code = r'''
import sys, json, math
sys.path.insert(0, sys.argv[1] + "/cad/library")
sys.path.insert(0, sys.argv[1] + "/simulation/structural")
import cadquery as cq
from pathlib import Path
p = Path(sys.argv[2]) / "mcmaster-carr/5537T902/5537T902.step"
if not p.exists():
    print("null"); sys.exit(0)
shp = cq.importers.importStep(str(p)).val()
bb = shp.BoundingBox()
# the STEP rail runs along its longest axis; cut a plane at mid-length
ax = max((("x", bb.xlen), ("y", bb.ylen), ("z", bb.zlen)), key=lambda t: t[1])[0]
c = bb.center
n = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[ax]
pl = cq.Face.makePlane(200, 200, basePnt=(c.x, c.y, c.z), dir=n)
sec = shp.intersect(pl)
faces = sec.Faces()
A = sum(f.Area() for f in faces)
# second moments about the centroid, from the face integrals (OCC surface properties)
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
props = GProp_GProps()
for f in faces:
    g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f.wrapped, g); props.Add(g)
m = props.MatrixOfInertia()
cen = props.CentreOfMass()
# inertia matrix about the centroid for an area (unit density): pick the two in-plane axes
idx = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}[ax]
I = [[m.Value(i + 1, j + 1) for j in range(3)] for i in range(3)]
# OCC's matrix is the inertia tensor: diagonal I_aa = integral of (b^2 + c^2); for a planar face normal to ax,
# the second moment about in-plane axis a is integral of (b^2) where b is the other in-plane coordinate
ia, ib = idx
tensor_aa, tensor_bb = I[ia][ia], I[ib][ib]
# for a face in the plane normal to 'ax': integral(x_b^2) = tensor_aa - integral(x_ax^2)=tensor_aa (x_ax=const at centroid)
print(json.dumps({"A": A, "I_1": tensor_aa, "I_2": tensor_bb, "axis": ax, "n_faces": len(faces)}))
'''
    r = subprocess.run([sys.executable, "-c", code, str(ROOT), str(vendor_cache())], capture_output=True, text=True,
                       timeout=600)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stderr or r.stdout)[-400:]}


def main():
    import libcad
    R = libcad.load_module("mcmaster-carr/5537T902")
    face = R._section_face()
    if hasattr(face, "Faces"):
        faces = face.Faces()
        face = faces[0] if len(faces) == 1 else face
    outer, holes = face_polygons(face)
    res = analyze(outer, holes)
    best = res[-1]
    conv = {k: abs(res[-1][k] - res[-2][k]) / abs(res[-1][k]) * 100 for k in ("A", "Ixx", "Iyy", "J", "As_x", "As_y")}
    ven = vendor_numbers()
    rho = 2.70e-3  # g/mm3, 6560-T6 / 6061 class aluminum (agent-proposed until the maker's density)
    out = dict(
        part="mcmaster-carr/5537T902", source="cad/library/mcmaster-carr/5537T902/build.py _section_face()",
        units="mm, mm2, mm4",
        A=best["A"], Ixx=best["Ixx"], Iyy=best["Iyy"], Ixy=best["Ixy"], J=best["J"], As_x=best["As_x"], As_y=best["As_y"],
        mass_per_m_kg=best["A"] * 1000 * rho / 1000,
        convergence_pct_between_last_two_meshes=conv, meshes=res,
        # only the relative differences are written: the vendor model's own numbers stay out of the repo
        reconstruction_vs_vendor=None if not ven else dict(
            A_diff_pct=None if "A" not in ven else (best["A"] - ven["A"]) / ven["A"] * 100,
            I_diff_pct=None if "I_1" not in ven else (best["Ixx"] - ven["I_1"]) / ven["I_1"] * 100),
        n_holes=len(holes),
    )
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "section_5537T902.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in out.items() if k not in ("meshes",)}, indent=1))


if __name__ == "__main__":
    main()
