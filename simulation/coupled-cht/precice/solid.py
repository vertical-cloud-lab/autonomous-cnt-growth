#!/usr/bin/env python3
"""CalculiX side of the preCICE pair: every solid of the cell plus the sealed recess gap, as one quadratic-tet model.

The gas is not meshed here (OpenFOAM solves it). The gas-wetted faces of the solids are the coupling interface:
CalculiX writes their Temperature and reads the gas's convective Heat-Flux, and it also carries the cavity radiation
between those same faces (gray, diffuse, ray-traced view factors from run 1's viewfactors.py), because the gas is
transparent (no participating medium). Outside: run 1's room convection and radiation, and the water coil's bands.
The heater layer follows the set-point amplitude (REQ-301's 100 C/min ramp, then a hold).

    python precice/solid.py --name heatup_byua [--level coarse] [--bare] [--t-end 1200 --dt 20] [--steady]

Writes <run>/solid/ (all.msh, solid.inp, config.yml, faces.npz, the .vwf) and <run>/solid/model.json.
"""
from __future__ import annotations

import argparse
import json
import os
import math
import subprocess
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "mesh"))
import ccx  # noqa: E402
import geometry as G  # noqa: E402
import props as P  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))   # cht/case.py's run folder
PART_MAT = {
    "CROSS": "ss304", "VP_FLANGE": "ss304", "VP_GLASS": "kodial", "VP_KOVAR": "kovar", "GV_NIPPLE": "ss304",
    "GV_ISORING": "al6061", "GV_BODY": "al6061", "GV_GATE": "al6061", "TOP_REDUCER": "ss304", "TOP_NIPPLE": "ss304",
    "TOP_BLANK": "ss304", "IN_ADAPTER": "ss304", "IN_KFRING": "al6061", "EX_ADAPTER": "ss304", "EX_KFRING": "al6061",
    "IN_COUPLING": "ss304", "EX_TEE": "ss304", "EX_CAP": "ss304", "QUARTZ_TUBE": "quartz", "TUBE_PLUG": "quartz",
    "STAGE_FLANGE": "ss304", "CONNECTOR": "peek", "POSTS": "ss304", "PLATE": "ss304", "CLAMP": "ss304",
    "SHIELD_UP": "moly_foil", "STEM": "alumina", "BUTTON": "alumina", "ELEMENT": "alumina", "CARRIER": "quartz",
    "SI": "silicon", "FOREST": "forest", "GAP": "gapgas",
}
# elastic data for the stress sub-models (E Pa, nu, alpha 1/K); makers' and handbook values, run 1's
# literature/properties.yaml where it has them
ELASTIC = {"ss304": (193e9, 0.29, 17.3e-6), "kodial": (64e9, 0.22, 5.1e-6), "kovar": (138e9, 0.317, 5.5e-6),
           "al6061": (69e9, 0.33, 23.6e-6), "alumina": (370e9, 0.22, 8.0e-6), "moly_foil": (329e9, 0.31, 5.2e-6),
           "quartz": (72e9, 0.17, 0.55e-6), "silicon": (169e9, 0.22, 2.6e-6), "peek": (3.6e9, 0.4, 47e-6),
           "forest": (1e6, 0.3, 0.0), "gapgas": (1e3, 0.0, 0.0), "sic": (410e9, 0.14, 4.0e-6),
           "moly": (329e9, 0.31, 5.2e-6), "sapphire": (345e9, 0.29, 5.3e-6)}
LEVELS = {   # quadratic tets (mm): coupon and carrier, other hot parts, mid, posts, glass, far walls
    "coarse": dict(h_sub=2.5, h_hot=3.5, h_mid=5.5, h_post=8.0, h_glass=6.0, h_far=18.0, grad=0.35),
    # for the coupled transient: fewer cavity faces (the radiation solve scales with their square)
    # (a coarser "coupled" level failed in gmsh: thin parts intersect, so the coupled run uses "coarse")
    "medium": dict(h_sub=1.8, h_hot=2.6, h_mid=4.2, h_post=6.0, h_glass=4.5, h_far=14.0, grad=0.30),
}
SIG = 5.670374419e-8


def gap_k_table(gas: dict, carrier_mat: str, L=1.35e-3):
    import cantera as ct
    gs = ct.Solution("gri30.yaml")
    gs.transport_model = "mixture-averaged"
    e1, e2 = P.EPS_IN["alumina"], P.EPS_IN[carrier_mat]
    rows = []
    for T in (300, 500, 700, 900, 1100, 1300, 1500):
        gs.TPX = T, 101325.0, {k.upper(): v for k, v in gas.items() if v > 0}
        krad = 4 * SIG * T ** 3 * L / (1 / e1 + 1 / e2 - 1)
        rows.append((gs.thermal_conductivity + krad, gs.cp_mass, gs.density, T))
    return rows


