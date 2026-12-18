#!/usr/bin/env python3
"""Option C, CalculiX side of the preCICE pair: the growth zone's solids (quartz tube with its square window
section, quartz sled, quartz carrier, Si coupon) as one quadratic-tet model, from the same gmsh geometry as the
OpenFOAM mesh (options/c_mesh.py build()), x from -250 to +250 mm.

Built like ping J's precice/solid.py (the cold-wall cell's CalculiX participant), with option C's boundaries
(options/c_case.py):
- the gas-wetted faces of the solids are the coupling interface: CalculiX writes their temperature, reads the gas's
  conductive heat flux (OpenFOAM, transparent gas), and carries the cavity radiation between them (gray, diffuse,
  ray-traced view factors from precice/viewfactors.py, quartz 0.75, silicon 0.65); the open tube ends at x = +-250
  see the room;
- outside the round tube, per band of the furnace profile (c_mesh.py's patches): radiation to the heater channel's
  wall with the concentric-cylinder effective emissivity and conduction across the 5 mm air gap, both to the
  channel's local temperature (c_gas1d.py's cos^2 profile). In a heat-up or cool-down each band's channel
  temperature follows its own amplitude, T_ch(x, t) = T_room + (T_ch(x) - T_room) r(t), and the gap's conductance
  follows the air's conductivity at that temperature;
- the slot's outside (the window flat behind the furnace's viewing slot): radiation (0.75) and 3 W/m2 K to the room
  at 300 K; outside the furnace body (|x| > 220 mm): 6 W/m2 K and radiation to the room; the tube's cut ends
  adiabatic.

    python options/transient-c/csolid.py --name tc_test --spec '{"T_set_C": 750}'
Writes <CHT_RUNS>/<name>/solid/ (all.msh, solid.inp, config.yml, faces.npz, cavity.vwf, model.json, nodes.npz).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent            # options/transient-c
OPT = HERE.parent
ROOT = OPT.parent                                 # simulation/coupled-cht
for p in (str(ROOT), str(ROOT / "precice"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402
import props as P  # noqa: E402
import c_mesh as CM  # noqa: E402
import c_gas1d as G1  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
T_ROOM = 295.15
SIGMA = 5.670374419e-8
MAT = {"TUBE": "quartz", "SLED": "quartz", "CARRIER": "quartz", "COUPON": "silicon"}
EPS_IN = {"quartz": P.EPS_IN["quartz"], "silicon": P.EPS_IN["silicon"]}
# elastic data for the stress sub-models (E Pa, nu, alpha 1/K), as precice/solid.py
ELASTIC = {"quartz": (72e9, 0.17, 0.55e-6), "silicon": (169e9, 0.22, 2.6e-6)}
LEVELS = {   # quadratic tets (mm): coupon, carrier, sled, tube within 40 mm of the coupon, tube far, grading per mm beyond
    "coarse": dict(h_coupon=2.5, h_carrier=3.5, h_sled=6.0, h_tube=6.0, h_far=18.0, grad=0.08),
    "medium": dict(h_coupon=1.4, h_carrier=1.8, h_sled=2.8, h_tube=3.2, h_far=8.5, grad=0.035),
}
R_CH = 0.030                                      # heater channel bore radius (m), params.yaml


def classify_outside(s: int, part: str) -> str:
    """Outside patch name of a solid face that touches no other volume (c_mesh.make's rules)."""
    eps = 1e-3
    x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, s)
    if part != "TUBE":
        raise SystemExit(f"{part} face {s} on the outside: only the tube may be")
    if (abs(x0 - CM.X0) < eps and abs(x1 - CM.X0) < eps) or (abs(x0 - CM.X1) < eps and abs(x1 - CM.X1) < eps):
        return "tube_cut"
    xc = 0.5 * (x0 + x1)
    if abs(abs(y0) - CM.SQ_H) < eps and abs(y1 - y0) < eps and abs(x0 + CM.SLOT_X / 2) < eps \
            and abs(x1 - CM.SLOT_X / 2) < eps and abs(z0 - (CM.SLOT_ZC - CM.SLOT_Z / 2)) < eps \
            and abs(z1 - (CM.SLOT_ZC + CM.SLOT_Z / 2)) < eps:
        return "slot"
    if abs(xc) <= CM.SQ_L / 2 + eps:
        return "flat_out"
    return CM.band_name(xc)


