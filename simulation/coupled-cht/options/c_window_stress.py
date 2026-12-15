#!/usr/bin/env python3
"""Option C: thermal stress in the fused-quartz square section (the viewing window) from the option C heat-flow
case's tube temperatures, with CalculiX (one way: the OpenFOAM case's temperatures mapped onto a finer quadratic-tet
mesh of the window).

Model: the square section (50 x 50 x 70 mm, 3 mm wall, 3 mm end walls with the 44 mm round bore) and 40 mm of round
tube on each side, half model (y >= 0) with the symmetry plane held in y; two nodes on the plane at the stubs' ends
remove the remaining rigid motion (x and z at one, z at the other), so the tube is free to expand. C3D10, about 1 mm
at the slot and 1.6 mm over the rest of the square section. Fused quartz: E 72.7 GPa, Poisson 0.17, CTE 0.55e-6/K
(GE 214 class, room-temperature values, taken constant). Stress-free at a uniform temperature (only differences load
a free body with a constant CTE). Temperature: the case's tube cell centers and boundary-face values (scipy linear
interpolation, nearest outside the hull).

Reported: the largest principal stress (tension) over the window's flat (the +y wall, |x| <= 30, |z| <= 20 mm, more
than 1.5 mm from any edge, where the model's sharp corners do not matter) and over the whole part including the sharp
junction edges (singular in this model: real tubing has rounded corners), against fused quartz's design tension of
about 7 MPa; and two analytic plate checks (the face-to-face difference of a plate held flat, and a cold spot in a
large plate).

    python options/c_window_stress.py c_pre750
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
sys.path.insert(0, str(ROOT / "precice"))
sys.path.insert(0, str(HERE))
import ccx  # noqa: E402
from c_mesh import RI, RO, SLOT_X, SLOT_Z, SLOT_ZC, SQ_H, SQ_L, SQ_W  # noqa: E402
from c_post import cell_data  # noqa: E402
from case import RUNS, read_boundary  # noqa: E402
from post import latest_time, n_cells, patch_geom, read_field  # noqa: E402

OUT = HERE / "out"
E, NU, ALPHA, T_REF = 72.7e9, 0.17, 0.55e-6, 295.15
STUB = 40.0
ALLOW_MPA = 7.0


def build_mesh(h_slot=1.0, h_win=1.6, h_stub=2.5):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    xs0 = -SQ_L / 2
    outer = occ.addBox(xs0, -SQ_H, -SQ_H, SQ_L, 2 * SQ_H, 2 * SQ_H)
    inner = occ.addBox(xs0 + SQ_W, -(SQ_H - SQ_W), -(SQ_H - SQ_W), SQ_L - 2 * SQ_W, 2 * (SQ_H - SQ_W), 2 * (SQ_H - SQ_W))
    bore = occ.addCylinder(xs0 - STUB - 1, 0, 0, SQ_L + 2 * STUB + 2, 0, 0, RI)
    vols = [outer]
    for s in (-1, 1):
        a, b = sorted((s * SQ_L / 2, s * (SQ_L / 2 + STUB)))
        vols.append(occ.addCylinder(a, 0, 0, b - a, 0, 0, RO))
    body, _ = occ.fuse([(3, vols[0])], [(3, v) for v in vols[1:]])
    body, _ = occ.cut(body, [(3, inner), (3, bore)])
    big = occ.addBox(xs0 - STUB - 5, 0.0, -40, SQ_L + 2 * STUB + 10, 40, 80)
    body, _ = occ.intersect(body, [(3, big)])
    occ.synchronize()
    tags = [t for d, t in body]
    gmsh.model.addPhysicalGroup(3, tags, name="QUARTZ")
    fl = []
    for h, box in ((h_slot, (-SLOT_X / 2 - 5, SLOT_X / 2 + 5, SQ_H - SQ_W - 1, SQ_H + 1, SLOT_ZC - SLOT_Z / 2 - 5,
                             SLOT_ZC + SLOT_Z / 2 + 5)),
                   (h_win, (-SQ_L / 2 - 1, SQ_L / 2 + 1, -1, SQ_H + 1, -SQ_H - 1, SQ_H + 1))):
        f = gmsh.model.mesh.field.add("Box")
        gmsh.model.mesh.field.setNumber(f, "VIn", h)
        gmsh.model.mesh.field.setNumber(f, "VOut", h_stub)
        for k, v in zip(("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax"), box):
            gmsh.model.mesh.field.setNumber(f, k, v)
        gmsh.model.mesh.field.setNumber(f, "Thickness", 3.0)
        fl.append(f)
    fm = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(fm)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, _ = ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    return nodes, elems


def tube_points(case: Path, t: str):
    C, V, T = cell_data(case, t, "tube")
    mesh = case / "constant" / "tube" / "polyMesh"
    _, bf = read_field(case / t / "tube" / "T", n_cells(mesh))
    pts, vals = [C], [T]
    for p in read_boundary(mesh):
        if p == "sym" or p not in bf:
            continue
        c = patch_geom(mesh, p)[0]
        v = bf[p]
        v = np.full(len(c), v) if np.isscalar(v) else np.asarray(v)
        if len(v) == len(c):
            pts.append(c)
            vals.append(v)
    return np.vstack(pts), np.concatenate(vals)


def main(name: str):
    case = RUNS / name
    t = latest_time(case)
    nodes, elems = build_mesh()
    ids = np.array(sorted(nodes))
    X = np.array([nodes[i] for i in ids])
    P, Tv = tube_points(case, t)
    sel = (np.abs(P[:, 0]) < SQ_L / 2e3 + STUB / 1e3 + 0.01)
    lin, near = LinearNDInterpolator(P[sel], Tv[sel]), NearestNDInterpolator(P[sel], Tv[sel])
    Tn = lin(X)
    miss = np.isnan(Tn)
    Tn[miss] = near(X[miss])
    work = OUT / "window_ccx" / name
    work.mkdir(parents=True, exist_ok=True)
    ccx.write_mesh(work / "mesh.inp", nodes, elems)
    sym = ids[np.abs(X[:, 1]) < 1e-7]
    on_plane = X[np.abs(X[:, 1]) < 1e-7]
    n1 = int(sym[np.argmin(on_plane[:, 0] + 1e-3 * np.abs(on_plane[:, 2] - RO / 1e3))])
    n2 = int(sym[np.argmax(on_plane[:, 0] - 1e-3 * np.abs(on_plane[:, 2] - RO / 1e3))])
    with open(work / "job.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=mesh.inp\n")
        ccx.write_nset(fh, "NSYM", sym)
        ccx.write_nset(fh, "NFIX1", [n1])
        ccx.write_nset(fh, "NFIX2", [n2])
        fh.write(f"*MATERIAL, NAME=QUARTZ\n*ELASTIC\n{E:.6e}, {NU}\n*EXPANSION, ZERO={T_REF}\n{ALPHA:.4e}\n"
                 f"*DENSITY\n2200.\n*SOLID SECTION, ELSET=E_QUARTZ, MATERIAL=QUARTZ\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\n")
        for i in ids:
            fh.write(f"{i}, {T_REF}\n")
        fh.write("*BOUNDARY\nNSYM, 2, 2\nNFIX1, 1, 1\nNFIX1, 3, 3\nNFIX2, 3, 3\n*STEP\n*STATIC\n*TEMPERATURE\n")
        for i, v in zip(ids, Tn):
            fh.write(f"{i}, {v:.3f}\n")
        fh.write("*NODE FILE\nU, NT\n*EL FILE\nS\n*END STEP\n")
    info = ccx.run_ccx(work / "job.inp", threads=1, timeout=3000)
    frd = ccx.read_frd(work / "job.frd", fields=("STRESS", "DISP"))
    S = frd["STRESS"][-1][1]
    sid = np.array(sorted(S))
    St = np.array([S[i][:6] for i in sid])
    M = np.zeros((len(sid), 3, 3))
    M[:, 0, 0], M[:, 1, 1], M[:, 2, 2] = St[:, 0], St[:, 1], St[:, 2]
    M[:, 0, 1] = M[:, 1, 0] = St[:, 3]
    M[:, 1, 2] = M[:, 2, 1] = St[:, 4]
    M[:, 0, 2] = M[:, 2, 0] = St[:, 5]
    s1 = np.linalg.eigvalsh(M)[:, -1] / 1e6
    Xs = np.array([nodes[i] for i in sid]) * 1e3
    Ts = np.interp(sid, ids, Tn)
    flat = (Xs[:, 1] > SQ_H - SQ_W - 1e-3) & (np.abs(Xs[:, 0]) <= 30.0) & (np.abs(Xs[:, 2]) <= 20.0)
    edge_clear = (np.abs(Xs[:, 0]) <= SQ_L / 2 - SQ_W - 1.5) & (np.abs(Xs[:, 2]) <= SQ_H - SQ_W - 1.5)
    win = flat & edge_clear
    slot_face = win & (np.abs(Xs[:, 0]) <= SLOT_X / 2) & (np.abs(Xs[:, 2] - SLOT_ZC) <= SLOT_Z / 2)
    i_w = np.argmax(np.where(win, s1, -1e9))
    i_all = np.argmax(s1)
    # analytic checks on the CFD's own temperatures
    Tw = Tn[(X[:, 1] * 1e3 > SQ_H - SQ_W - 1e-3) & (np.abs(X[:, 0]) * 1e3 <= 30) & (np.abs(X[:, 2]) * 1e3 <= 20)]
    po = X[(np.abs(X[:, 1] * 1e3 - SQ_H) < 1e-4)]
    To = Tn[(np.abs(X[:, 1] * 1e3 - SQ_H) < 1e-4)]
    pi_ = X[(np.abs(X[:, 1] * 1e3 - (SQ_H - SQ_W)) < 1e-4) & (np.abs(X[:, 0] * 1e3) < SQ_L / 2 - SQ_W)]
    Ti = Tn[(np.abs(X[:, 1] * 1e3 - (SQ_H - SQ_W)) < 1e-4) & (np.abs(X[:, 0] * 1e3) < SQ_L / 2 - SQ_W)]
    c_o = To[np.argmin(np.hypot(po[:, 0], po[:, 2] - SLOT_ZC / 1e3))]
    c_i = Ti[np.argmin(np.hypot(pi_[:, 0], pi_[:, 2] - SLOT_ZC / 1e3))]
    dT_tt = float(c_i - c_o)
    dT_inplane = float(Tw.max() - min(c_o, c_i))
    aE = ALPHA * E / 1e6
    res = dict(case=name, time=t, method="CalculiX " + "static thermal stress, one-way map of the OpenFOAM tube field",
               material=dict(E_GPa=E / 1e9, nu=NU, cte_per_K=ALPHA, source="GE 214 class fused quartz, room temperature"),
               mesh=dict(nodes=len(nodes), elements=sum(len(v) for v in elems.values()), type="C3D10"),
               ccx=dict(info, log=str(Path(info["log"]).relative_to(HERE))),
               window_flat=dict(max_principal_MPa=round(float(s1[i_w]), 2),
                                at_mm=[round(float(v), 1) for v in Xs[i_w]], T_there_C=round(float(Ts[i_w] - 273.15), 1),
                                over_slot_max_MPa=round(float(s1[slot_face].max()), 2),
                                over_slot_min_MPa=round(float(s1[slot_face].min()), 2)),
               whole_part_incl_sharp_edges=dict(max_principal_MPa=round(float(s1[i_all]), 2),
                                                at_mm=[round(float(v), 1) for v in Xs[i_all]],
                                                note=("the same point as the window flat's peak" if i_all == i_w else
                                                      "at a sharp edge of the model (singular; real tubing is "
                                                      "rounded)")),
               temperatures_C=dict(window_max=round(float(Tw.max() - 273.15), 1),
                                   window_min=round(float(Tw.min() - 273.15), 1),
                                   slot_center_outer=round(float(c_o - 273.15), 1),
                                   slot_center_inner=round(float(c_i - 273.15), 1)),
               analytic=dict(alpha_E_MPa_per_K=round(aE, 4),
                             plate_held_flat_face_difference_MPa=round(aE * abs(dT_tt) / (2 * (1 - NU)), 2),
                             cold_spot_in_large_plate_MPa=round(aE * dT_inplane / 2, 2),
                             fully_restrained_MPa=round(aE * dT_inplane / (1 - NU), 2),
                             dT_through_thickness_K=round(dT_tt, 1), dT_inplane_K=round(dT_inplane, 1)),
               allowable_MPa=ALLOW_MPA)
    (OUT / f"{name}_window_stress.json").write_text(json.dumps(res, indent=1) + "\n")
    np.savez_compressed(OUT / f"{name}_window_stress.npz", xyz_mm=Xs, s1_MPa=s1, T_K=Ts)
    for f in work.glob("job.*"):
        if f.suffix in (".dat", ".frd", ".sta", ".cvg", ".12d"):
            f.unlink(missing_ok=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    a = ap.parse_args()
    r = main(a.name)
    print(json.dumps({k: r[k] for k in ("window_flat", "whole_part_incl_sharp_edges", "temperatures_C", "analytic",
                                        "ccx")}, indent=1))