def build_mesh(level: str, bare: bool, variant: dict):
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add("solid")
    kw = dict(inlet_open=True, outlet_open=True, with_forest=not bare)
    kw.update({k: v for k, v in variant.items() if k in ("sub", "sub_dy", "btn_r", "rec_r", "carrier")})
    res = G.build(**kw)
    rec_r = variant.get("rec_r") or (G.REC_R if not variant.get("btn_r") else G.REC_R * variant["btn_r"] / G.BTN_R)
    gas, gap = [], []
    for t in res["GAS"]:
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(3, t)
        if z0 >= G.Z_FACE - G.REC_D - 1e-3 and z1 <= G.Z_FACE + 1e-3 and max(x1, -x0, y1, -y0) <= rec_r + 0.1:
            gap.append(t)
        else:
            gas.append(t)
    del res["GAS"]
    if gap:
        res["GAP"] = gap
    vol_part = {t: n for n, ts in res.items() for t in ts}
    # surfaces: interface (solid | gas), outside (one solid only), quartz cut
    gas_faces = set()
    for t in gas:
        gas_faces.update(s for _, s in gmsh.model.getBoundary([(3, t)], oriented=False))
    owners = {}
    for t, n in vol_part.items():
        for _, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            owners.setdefault(s, []).append(n)
    xc1 = -(G.C + G.AD_L + G.KF_GAP + G.CPL_L)
    groups = {"INTERFACE": [], "OUT": [], "QCUT": []}
    for s, ns in owners.items():
        if len(ns) > 1:
            continue
        if s in gas_faces:
            groups["INTERFACE"].append(s)
            continue
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
        if ns[0] == "QUARTZ_TUBE" and abs(x0 - xc1) < 1e-3 and abs(x1 - xc1) < 1e-3:
            groups["QCUT"].append(s)
        else:
            groups["OUT"].append(s)
    gmsh.model.removeEntities([(3, t) for t in gas], recursive=False)
    for n, ts in res.items():
        gmsh.model.addPhysicalGroup(3, ts, name=n)
    for g, ss in groups.items():
        gmsh.model.addPhysicalGroup(2, ss, name=g)
    fl = []
    f1 = gmsh.model.mesh.field.add("MathEval")
    gmsh.model.mesh.field.setString(
        f1, "F", f"Min({L['h_far']}, {L['h_mid']} + Max(0, Sqrt(x*x + y*y + (z+10)*(z+10)) - 30) * {L['grad']})")
    fl.append(f1)
    for names, h in ((("SI", "CARRIER", "FOREST", "GAP"), L["h_sub"]), (("BUTTON", "ELEMENT", "STEM"), L["h_hot"]),
                     (("SHIELD_UP", "CLAMP", "PLATE"), L["h_mid"]), (("POSTS", "CONNECTOR"), L["h_post"]),
                     (("VP_GLASS", "VP_KOVAR"), L["h_glass"])):
        vols = [t for n in names for t in res.get(n, [])]
        if vols:
            f = gmsh.model.mesh.field.add("Constant")
            gmsh.model.mesh.field.setNumbers(f, "VolumesList", vols)
            gmsh.model.mesh.field.setNumber(f, "VIn", h)
            gmsh.model.mesh.field.setNumber(f, "VOut", 1e3)
            gmsh.model.mesh.field.setNumber(f, "IncludeBoundary", 1)
            fl.append(f)
    fm = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fl)
    gmsh.model.mesh.field.setAsBackgroundMesh(fm)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    return nodes, elems, surfs