def build_mesh(level: str):
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add("csolid")
    res = CM.build()
    gas = res.pop("GAS")
    vol_part = {t: n for n, ts in res.items() for t in ts}
    gas_faces = set()
    for t in gas:
        gas_faces.update(s for _, s in gmsh.model.getBoundary([(3, t)], oriented=False))
    owners: dict[int, list[str]] = {}
    for t, n in vol_part.items():
        for _, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            owners.setdefault(s, []).append(n)
    groups: dict[str, list[int]] = {"INTERFACE": []}
    band_x: dict[str, list[float]] = {}
    for s, ns in owners.items():
        if len(ns) > 1:
            continue
        if s in gas_faces:
            groups["INTERFACE"].append(s)
            continue
        nm = classify_outside(s, ns[0])
        groups.setdefault(nm, []).append(s)
        if nm.startswith("tp"):
            x0, _, _, x1, _, _ = gmsh.model.getBoundingBox(2, s)
            band_x.setdefault(nm, []).extend([x0, x1])
    gmsh.model.removeEntities([(3, t) for t in gas], recursive=False)
    for n, ts in res.items():
        gmsh.model.addPhysicalGroup(3, ts, name=n)
    for g, ss in groups.items():
        gmsh.model.addPhysicalGroup(2, ss, name=g)
    fl = []
    f1 = gmsh.model.mesh.field.add("MathEval")
    gmsh.model.mesh.field.setString(f1, "F", f"Min({L['h_far']}, {L['h_tube']} + Max(0, Abs(x) - 40) * {L['grad']})")
    fl.append(f1)
    for names, h in ((("COUPON",), L["h_coupon"]), (("CARRIER",), L["h_carrier"]), (("SLED",), L["h_sled"])):
        vols = [t for n in names for t in res.get(n, [])]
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
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 10)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.4)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.setOrder(2)
    nodes, elems, surfs = ccx.gmsh_tets(gmsh, scale=1e-3)
    gmsh.finalize()
    band_x = {k: [min(v), max(v)] for k, v in band_x.items()}
    return nodes, elems, surfs, band_x


class Model:
    def __init__(self, nodes, elems, surfs):
        self.nodes, self.elems, self.surfs = nodes, elems, surfs
        self.by_id = {eid: c for lst in elems.values() for eid, c in lst}
        self.part_of = {eid: n for n, lst in elems.items() for eid, _ in lst}
        fidx = ccx.face_index(elems)
        self.patch_faces = {name: sorted(ccx.surface_faces(tris, fidx)) for name, tris in surfs.items()}
        self.iface = self.patch_faces.get("INTERFACE", [])
        self.xyz = {n: np.asarray(v) for n, v in nodes.items()}

    def corners(self, eid, f):
        c = self.by_id[eid]
        return [c[i] for i in ccx.TET_FACES[f]]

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


def channel_T(name: str, band_x: dict, T_set_K: float) -> float:
    if name == "flat_out":
        return T_set_K
    x0, x1 = band_x[name]
    T, _ = G1.channel(np.array([0.5 * (x0 + x1)]), None, T_set_K)
    return float(T[0])


def k_air(T):
    return G1.air(np.asarray(T, float))[0]


def ramp_profile(spec: dict) -> list[tuple[float, float]]:
    """r(t) from 0 (room) to 1 (set point): 'hold' (always 1), 'ramp' (heat-up at ramp_C_per_min from T_init, then
    hold), or 'cool' (the furnace switched off: channel decays toward the room with time constant tau_cool_s)."""
    mode = spec.get("furnace", "hold")
    T_set = spec["T_set_C"] + 273.15
    if mode == "hold":
        return [(0.0, 1.0), (1e6, 1.0)]
    if mode == "ramp":
        T0 = spec.get("T_init", T_ROOM)
        r0 = (T0 - T_ROOM) / (T_set - T_ROOM)
        t1 = (T_set - T0) / (spec.get("ramp_C_per_min", 20.0) / 60.0)
        return [(0.0, r0), (round(t1, 3), 1.0), (1e6, 1.0)]
    if mode == "cool":
        tau = float(spec.get("tau_cool_s", 2400.0))
        ts = np.concatenate([np.linspace(0, 3 * tau, 61), [1e6]])
        return [(float(t), float(math.exp(-t / tau))) for t in ts]
    raise SystemExit(f"unknown furnace mode {mode}")


