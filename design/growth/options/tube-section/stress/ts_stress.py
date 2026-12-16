#!/usr/bin/env python3
"""Stress in each candidate growth section's fused quartz with CalculiX (issue 84, tube-section study).

Load cases (each a separate static run, linear elastic, so they add):
- vacuum: the tube pumped down, 1 atm (0.101325 MPa) on every outside face, nothing inside (a leak check or a
  pump-and-purge; also the worst case if the inner gate opens onto the pumped load lock);
- overpressure: 0.1 MPa (1 bar gauge) on every inside face; scale to the relief's set point;
- thermal: the section's own coupled heat-flow case (ts_case.py) at PR 89's window center, its tube temperatures
  mapped onto this mesh (one way), stress-free at a uniform temperature;
- thermal + vacuum: the sum, for pumping while hot.

Model: the growth section's quartz only, the half y >= 0 (the camera axis is in that half; the loads are symmetric
in y), C3D10 quadratic tets (1 mm at the window and corners, 0.5 mm at rect's small corner radii, 2.5 mm elsewhere).
Supports: the symmetry plane held in y; one node on the plane at the -x end held in x and z, one at the +x end held
in z, so the tube is free to grow and nothing is held twice (as options/c_window_stress.py). Fused quartz: E 72.7
GPa, Poisson 0.17, CTE 0.55e-6/K (GE 214 class; options/c_window_stress.py). Allowable: Momentive's design tension
for fused quartz, 6.8 MPa (1,000 psi; sustained load), and its tensile strength, 48 MPa (7,000 psi; short events).

    python ts_stress.py rrect [--thermal-case ts_rrect_Tf750_Q1500_r1.4_poff]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CHT = REPO / "simulation" / "coupled-cht"
for p in (str(CHT / "cht"), str(CHT / "precice"), str(CHT / "options"), str(HERE.parent / "cht")):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402

OUT = HERE / "out"
E, NU, ALPHA, T_REF = 72.7e9, 0.17, 0.55e-6, 295.15
P_ATM = 0.101325e6
P_OVER = 0.1e6
ALLOW_DESIGN, ALLOW_STRENGTH = 6.8, 48.0
FINE_X = 40.0  # mm: every refinement box lies within |x| <= 40 mm
RO, RI = 25.0, 22.0
SLOT_X, SLOT_Z, SLOT_ZC = 24.0, 16.0, -4.0
DFLAT = dict(y_out=22.5, y_in=19.5, half_len=20.0)
SQ = dict(half=25.0, wall=3.0, length=70.0)
RECT = dict(half=25.0, wall=3.0, r_out=3.5)
RRECT = dict(half=25.0, wall=3.0, r_out=12.0)
XLEN = {"round_slots": 60.0, "dflat": 60.0, "sq_fused": 75.0, "rect": 110.0, "rrect": 110.0}


def rsq(x0, x1, half, r):
    """Rounded-square prism along x (OCC), returns volume tags."""
    occ = gmsh.model.occ
    L = x1 - x0
    b = occ.addBox(x0, -half, -half, L, 2 * half, 2 * half)
    if r <= 0:
        return [b]
    cut = [(3, occ.addBox(x0 - 1, min(sy * (half - r), sy * half), min(sz * (half - r), sz * half), L + 2, r, r))
           for sy in (1, -1) for sz in (1, -1)]
    out, _ = occ.cut([(3, b)], cut)
    cyl = [(3, occ.addCylinder(x0, sy * (half - r), sz * (half - r), L, 0, 0, r)) for sy in (1, -1) for sz in (1, -1)]
    f, _ = occ.fuse(out, cyl)
    return [t for d, t in f]


def inside_outer(sec, x, y, z):
    r = math.hypot(y, z)
    if sec == "round_slots":
        return r < RO
    if sec == "dflat":
        return r < RO and (abs(x) > DFLAT["half_len"] or abs(y) < DFLAT["y_out"])
    if sec in ("rect", "rrect"):
        P = RECT if sec == "rect" else RRECT
        return _in_rsq(y, z, P["half"], P["r_out"])
    if sec == "sq_fused":
        return (abs(x) <= SQ["length"] / 2 and abs(y) < SQ["half"] and abs(z) < SQ["half"]) or r < RO
    raise ValueError(sec)


def inside_bore(sec, x, y, z):
    r = math.hypot(y, z)
    if sec == "round_slots":
        return r < RI
    if sec == "dflat":
        return r < RI and (abs(x) > DFLAT["half_len"] or abs(y) < DFLAT["y_in"])
    if sec in ("rect", "rrect"):
        P = RECT if sec == "rect" else RRECT
        return _in_rsq(y, z, P["half"] - P["wall"], max(P["r_out"] - P["wall"], 0.5))
    if sec == "sq_fused":
        h = SQ["half"] - SQ["wall"]
        return (abs(x) < SQ["length"] / 2 - SQ["wall"] and abs(y) < h and abs(z) < h) or r < RI
    raise ValueError(sec)


def _in_rsq(y, z, half, r):
    ay, az = abs(y), abs(z)
    if ay > half or az > half:
        return False
    if ay > half - r and az > half - r:
        return math.hypot(ay - (half - r), az - (half - r)) < r
    return True


def build(sec: str, h_win=1.0, h_far=2.5, h_corner=None):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ = gmsh.model.occ
    X = XLEN[sec]
    if sec == "round_slots":
        o = occ.addCylinder(-X, 0, 0, 2 * X, 0, 0, RO)
        i = occ.addCylinder(-X - 1, 0, 0, 2 * X + 2, 0, 0, RI)
        body, _ = occ.cut([(3, o)], [(3, i)])
    elif sec == "dflat":
        h = DFLAT["half_len"]
        rings = []
        for a, b in ((-X, -h), (h, X)):
            o = occ.addCylinder(a, 0, 0, b - a, 0, 0, RO)
            i = occ.addCylinder(a - 1, 0, 0, b - a + 2, 0, 0, RI)
            r_, _ = occ.cut([(3, o)], [(3, i)])
            rings += r_
        o = occ.addCylinder(-h, 0, 0, 2 * h, 0, 0, RO)
        ob = occ.addBox(-h - 1, -DFLAT["y_out"], -RO - 1, 2 * h + 2, 2 * DFLAT["y_out"], 2 * RO + 2)
        o2, _ = occ.intersect([(3, o)], [(3, ob)])
        i = occ.addCylinder(-h - 1, 0, 0, 2 * h + 2, 0, 0, RI)
        ib = occ.addBox(-h - 2, -DFLAT["y_in"], -RI - 1, 2 * h + 4, 2 * DFLAT["y_in"], 2 * RI + 2)
        i2, _ = occ.intersect([(3, i)], [(3, ib)])
        w, _ = occ.cut(o2, i2)
        body, _ = occ.fuse(rings, w)
    elif sec in ("rect", "rrect"):
        P = RECT if sec == "rect" else RRECT
        o = rsq(-X, X, P["half"], P["r_out"])
        i = rsq(-X - 1, X + 1, P["half"] - P["wall"], max(P["r_out"] - P["wall"], 0.5))
        body, _ = occ.cut([(3, t) for t in o], [(3, t) for t in i])
    elif sec == "sq_fused":
        L, H, W = SQ["length"], SQ["half"], SQ["wall"]
        outer = occ.addBox(-L / 2, -H, -H, L, 2 * H, 2 * H)
        stubs = [occ.addCylinder(a, 0, 0, b - a, 0, 0, RO) for a, b in ((-X, -L / 2), (L / 2, X))]
        bdy, _ = occ.fuse([(3, outer)], [(3, s) for s in stubs])
        inner = occ.addBox(-L / 2 + W, -(H - W), -(H - W), L - 2 * W, 2 * (H - W), 2 * (H - W))
        bore = occ.addCylinder(-X - 1, 0, 0, 2 * X + 2, 0, 0, RI)
        body, _ = occ.cut(bdy, [(3, inner), (3, bore)])
    big = occ.addBox(-X - 5, 0.0, -40, 2 * X + 10, 40, 80)
    body, _ = occ.intersect(body, [(3, big)])
    occ.synchronize()
    vols = [t for d, t in body]
    gmsh.model.addPhysicalGroup(3, vols, name="QUARTZ")
    # classify boundary faces
    groups = {"OUTER": [], "INNER": [], "SYM": [], "END": []}
    for d, s in gmsh.model.getBoundary([(3, v) for v in vols], oriented=False, combined=True):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if abs(y0) < 1e-6 and abs(y1) < 1e-6:
            groups["SYM"].append(s)
            continue
        if (abs(x0 + X) < 1e-6 and abs(x1 + X) < 1e-6) or (abs(x0 - X) < 1e-6 and abs(x1 - X) < 1e-6):
            groups["END"].append(s)
            continue
        c = occ.getCenterOfMass(2, s)
        uv = gmsh.model.getParametrization(2, s, list(c))
        n = gmsh.model.getNormal(s, uv)
        n = np.array(n) / np.linalg.norm(n)
        cp = np.array(gmsh.model.getClosestPoint(2, s, list(c))[0])
        side = None
        for sgn in (1, -1):
            q = cp + sgn * 0.05 * n
            glass = inside_outer(sec, *q) and not inside_bore(sec, *q)
            if not glass:
                side = "INNER" if inside_bore(sec, *q) else "OUTER"
        groups[side or "OUTER"].append(s)
    for k, v in groups.items():
        if v:
            gmsh.model.addPhysicalGroup(2, v, name=k)
    # mesh size: fine at the window and the corners, coarse far away
    fl = []

    def boxf(h, b):
        f = gmsh.model.mesh.field.add("Box")
        gmsh.model.mesh.field.setNumber(f, "VIn", h)
        gmsh.model.mesh.field.setNumber(f, "VOut", h_far)
        for k, v in zip(("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax"), b):
            gmsh.model.mesh.field.setNumber(f, k, v)
        gmsh.model.mesh.field.setNumber(f, "Thickness", 4.0)
        fl.append(f)
    boxf(h_win, (-SLOT_X / 2 - 8, SLOT_X / 2 + 8, 10, 26, SLOT_ZC - SLOT_Z / 2 - 8, SLOT_ZC + SLOT_Z / 2 + 8))
    hc = h_corner or (0.5 if sec == "rect" else h_win)
    if sec in ("rect", "rrect", "sq_fused"):
        boxf(hc, (-40, 40, 10, 26, 10, 26))
        boxf(hc, (-40, 40, 10, 26, -26, -10))
    if sec == "sq_fused":
        for sx in (-1, 1):
            a, b = sorted((sx * (SQ["length"] / 2 - SQ["wall"] - 2), sx * (SQ["length"] / 2 + 2)))
            boxf(h_win, (a, b, 0, 26, -26, 26))
    if sec == "dflat":
        for sx in (-1, 1):
            a, b = sorted((sx * (DFLAT["half_len"] - 3), sx * (DFLAT["half_len"] + 3)))
            boxf(h_win, (a, b, 15, 26, -15, 15))
    fm = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(fm)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 16)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    return nodes, elems, surfs


def tube_points(case: Path):
    from case import read_boundary
    from c_post import cell_data
    from post import latest_time, n_cells, patch_geom, read_field
    t = latest_time(case)
    C, V, T = cell_data(case, t, "tube")
    mesh = case / "constant" / "tube" / "polyMesh"
    _, bf = read_field(case / t / "tube" / "T", n_cells(mesh))
    pts, vals = [C], [T]
    for p in read_boundary(mesh):
        if p not in bf:
            continue
        c = patch_geom(mesh, p)[0]
        v = bf[p]
        v = np.full(len(c), v) if np.isscalar(v) else np.asarray(v)
        if len(v) == len(c):
            pts.append(c)
            vals.append(v)
    return np.vstack(pts), np.concatenate(vals)


def principal_max(S: dict):
    sid = np.array(sorted(S))
    St = np.array([S[i][:6] for i in sid])
    return sid, St


def s1_of(St):
    M = np.zeros((len(St), 3, 3))
    M[:, 0, 0], M[:, 1, 1], M[:, 2, 2] = St[:, 0], St[:, 1], St[:, 2]
    M[:, 0, 1] = M[:, 1, 0] = St[:, 3]
    M[:, 1, 2] = M[:, 2, 1] = St[:, 4]
    M[:, 0, 2] = M[:, 2, 0] = St[:, 5]
    return np.linalg.eigvalsh(M)[:, -1] / 1e6


def run_case(sec, work, nodes, elems, surfs, load, T_nodes=None):
    work.mkdir(parents=True, exist_ok=True)
    ids = np.array(sorted(nodes))
    X = np.array([nodes[i] for i in ids]) * 1e3
    ccx.write_mesh(work / "mesh.inp", nodes, elems)
    fidx = ccx.face_index(elems)
    sym = ids[np.abs(X[:, 1]) < 1e-6]
    on = X[np.abs(X[:, 1]) < 1e-6]
    zref = RO
    n1 = int(sym[np.argmin(on[:, 0] + 1e-3 * np.abs(np.abs(on[:, 2]) - zref))])
    n2 = int(sym[np.argmax(on[:, 0] - 1e-3 * np.abs(np.abs(on[:, 2]) - zref))])
    with open(work / "job.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=mesh.inp\n")
        ccx.write_nset(fh, "NSYM", sym)
        ccx.write_nset(fh, "NFIX1", [n1])
        ccx.write_nset(fh, "NFIX2", [n2])
        fh.write(f"*MATERIAL, NAME=QUARTZ\n*ELASTIC\n{E:.6e}, {NU}\n*EXPANSION, ZERO={T_REF}\n{ALPHA:.4e}\n"
                 f"*SOLID SECTION, ELSET=E_QUARTZ, MATERIAL=QUARTZ\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\n")
        for i in ids:
            fh.write(f"{i}, {T_REF}\n")
        fh.write("*BOUNDARY\nNSYM, 2, 2\nNFIX1, 1, 1\nNFIX1, 3, 3\nNFIX2, 3, 3\n*STEP\n*STATIC\n")
        if load in ("vacuum", "overpressure"):
            grp, p = ("OUTER", P_ATM) if load == "vacuum" else ("INNER", P_OVER)
            faces = ccx.surface_faces(surfs[grp], fidx)
            fh.write("*DLOAD\n")
            for eid, f in faces:
                fh.write(f"{eid}, P{f}, {p:.6e}\n")
        fh.write("*TEMPERATURE\n")
        if T_nodes is not None:
            for i, v in zip(ids, T_nodes):
                fh.write(f"{i}, {v:.3f}\n")
        else:
            fh.write(f"NALL, {T_REF}\n")
        fh.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
    info = ccx.run_ccx(work / "job.inp", threads=1, timeout=3600)
    frd = ccx.read_frd(work / "job.frd", fields=("STRESS", "DISP"))
    sid, St = principal_max(frd["STRESS"][-1][1])
    D = frd["DISP"][-1][1]
    did = np.array(sorted(D))
    U = np.array([D[i][:3] for i in did]) * 1e3
    for f in work.glob("job.*"):
        if f.suffix in (".frd", ".dat", ".sta", ".cvg", ".12d"):
            f.unlink(missing_ok=True)
    return sid, St, U, info


def regions(sec, Xs):
    """Masks over the nodes: the camera's field on the window, the window's slot area, corners, joints."""
    x, y, z = Xs[:, 0], Xs[:, 1], Xs[:, 2]
    r = np.hypot(y, z)
    m = {}
    m["camera_field"] = (np.abs(x) <= 7.1) & (z >= -9.3) & (z <= 1.3) & (y > 12)
    m["slot_area"] = (np.abs(x) <= SLOT_X / 2) & (np.abs(z - SLOT_ZC) <= SLOT_Z / 2) & (y > 12)
    if sec in ("rect", "rrect", "sq_fused"):
        c = (np.abs(y) > 15) & (np.abs(z) > 15)
        if sec == "sq_fused":
            c &= np.abs(x) < SQ["length"] / 2
        m["corners"] = c
    if sec == "sq_fused":
        m["end_walls_and_joints"] = (np.abs(np.abs(x) - SQ["length"] / 2) < SQ["wall"] + 2.0)
    if sec == "dflat":
        m["window_joints"] = (np.abs(np.abs(x) - DFLAT["half_len"]) < 3.0) | ((np.abs(x) < DFLAT["half_len"]) & (np.abs(z) > 9.0) & (r > 19))
    return m


def main(sec: str, thermal_case: str | None, h_corner: float | None = None):
    OUT.mkdir(parents=True, exist_ok=True)
    nodes, elems, surfs = build(sec, h_corner=h_corner)
    ids = np.array(sorted(nodes))
    Xn = np.array([nodes[i] for i in ids]) * 1e3
    res = dict(section=sec, mesh=dict(nodes=len(nodes), elements=sum(len(v) for v in elems.values()), type="C3D10",
                                      half_model=True, x_extent_mm=XLEN[sec], h_corner_mm=h_corner),
               material=dict(E_GPa=E / 1e9, nu=NU, cte_per_K=ALPHA), allowable_MPa=dict(design=ALLOW_DESIGN,
                                                                                        strength=ALLOW_STRENGTH),
               faces={k: len(v) for k, v in surfs.items()}, fine_mesh_x_mm=FINE_X, cases={})
    stresses = {}
    loads = ["vacuum", "overpressure"]
    Tn = None
    if thermal_case:
        sys.path.insert(0, str(HERE.parent / "cht"))
        import ts_case as TC
        P, Tv = tube_points(TC.CC.RUNS / thermal_case)
        sel = np.abs(P[:, 0]) * 1e3 < XLEN[sec] + 15
        lin, near = LinearNDInterpolator(P[sel] * 1e3, Tv[sel]), NearestNDInterpolator(P[sel] * 1e3, Tv[sel])
        Tn = lin(Xn)
        miss = np.isnan(Tn)
        Tn[miss] = near(Xn[miss])
        loads.append("thermal")
        res["thermal_case"] = thermal_case
        res["mapped_T_C"] = [round(float(Tn.min() - 273.15), 1), round(float(Tn.max() - 273.15), 1)]
    for load in loads:
        sid, St, U, info = run_case(sec, OUT / "ccx" / sec / load, nodes, elems, surfs, load,
                                    Tn if load == "thermal" else None)
        stresses[load] = (sid, St)
        res["cases"][load] = dict(ccx_seconds=info["seconds"], max_displacement_um=round(float(np.abs(U).max()) * 1e3, 2))
    if "thermal" in stresses:
        stresses["thermal+vacuum"] = (stresses["thermal"][0], stresses["thermal"][1] + stresses["vacuum"][1])
        res["cases"]["thermal+vacuum"] = {}
    for load, (sid, St) in stresses.items():
        s1 = s1_of(St)
        Xs = np.array([nodes[i] for i in sid]) * 1e3
        stats(sec, load, Xs, s1, res["cases"][load])
        np.savez_compressed(OUT / f"{sec}_{load.replace('+', '_')}_s1.npz", xyz_mm=Xs, s1_MPa=s1)
    (OUT / f"{sec}.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def stats(sec, load, Xs, s1, r):
    """Largest tension overall, within the fine mesh (|x| <= FINE_X; past it the elements grow to 2.5 mm, about one
    through the wall, and a peak there is the mesh's, not the glass's) and in each region."""
    i = int(np.argmax(s1))
    r["max_principal_MPa"] = round(float(s1[i]), 2)
    r["at_mm"] = [round(float(v), 1) for v in Xs[i]]
    fine = np.abs(Xs[:, 0]) <= FINE_X
    j = int(np.argmax(np.where(fine, s1, -1e9)))
    gov = float(s1[j])
    r["fine_mesh_max_MPa"] = round(gov, 2)
    r["fine_mesh_at_mm"] = [round(float(v), 1) for v in Xs[j]]
    for k, mk in regions(sec, Xs).items():
        mk = mk & fine
        if mk.any():
            j = np.argmax(np.where(mk, s1, -1e9))
            r[f"{k}_max_MPa"] = round(float(s1[j]), 2)
            r[f"{k}_at_mm"] = [round(float(v), 1) for v in Xs[j]]
    if load == "vacuum":
        r["margin_design"] = round(ALLOW_DESIGN / gov, 2) if gov > 0.01 else None  # None: compressive only
    if load == "overpressure":
        r["allowable_gauge_kPa_at_design"] = round(ALLOW_DESIGN / gov * P_OVER / 1e3, 1)


def repost(sec):
    """Recompute the statistics of a finished section from its saved stress fields, without solving again."""
    res = json.loads((OUT / f"{sec}.json").read_text())
    for load, r in res["cases"].items():
        z = np.load(OUT / f"{sec}_{load.replace('+', '_')}_s1.npz")
        keep = {k: r[k] for k in ("ccx_seconds", "max_displacement_um") if k in r}
        r.clear()
        r.update(keep)
        stats(sec, load, z["xyz_mm"], z["s1_MPa"], r)
    res["fine_mesh_x_mm"] = FINE_X
    (OUT / f"{sec}.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("section", choices=list(XLEN))
    ap.add_argument("--thermal-case", default="")
    ap.add_argument("--h-corner", type=float, default=None,
                    help="element size at the corners, mm (default 0.5 for rect, which needs more memory than the runner has)")
    ap.add_argument("--repost", action="store_true", help="recompute statistics from the saved fields only")
    a = ap.parse_args()
    if a.repost:
        print(json.dumps(repost(a.section)["cases"], indent=1))
        raise SystemExit(0)
    r = main(a.section, a.thermal_case or None, a.h_corner)
    print(json.dumps({k: r[k] for k in ("mesh", "faces", "cases")}, indent=1))