class SolidModel:
    def __init__(self, nodes, elems, surfs):
        self.nodes, self.elems, self.surfs = nodes, elems, surfs
        self.by_id = {eid: c for lst in elems.values() for eid, c in lst}
        self.part_of = {eid: n for n, lst in elems.items() for eid, _ in lst}
        fidx = ccx.face_index(elems)
        self.iface = sorted(ccx.surface_faces(surfs.get("INTERFACE", set()), fidx))
        self.out = sorted(ccx.surface_faces(surfs.get("OUT", set()), fidx))
        self.xyz = {n: np.asarray(v) for n, v in nodes.items()}
        # coil bands (run 1): CROSS outside at 40 and 48 mm from the center on +-x, +-y, +z
        axes = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 1), "-y": (1, -1), "+z": (2, 1)}
        self.coil = []
        RO = G.RO * 1e-3
        for eid, f in self.out:
            if self.part_of[eid] != "CROSS":
                continue
            c = self.face_center(eid, f)
            for arm, (ax, sg) in axes.items():
                rr = math.hypot(*[c[i] for i in range(3) if i != ax])
                if abs(rr - RO) > 1e-3 or c[ax] * sg <= 0:
                    continue
                if any(abs(abs(c[ax]) * 1e3 - pos) < 3.5 for pos in G.COIL_POS):
                    self.coil.append((eid, f))
                    break
        self.coil_set = set(self.coil)

    def corners(self, eid, f):
        c = self.by_id[eid]
        return [c[i] for i in ccx.TET_FACES[f]]

    def face_center(self, eid, f):
        return np.mean([self.xyz[n] for n in self.corners(eid, f)], axis=0)

    def face_area(self, eid, f):
        p = np.array([self.xyz[n] for n in self.corners(eid, f)])
        return 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))

    def export_faces(self, path: Path):
        """Cavity faces in CalculiX's load order (element, then label), in mm, normals into the gas."""
        faces = self.iface
        corners = [self.corners(e, f) for e, f in faces]
        ids = sorted({n for c in corners for n in c})
        pos = {n: i for i, n in enumerate(ids)}
        verts = np.array([self.xyz[n] * 1e3 for n in ids])
        tri = np.array([[pos[n] for n in c] for c in corners])
        p0, p1, p2 = verts[tri[:, 0]], verts[tri[:, 1]], verts[tri[:, 2]]
        cr = np.cross(p1 - p0, p2 - p0)
        area = 0.5 * np.linalg.norm(cr, axis=1)
        normals = -cr / (2 * area)[:, None]
        np.savez(path, verts=verts, faces=tri, normals=normals, area=area,
                 eid=np.array([e for e, _ in faces]), face=np.array([f for _, f in faces]),
                 part=np.array([self.part_of[e] for e, _ in faces]))
        return len(faces)


def write_deck(d: Path, m: SolidModel, spec: dict, vwf: str | None):
    T_set = spec["T_set_C"] + 273.15
    T_room, T_water = 295.15, 293.15
    carrier_mat = spec.get("carrier", "quartz")
    pm = dict(PART_MAT, CARRIER=carrier_mat)
    ccx.write_mesh(d / "all.msh", m.nodes, m.elems)
    gp = P.COIL_GP[spec.get("coil", "bare")]
    gtot = 1.0 / (1.0 / gp + 1.0 / P.coil_water_side()) if gp > 0 else 0.0
    coil_area = sum(m.face_area(e, f) for e, f in m.coil)
    h_coil = 10 * gtot * 2 * math.pi * G.RO * 1e-3 / coil_area if coil_area else 0.0
    with open(d / "solid.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=all.msh\n")
        ccx.write_nset(fh, "NELEM", [n for _, c in m.elems["ELEMENT"] for n in c])
        ccx.write_nset(fh, "Ninterface", ccx.face_nodes(m.by_id, m.iface))
        fh.write("*SURFACE, NAME=Sinterface\n")
        for e, f in m.iface:
            fh.write(f"{e}, S{f}\n")
        fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
        used = sorted(set(pm[p] for p in m.elems))
        for mname in used:
            fh.write(f"*MATERIAL, NAME={mname.upper()}\n*CONDUCTIVITY\n")
            if mname == "gapgas":
                rows = gap_k_table(spec["gas"], carrier_mat)
                for k, cp, rho, T in rows:
                    fh.write(f"{k:.6g}, {T}\n")
                fh.write("*SPECIFIC HEAT\n")
                for k, cp, rho, T in rows:
                    fh.write(f"{cp:.6g}, {T}\n")
                fh.write(f"*DENSITY\n{rows[3][2]:.6g}\n")
            else:
                M = P.MAT[mname]
                for k, T in zip(M["k"], (300.0, 800.0, 1200.0)):
                    fh.write(f"{k:.6g}, {T}\n")
                fh.write("*SPECIFIC HEAT\n")
                for cp, T in zip(M["cp"], (300.0, 800.0, 1200.0)):
                    fh.write(f"{cp:.6g}, {T}\n")
                fh.write(f"*DENSITY\n{M['rho']}\n")
            E, nu, al = ELASTIC[mname]
            fh.write(f"*ELASTIC\n{E:.6g}, {nu}\n*EXPANSION, ZERO=295.15\n{al:.6g}\n")
        for part in m.elems:
            fh.write(f"*SOLID SECTION, ELSET=E_{part}, MATERIAL={pm[part].upper()}\n")
        fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {spec.get('T_init', T_room)}\n")
        if spec.get("init_file"):
            fh.write(f"*INCLUDE, INPUT={spec['init_file']}\n")
        amp = spec.get("amplitude")
        if amp:
            fh.write("*AMPLITUDE, NAME=AHEAT\n")
            for t, v in amp:
                fh.write(f"{t:.6g}, {v:.6g}\n")
        if spec.get("steady"):
            # steady two-way: each increment is one steady solve with the gas's latest heat flux (one coupling
            # window of pseudo-time; serial-explicit coupling makes the windows a fixed-point iteration)
            fh.write(f"*STEP, INC=1000\n*HEAT TRANSFER, STEADY STATE, DIRECT\n{spec.get('dt', 1.0)}, {spec.get('t_end', 1.0)}\n")
        else:
            fh.write(f"*STEP, INC=100000\n*HEAT TRANSFER, DIRECT\n{spec['dt']}, {spec['t_end']}\n")
        if amp:
            fh.write("*BOUNDARY, AMPLITUDE=AHEAT\nNELEM, 11, 11, 1.0\n")
        else:
            fh.write(f"*BOUNDARY\nNELEM, 11, 11, {T_set:.3f}\n")
        # coupled faces: the adapter overwrites these fluxes with the gas's convective flux every time window
        fh.write("*DFLUX\n")
        for e, f in m.iface:
            fh.write(f"{e}, S{f}, 0.0\n")
        if spec.get("films"):            # one-way variant: fixed film coefficients on the coupled faces
            fh.write(f"*INCLUDE, INPUT={spec['films']}\n")
        fh.write("*FILM\n")
        for e, f in m.out:
            if (e, f) in m.coil_set and h_coil > 0:
                fh.write(f"{e}, F{f}, {T_water}, {h_coil:.6g}\n")
            else:
                fh.write(f"{e}, F{f}, {T_room}, 6.0\n")
        fh.write("*RADIATE\n")
        for e, f in m.out:
            fh.write(f"{e}, R{f}, {T_room}, {P.EPS_OUT.get(pm[m.part_of[e]], 0.3)}\n")
        for e, f in m.iface:
            fh.write(f"{e}, R{f}CR, {T_room}, {P.EPS_IN.get(pm[m.part_of[e]], 0.5)}\n")
        if vwf:
            fh.write(f"*VIEWFACTOR, READ, INPUT={vwf}\n")
        fh.write("*NODE PRINT, NSET=NELEM, TOTALS=ONLY\nRFL\n")
        fh.write(f"*NODE FILE, FREQUENCY={spec.get('out_every', 1)}\nNT\n*END STEP\n")
    return dict(h_coil=h_coil, coil_faces=len(m.coil), coil_area_m2=coil_area)