def write_deck(d: Path, m: Model, band_x: dict, spec: dict, vwf: str | None) -> dict:
    T_set = spec["T_set_C"] + 273.15
    ccx.write_mesh(d / "all.msh", m.nodes, m.elems)
    rp = ramp_profile(spec)
    Ro = 0.025
    eps_eff = 1.0 / (1.0 / P.EPS_OUT["quartz"] + (Ro / R_CH) * (1.0 / 0.85 - 1.0))
    bands = sorted(n for n in m.patch_faces if n == "flat_out" or n.startswith("tp"))
    info = dict(bands={}, eps_eff=round(eps_eff, 4), ramp=rp)
    with open(d / "solid.inp", "w") as fh:
        fh.write("*INCLUDE, INPUT=all.msh\n")
        ccx.write_nset(fh, "Ninterface", ccx.face_nodes(m.by_id, m.iface))
        fh.write("*SURFACE, NAME=Sinterface\n")
        for e, f in m.iface:
            fh.write(f"{e}, S{f}\n")
        for part in m.elems:
            ccx.write_nset(fh, f"N_{part}", {n for _, c in m.elems[part] for n in c})
        fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
        for mname in sorted(set(MAT[p] for p in m.elems)):
            M = P.MAT[mname]
            fh.write(f"*MATERIAL, NAME={mname.upper()}\n*CONDUCTIVITY\n")
            for k, T in zip(M["k"], (300.0, 800.0, 1200.0)):
                fh.write(f"{k:.6g}, {T}\n")
            fh.write("*SPECIFIC HEAT\n")
            for cp, T in zip(M["cp"], (300.0, 800.0, 1200.0)):
                fh.write(f"{cp:.6g}, {T}\n")
            fh.write(f"*DENSITY\n{M['rho']}\n")
            E, nu, al = ELASTIC[mname]
            fh.write(f"*ELASTIC\n{E:.6g}, {nu}\n*EXPANSION, ZERO=295.15\n{al:.6g}\n")
        for part in m.elems:
            fh.write(f"*SOLID SECTION, ELSET=E_{part}, MATERIAL={MAT[part].upper()}\n")
        fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {spec.get('T_init', T_ROOM)}\n")
        if spec.get("init_file"):
            fh.write(f"*INCLUDE, INPUT={spec['init_file']}\n")
        # one amplitude per band for the channel temperature and one for the gap conductance
        for b in bands:
            Tb = channel_T(b, band_x, T_set)
            kb = float(k_air(0.5 * (Tb + min(Tb, T_set))))
            fh.write(f"*AMPLITUDE, NAME=AT_{b}\n")
            rows_t, rows_h = [], []
            for t, r in rp:
                Tc = T_ROOM + (Tb - T_ROOM) * r
                rows_t.append((t, Tc / Tb))
                rows_h.append((t, float(k_air(Tc)) / kb))
            for t, v in rows_t:
                fh.write(f"{t:.6g}, {v:.6g}\n")
            fh.write(f"*AMPLITUDE, NAME=AH_{b}\n")
            for t, v in rows_h:
                fh.write(f"{t:.6g}, {v:.6g}\n")
            info["bands"][b] = dict(T_channel_K=round(Tb, 2), h_gap=round(kb / (Ro * math.log(R_CH / Ro)), 3),
                                    faces=len(m.patch_faces[b]))
        if spec.get("steady"):
            fh.write(f"*STEP, INC=1000\n*HEAT TRANSFER, STEADY STATE, DIRECT\n{spec.get('dt', 1.0)}, {spec.get('t_end', 1.0)}\n")
        else:
            fh.write(f"*STEP, INC=1000000\n*HEAT TRANSFER, DIRECT\n{spec['dt']}, {spec['t_end']}\n")
        fh.write("*DFLUX\n")
        for e, f in m.iface:
            fh.write(f"{e}, S{f}, 0.0\n")
        for b in bands:
            Tb = info["bands"][b]["T_channel_K"]
            h = info["bands"][b]["h_gap"]
            fh.write(f"*FILM, AMPLITUDE=AT_{b}, FILM AMPLITUDE=AH_{b}\n")
            for e, f in m.patch_faces[b]:
                fh.write(f"{e}, F{f}, {Tb:.3f}, {h:.5g}\n")
            fh.write(f"*RADIATE, AMPLITUDE=AT_{b}\n")
            for e, f in m.patch_faces[b]:
                fh.write(f"{e}, R{f}, {Tb:.3f}, {eps_eff:.4f}\n")
        for name, Ta, h in (("slot", spec.get("T_slot", 300.0), spec.get("h_slot", 3.0)),
                            ("room_out", T_ROOM, spec.get("h_air", 6.0))):
            if m.patch_faces.get(name):
                fh.write("*FILM\n")
                for e, f in m.patch_faces[name]:
                    fh.write(f"{e}, F{f}, {Ta:.3f}, {h:.5g}\n")
                fh.write("*RADIATE\n")
                for e, f in m.patch_faces[name]:
                    fh.write(f"{e}, R{f}, {Ta:.3f}, {P.EPS_OUT['quartz']:.4f}\n")
        fh.write("*RADIATE\n")
        T_end = spec.get("T_ends_K", T_ROOM)
        for e, f in m.iface:
            fh.write(f"{e}, R{f}CR, {T_end:.3f}, {EPS_IN[MAT[m.part_of[e]]]:.4f}\n")
        if vwf:
            fh.write(f"*VIEWFACTOR, READ, INPUT={vwf}\n")
        fh.write(f"*NODE FILE, FREQUENCY={spec.get('out_every', 1)}\nNT\n*END STEP\n")
    return info


