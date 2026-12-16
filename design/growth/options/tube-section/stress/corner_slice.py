#!/usr/bin/env python3
"""Corner stress of long rectangular quartz sections under vacuum, from a thin plane-strain slice (CalculiX).

The fully rectangular section's 3D model (ts_stress.py rect) needs 0.5 mm elements along its whole corner to
resolve the 0.5 mm inside radius: 757k nodes, more than the runner's 16 GB could solve. Away from its ends a long
tube's cross-section is in plane strain, so a thin slice of it, with no axial motion on either face and symmetry on
the y = 0 and z = 0 planes (a quarter of the section), gives the stress of an infinitely long section. That bounds a
real section, which its ends stiffen. Each mesh is solved twice: 1 atm outside with vacuum inside, and 1 bar inside
(a bound; the gas-ends reliefs cap it at 3.4 kPa). Refining the mesh at both corner radii shows where the result settles, and the
rounded rectangle, solved here and in 3D (ts_stress.py rrect), checks the slice against the full model.

In the slice's own frame u and v are the section's two in-plane axes (u = 0 and v = 0 are symmetry planes, so the
quarter runs from the middle of one flat, around one corner, to the middle of the next) and w runs along the tube.

Usage: /tmp/cadvenv/bin/python corner_slice.py  ->  out/corner_slice.json
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import gmsh
import numpy as np

import ts_stress as TS  # material, vacuum load, allowables, CalculiX helpers

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SLICE = 0.3  # mm, slice thickness along the tube
H_FAR = 0.4  # mm, element size away from the corners (7 or more quadratic elements through a 3 mm wall)

# name, outside half-width, wall, outside corner radius, the flat span hand_checks.py uses (mm); the inside radius is
# the outside radius less the wall
SECTIONS = [
    ("rect_3mm", 25.0, 3.0, 3.5, 44.0),
    ("rect_4mm", 25.0, 4.0, 4.5, 42.0),
    ("rect_5mm", 25.0, 5.0, 5.5, 40.0),
    ("rrect_3mm", 25.0, 3.0, 12.0, 26.0),
]
H_CORNER = [1.0, 0.4, 0.2, 0.1, 0.05]


def rounded_square(occ, half, r):
    if r <= 0:
        return occ.addRectangle(-half, -half, 0, 2 * half, 2 * half)
    return occ.addRectangle(-half, -half, 0, 2 * half, 2 * half, roundedRadius=r)


def build(half, wall, r_out, h_c):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 2)
    occ = gmsh.model.occ
    o = rounded_square(occ, half, r_out)
    i = rounded_square(occ, half - wall, r_out - wall)
    ring, _ = occ.cut([(2, o)], [(2, i)])
    q = occ.addRectangle(0, 0, 0, half + 1, half + 1)
    quarter, _ = occ.intersect(ring, [(2, q)])
    ext = occ.extrude(quarter, 0, 0, SLICE)
    occ.synchronize()
    vols = [t for d, t in ext if d == 3]
    gmsh.model.addPhysicalGroup(3, vols, name="QUARTZ")
    outer, inner, fillets = [], [], []
    tol = 1e-4
    for d, s in gmsh.model.getBoundary([(3, v) for v in vols], oriented=False, combined=True):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if (z1 - z0) < tol or (x1 - x0) < tol and abs(x0) < tol or (y1 - y0) < tol and abs(y0) < tol:
            continue  # the slice's faces and the two symmetry planes
        if gmsh.model.getType(2, s) == "Cylinder":
            fillets.append(s)
        (outer if max(x1, y1) > half - 1e-3 else inner).append(s)
    gmsh.model.addPhysicalGroup(2, outer, name="OUTER")
    gmsh.model.addPhysicalGroup(2, inner, name="INNER")
    fd = gmsh.model.mesh.field.add("Distance")
    gmsh.model.mesh.field.setNumbers(fd, "SurfacesList", fillets)
    gmsh.model.mesh.field.setNumber(fd, "Sampling", 400)
    ft = gmsh.model.mesh.field.add("Threshold")
    gmsh.model.mesh.field.setNumber(ft, "InField", fd)
    gmsh.model.mesh.field.setNumber(ft, "SizeMin", h_c)
    gmsh.model.mesh.field.setNumber(ft, "SizeMax", max(H_FAR, h_c))
    gmsh.model.mesh.field.setNumber(ft, "DistMin", 2 * h_c)
    gmsh.model.mesh.field.setNumber(ft, "DistMax", 2 * h_c + 2.0)
    gmsh.model.mesh.field.setAsBackgroundMesh(ft)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = TS.ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    return nodes, elems, surfs


def solve(work: Path, nodes, elems, surfs, load="vacuum"):
    work.mkdir(parents=True, exist_ok=True)
    ccx = TS.ccx
    ids = np.array(sorted(nodes))
    X = np.array([nodes[i] for i in ids]) * 1e3
    ccx.write_mesh(work / "mesh.inp", nodes, elems)
    fidx = ccx.face_index(elems)
    with open(work / "job.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=mesh.inp\n")
        ccx.write_nset(fh, "NSYMU", ids[np.abs(X[:, 0]) < 1e-6])
        ccx.write_nset(fh, "NSYMV", ids[np.abs(X[:, 1]) < 1e-6])
        ccx.write_nset(fh, "NFACE", ids[(np.abs(X[:, 2]) < 1e-6) | (np.abs(X[:, 2] - SLICE) < 1e-6)])
        fh.write(f"*MATERIAL, NAME=QUARTZ\n*ELASTIC\n{TS.E:.6e}, {TS.NU}\n"
                 "*SOLID SECTION, ELSET=E_QUARTZ, MATERIAL=QUARTZ\n"
                 "*BOUNDARY\nNSYMU, 1, 1\nNSYMV, 2, 2\nNFACE, 3, 3\n*STEP\n*STATIC\n*DLOAD\n")
        grp, pr = ("OUTER", TS.P_ATM) if load == "vacuum" else ("INNER", TS.P_OVER)
        for eid, f in ccx.surface_faces(surfs[grp], fidx):
            fh.write(f"{eid}, P{f}, {pr:.6e}\n")
        fh.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
    info = ccx.run_ccx(work / "job.inp", threads=1, timeout=1800)
    frd = ccx.read_frd(work / "job.frd", fields=("STRESS", "DISP"))
    sid, St = TS.principal_max(frd["STRESS"][-1][1])
    D = frd["DISP"][-1][1]
    U = np.array([D[i][:3] for i in sorted(D)]) * 1e3
    for f in work.glob("job.*"):
        if f.suffix in (".frd", ".dat", ".sta", ".cvg", ".12d"):
            f.unlink(missing_ok=True)
    Xs = np.array([nodes[i] for i in sid]) * 1e3
    M = np.zeros((len(St), 3, 3))
    M[:, 0, 0], M[:, 1, 1], M[:, 2, 2] = St[:, 0], St[:, 1], St[:, 2]
    M[:, 0, 1] = M[:, 1, 0] = St[:, 3]
    M[:, 1, 2] = M[:, 2, 1] = St[:, 4]
    M[:, 0, 2] = M[:, 2, 0] = St[:, 5]
    ev = np.linalg.eigvalsh(M) / 1e6
    return Xs, ev[:, -1], ev[:, 0], float(np.abs(U).max()), info


def surface_of(u, v, half, wall, r_out):
    """'outside' or 'inside' surface, whichever the point (u, v) is nearer."""
    def dist(h, r):
        cu, cv = max(u - (h - r), 0.0), max(v - (h - r), 0.0)
        return abs(np.hypot(cu, cv) - r) if (cu > 0 and cv > 0) else abs(max(u, v) - h)
    return "outside" if dist(half, r_out) <= dist(half - wall, max(r_out - wall, 0.0)) else "inside"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(method="CalculiX C3D10 quarter slice in plane strain: u_w = 0 on both faces, symmetry on u = 0 and "
                      "v = 0, atmospheric pressure outside, vacuum inside. Bounds a long section; ends stiffen a real one.",
               slice_mm=SLICE, h_far_mm=H_FAR, load_MPa=TS.P_ATM / 1e6, overpressure_MPa=TS.P_OVER / 1e6,
               allowable_MPa=dict(design=TS.ALLOW_DESIGN, strength=TS.ALLOW_STRENGTH), sections={})
    for name, half, wall, r_out, span in SECTIONS:
        rows = []
        for h_c in H_CORNER:
            t0 = time.time()
            nodes, elems, surfs = build(half, wall, r_out, h_c)
            Xs, s1, s3, umax, info = solve(OUT / "ccx" / "slice" / f"{name}_h{h_c}", nodes, elems, surfs)
            Xo, so, _, _, _ = solve(OUT / "ccx" / "slice" / f"{name}_h{h_c}_over", nodes, elems, surfs, "overpressure")
            n = int(np.argmax(so))
            u, v = Xs[:, 0], Xs[:, 1]
            near = np.minimum(u, v)
            corner = near > half - r_out - wall - 2.0
            mid = near < 2.0
            i = int(np.argmax(s1))
            j = int(np.argmax(np.where(corner, s1, -1e9)))
            k = int(np.argmax(np.where(mid, s1, -1e9)))
            m = int(np.argmin(s3))
            row = dict(h_corner_mm=h_c, nodes=len(nodes), seconds=round(time.time() - t0, 1),
                       max_principal_MPa=round(float(s1[i]), 2), at_uv_mm=[round(float(u[i]), 2), round(float(v[i]), 2)],
                       at_surface=surface_of(float(u[i]), float(v[i]), half, wall, r_out),
                       corner_max_MPa=round(float(s1[j]), 2),
                       corner_at_uv_mm=[round(float(u[j]), 2), round(float(v[j]), 2)],
                       corner_at_surface=surface_of(float(u[j]), float(v[j]), half, wall, r_out),
                       mid_flat_max_MPa=round(float(s1[k]), 2),
                       mid_flat_at_surface=surface_of(float(u[k]), float(v[k]), half, wall, r_out),
                       min_principal_MPa=round(float(s3[m]), 2),
                       min_at_uv_mm=[round(float(u[m]), 2), round(float(v[m]), 2)],
                       max_displacement_um=round(umax * 1e3, 2),
                       overpressure_max_MPa=round(float(so[n]), 2),
                       overpressure_at_uv_mm=[round(float(Xo[n, 0]), 2), round(float(Xo[n, 1]), 2)],
                       overpressure_at_surface=surface_of(float(Xo[n, 0]), float(Xo[n, 1]), half, wall, r_out))
            rows.append(row)
            print(name, json.dumps(row), flush=True)
        fine = rows[-1]
        res["sections"][name] = dict(
            half_mm=half, wall_mm=wall, r_out_mm=r_out, r_in_mm=r_out - wall, runs=rows,
            converged_max_principal_MPa=fine["max_principal_MPa"],
            change_last_halving_pct=round(100 * (rows[-1]["max_principal_MPa"] / rows[-2]["max_principal_MPa"] - 1), 2),
            margin_design=round(TS.ALLOW_DESIGN / fine["max_principal_MPa"], 2),
            margin_strength=round(TS.ALLOW_STRENGTH / fine["max_principal_MPa"], 1),
            overpressure_converged_MPa=fine["overpressure_max_MPa"],
            overpressure_change_last_halving_pct=round(
                100 * (rows[-1]["overpressure_max_MPa"] / rows[-2]["overpressure_max_MPa"] - 1), 2),
            allowable_gauge_kPa_at_design=round(TS.ALLOW_DESIGN / fine["overpressure_max_MPa"] * TS.P_OVER / 1e3, 1),
            hand_span_mm=span, hand_clamped_strip_MPa=round(TS.P_ATM / 1e6 * span ** 2 / (2 * wall ** 2), 2),
        )
    (OUT / "corner_slice.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