def make(name: str, level="coarse", bare=True, variant=None, spec=None, rays=2000, vwf_from=None):
    d = RUNS / name / "solid"
    d.mkdir(parents=True, exist_ok=True)
    nodes, elems, surfs = build_mesh(level, bare, variant or {})
    m = SolidModel(nodes, elems, surfs)
    n = m.export_faces(d / "faces.npz")
    vwf = d / "cavity.vwf"
    src = RUNS / vwf_from / "solid" if vwf_from else None
    if src and not vwf.exists() and (src / "cavity.vwf").exists():
        # the same mesh gives the same faces: reuse the other run's view factors if the face sets match exactly
        a, b = np.load(d / "faces.npz"), np.load(src / "faces.npz")
        if all(np.array_equal(a[k], b[k]) for k in a.files if k in b.files) and set(a.files) == set(b.files):
            os.link(src / "cavity.vwf", vwf) if os.stat(src).st_dev == os.stat(d).st_dev else None
            if not vwf.exists():
                import shutil
                shutil.copy(src / "cavity.vwf", vwf)
            if (src / "vwf.json").exists():
                (d / "vwf.json").write_text((src / "vwf.json").read_text())
    if not vwf.exists():
        r = subprocess.run([sys.executable, str(HERE / "viewfactors.py"), "--faces", str(d / "faces.npz"), "--out",
                            str(vwf), "--rays", str(rays), "--open", "--ccx-version", "2.20", "--json", str(d / "vwf.json")],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-2000:])
    info = write_deck(d, m, spec, vwf.name)
    info.update(nodes=len(nodes), elements=sum(len(v) for v in elems.values()), interface_faces=n,
                interface_nodes=len(ccx.face_nodes(m.by_id, m.iface)), out_faces=len(m.out),
                parts={k: len(v) for k, v in elems.items()})
    (d / "config.yml").write_text(
        "participants:\n    Solid:\n        interfaces:\n"
        "        - nodes-mesh: Solid-Nodes\n          patch: interface\n          write-data: [Temperature]\n"
        "        - faces-mesh: Solid-Faces\n          patch: interface\n          read-data: [Heat-Flux]\n"
        "precice-config-file: ../precice-config.xml\n")
    (d / "model.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--level", default="coarse")
    ap.add_argument("--bare", action="store_true")
    ap.add_argument("--spec", default="{}")
    a = ap.parse_args()
    spec = dict(T_set_C=950.0, gas={"H2": 500, "C2H4": 700}, dt=20.0, t_end=1200.0)
    spec.update(json.loads(a.spec))
    print(json.dumps(make(a.name, a.level, a.bare, spec.get("variant"), spec), indent=1))