def make(name: str, level="coarse", spec=None, rays=1000, vwf_from=None, d: Path | None = None) -> dict:
    spec = dict(spec or {})
    d = d or RUNS / name / "solid"
    d.mkdir(parents=True, exist_ok=True)
    cache = RUNS / f"_csolid_{level}"
    cache.mkdir(parents=True, exist_ok=True)
    mf = cache / "model.npz"
    if mf.exists():
        z = np.load(mf, allow_pickle=True)
        nodes, elems, surfs, band_x = z["nodes"].item(), z["elems"].item(), z["surfs"].item(), z["band_x"].item()
    else:
        nodes, elems, surfs, band_x = build_mesh(level)
        np.savez(mf, nodes=np.array(nodes, dtype=object), elems=np.array(elems, dtype=object),
                 surfs=np.array(surfs, dtype=object), band_x=np.array(band_x, dtype=object))
    m = Model(nodes, elems, surfs)
    n_if = m.export_faces(d / "faces.npz")
    vwf = d / "cavity.vwf"
    cvwf = cache / f"cavity_r{rays}.vwf"
    if not cvwf.exists():
        r = subprocess.run([sys.executable, str(ROOT / "precice" / "viewfactors.py"), "--faces", str(d / "faces.npz"),
                            "--out", str(cvwf), "--rays", str(rays), "--open", "--ccx-version", "2.20", "--json",
                            str(cache / f"vwf_r{rays}.json")], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-3000:])
    if vwf.exists():
        vwf.unlink()
    os.link(cvwf, vwf)
    info = write_deck(d, m, band_x, spec, vwf.name)
    ids = sorted(nodes)
    np.savez(d / "nodes.npz", ids=np.array(ids), xyz=np.array([nodes[i] for i in ids]),
             **{f"part_{p}": np.array(sorted({n for _, c in lst for n in c})) for p, lst in elems.items()})
    info.update(level=level, nodes=len(nodes), elements=sum(len(v) for v in elems.values()), interface_faces=n_if,
                parts={k: len(v) for k, v in elems.items()},
                patches={k: len(v) for k, v in m.patch_faces.items()}, band_x_mm=band_x,
                vwf=json.loads((cache / f"vwf_r{rays}.json").read_text()) if (cache / f"vwf_r{rays}.json").exists() else None)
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
    ap.add_argument("--spec", default="{}")
    ap.add_argument("--rays", type=int, default=1000)
    a = ap.parse_args()
    spec = dict(T_set_C=750.0, dt=5.0, t_end=60.0)
    spec.update(json.loads(a.spec))
    info = make(a.name, a.level, spec, rays=a.rays)
    print(json.dumps({k: info[k] for k in ("nodes", "elements", "interface_faces", "parts", "patches")}, indent=1))
