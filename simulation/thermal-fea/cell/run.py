#!/usr/bin/env python3
"""Thermal FE cases of the reaction cell (CalculiX 2.21, C3D10): steady states at the set points, mesh levels, gas,
convection, coil and emissivity variants, and transients. Writes one JSON per case into out/cell/<case>/result.json
and a summary table out/cell/summary.md.

    python3 simulation/thermal-fea/cell/run.py --cases baseline          # see CASES below
    python3 simulation/thermal-fea/cell/run.py --cases mesh               # coarse, medium, fine at 950 C

Physics (README section 3): conduction in every solid and in the gas (meshed, radiatively transparent; its
conductivity from Cantera, optionally multiplied by the Raithby-Hollands ratio for natural convection); gray diffuse
cavity radiation between all faces around the gas (validation V2, V5), radiation and natural convection from the
outside to the room; the water coil as a film on its footprint; the heater layer held at the thermocouple set point.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "fea"))
import ccx  # noqa: E402
import cellmesh  # noqa: E402
import geometry as G  # noqa: E402

OUT = HERE.parent / "out" / "cell"
SIG = 5.670374419e-8
T_ROOM = 295.15          # K, lab air and surroundings (agent-proposed)
T_WATER = 293.15         # K, coil water inlet (agent-proposed: chiller at 20 C)
H_AIR = 6.0              # W/m2 K natural convection outside (Churchill-Chu for a 64 mm horizontal cylinder 30 K above the room)
COIL_LPM = 1.0           # water flow (sizing S5)
STAGE_COIL_POS = (40.0, 48.0, 72.0, 80.0)      # mm from the center on the stage (-z) arm; the flange's back face is at 87.5

# --------------------------------------------------------------------------- solids: k, cp at 300/800/1200 K; rho
# literature/properties.yaml (solids.summary_interpolated); id in brackets
MAT = {
    "ss304": dict(k=(14.32, 21.75, 25.77), cp=(477, 575, 640), rho=7900),          # [hust1984srm] k; cp [kim1975]
    "kodial": dict(k=(1.20, 1.45, 1.6), cp=(750, 1050, 1150), rho=2280),            # k(T) agent-proposed (gap, notes.md); rho [schott8250]
    "kovar": dict(k=(17.3, 19.5, 21.0), cp=(439, 520, 600), rho=8360),              # 300 K [carpenter]; rise agent-proposed
    "al6061": dict(k=(167, 167, 167), cp=(896, 1000, 1000), rho=2700),              # [protolabs2026al6061]
    "alumina": dict(k=(32.69, 11.18, 7.83), cp=(761, 1170, 1242), rho=3890),        # 99.5 % [nist_srd150_alumina]
    "moly_foil": dict(k=(138 * 0.25, 118 * 0.25, 105 * 0.25), cp=(250, 286, 307), rho=10220 * 0.25),  # [ho1972] x 0.25 (1 mm model of 0.25 mm foil)
    "moly": dict(k=(138, 118, 105), cp=(250, 286, 307), rho=10220),                    # [ho1972] bulk Mo (carrier variant)
    "quartz": dict(k=(1.39, 2.22, 2.65), cp=(773, 966, 1050), rho=2200),            # [heraeus_hbq100]
    "silicon": dict(k=(148, 42.2, 25.7), cp=(714, 903, 968), rho=2330),             # [ho1972thermal], [nistjanaf]
    "peek": dict(k=(0.25, 0.25, 0.25), cp=(1340, 1340, 1340), rho=1300),            # maker data class (Victrex 450G)
    "forest": dict(k=(0.5, 0.5, 0.5), cp=(700, 1300, 1600), rho=20),                # agent-proposed (VA-CNT forest, 0.01-0.03 g/cm3)
    # window variant: k at 300 K and rho [crystran_sapphire] (Kyocera gives 42 W/m K at 20 C: the lower value is the
    # conservative one); the fall with T agent-proposed (the window stays at 300-420 K); cp as the alumina row
    "sapphire": dict(k=(27.2, 10.0, 6.0), cp=(761, 1170, 1242), rho=3970),
}
PART_MAT = {
    "CROSS": "ss304", "VP_FLANGE": "ss304", "VP_GLASS": "kodial", "VP_KOVAR": "kovar", "GV_NIPPLE": "ss304",
    "GV_ISORING": "al6061", "GV_BODY": "al6061", "GV_GATE": "al6061", "TOP_REDUCER": "ss304", "TOP_NIPPLE": "ss304",
    "TOP_BLANK": "ss304", "IN_ADAPTER": "ss304", "IN_KFRING": "al6061", "EX_ADAPTER": "ss304", "EX_KFRING": "al6061",
    "IN_COUPLING": "ss304", "EX_TEE": "ss304", "EX_CAP": "ss304", "QUARTZ_TUBE": "quartz", "TUBE_PLUG": "quartz",
    "STAGE_FLANGE": "ss304", "CONNECTOR": "peek", "POSTS": "ss304", "PLATE": "ss304", "CLAMP": "ss304",
    "SHIELD_UP": "moly_foil", "STEM": "alumina", "BUTTON": "alumina", "ELEMENT": "alumina", "CARRIER": "quartz",
    "SI": "silicon", "FOREST": "forest", "HEAT_SHIELD": "quartz",
}
# emissivity inside the cell, clean (as built) and sooted (carbon film after use); literature/properties.yaml radiative
EPS_CLEAN = {"ss304": 0.25, "kodial": 0.90, "kovar": 0.30, "al6061": 0.10, "alumina": 0.45, "moly_foil": 0.12,
             "quartz": 0.75, "silicon": 0.65, "peek": 0.90, "forest": 0.98,
             "sapphire": 0.85}       # sapphire: agent-proposed gray value beyond its 5.5 um edge; glass_sw.py corrects below
EPS_SOOT = {k: max(v, 0.85) for k, v in EPS_CLEAN.items()}
EPS_SOOT.update(kodial=0.90, forest=0.98)
EPS_OUT = {"ss304": 0.25, "kodial": 0.90, "kovar": 0.30, "al6061": 0.30, "quartz": 0.75, "peek": 0.90, "sapphire": 0.85}
COIL_GP = {"none": 0.0, "bare": 2.0, "epoxy": 40.0, "solder": 300.0}   # W/m K contact conductance per length (handcalc.py)


def coil_water_side(lpm=COIL_LPM, d_i=4.57e-3):
    m = lpm / 60.0
    v = m / 1000.0 / (math.pi / 4 * d_i ** 2)
    Re = v * d_i / 1.0e-6
    f = (0.790 * math.log(Re) - 1.64) ** -2
    Nu = (f / 8) * (Re - 1000) * 7.0 / (1 + 12.7 * (f / 8) ** 0.5 * (7.0 ** (2 / 3) - 1))
    return Nu * 0.598 / d_i * math.pi * d_i       # W/m K per length of tube


def tab(vals, T=(300.0, 800.0, 1200.0)):
    return list(zip(vals, T))


def excluded(c_mm):
    """Channel faces (inlet and exhaust beyond the cross's flange faces, the top nipple). Kept in the cavity since
    the first test (their removal left the cavity open: 28 % of the heat went to the sink); used for reporting."""
    return c_mm[0] < -G.C - 1 or c_mm[0] > G.C + 1 or c_mm[2] > G.C + G.TF + 1


class Model:
    def __init__(self, level: str, with_carrier=True, fill_recess=False, heat_shield=False):
        t0 = time.time()
        self.level = level
        self.nodes, self.elems, self.surfs, self.info = cellmesh.make(level, with_carrier=with_carrier,
                                                                      fill_recess=fill_recess, heat_shield=heat_shield)
        self.by_id = {e: c for lst in self.elems.values() for e, c in lst}
        self.part_of = {e: n for n, lst in self.elems.items() for e, _ in lst}
        self.fidx = ccx.face_index(self.elems)
        self.xyz = {n: np.asarray(v) * 1e3 for n, v in self.nodes.items()}      # mm
        self._faces()
        self.info["setup_s"] = round(time.time() - t0, 1)
        h = hashlib.sha256()
        for n in sorted(self.nodes):
            h.update(np.round(self.nodes[n], 9).tobytes())
        self.mesh_hash = h.hexdigest()[:12]

    def face_geom(self, eid, f):
        c = self.by_id[eid]
        corner = [c[i] for i in ccx.TET_FACES[f]]
        mid = {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}[f]
        p = np.array([self.xyz[n] for n in corner]) * 1e-3
        area = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
        return area, corner, [c[i] for i in mid]

    def _faces(self):
        self.cav, self.out, self.cut = [], [], []          # (eid, face, part)
        for key, tris in self.surfs.items():
            a, b = key.split("|")
            if "GAS" in (a, b):
                solid = b if a == "GAS" else a
                for eid, f in ccx.surface_faces(tris, self.fidx, side_of={solid}):
                    area, corner, _ = self.face_geom(eid, f)
                    cm = np.mean([self.xyz[n] for n in corner], axis=0)
                    self.cav.append((eid, f, solid))
            elif "AIR" in (a, b):
                solid = a if b == "AIR" else b
                for eid, f in ccx.surface_faces(tris, self.fidx, side_of={solid}):
                    area, corner, _ = self.face_geom(eid, f)
                    cm = np.mean([self.xyz[n] for n in corner], axis=0)
                    x_cut = -(G.C + G.AD_L + G.KF_GAP + G.CPL_L)
                    if solid in ("QUARTZ_TUBE", "TUBE_PLUG") and abs(cm[0] - x_cut) < 0.5:
                        self.cut.append((eid, f, solid))          # artificial cut of the tube: adiabatic
                    else:
                        self.out.append((eid, f, solid))
        # coil bands on the outside of the cross arms
        self.coil = []          # (eid, face, turn id)
        axes = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 1), "-y": (1, -1), "+z": (2, 1)}
        for eid, f, solid in self.out:
            if solid != "CROSS":
                continue
            area, corner, _ = self.face_geom(eid, f)
            cm = np.mean([self.xyz[n] for n in corner], axis=0)
            for arm, (ax, sg) in axes.items():
                rr = math.hypot(*[cm[i] for i in range(3) if i != ax])
                if abs(rr - G.RO) > 1.0 or cm[ax] * sg <= 0:
                    continue
                for pos in G.COIL_POS:
                    if abs(abs(cm[ax]) - pos) < 3.5:
                        self.coil.append((eid, f, f"{arm}@{pos:g}"))
        # optional turns on the stage (-z) arm, which the design leaves bare (design/growth/cad/groups/cell.py);
        # a case picks them with stage_coil=(positions in mm from the center)
        self.coil_stage = []
        for eid, f, solid in self.out:
            if solid != "CROSS":
                continue
            area, corner, _ = self.face_geom(eid, f)
            cm = np.mean([self.xyz[n] for n in corner], axis=0)
            if abs(math.hypot(cm[0], cm[1]) - G.RO) > 1.0 or cm[2] >= 0:
                continue
            for pos in STAGE_COIL_POS:
                if abs(abs(cm[2]) - pos) < 3.5:
                    self.coil_stage.append((eid, f, f"-z@{pos:g}"))
        self.coil_area = {}
        for eid, f, turn in self.coil + self.coil_stage:
            self.coil_area[turn] = self.coil_area.get(turn, 0.0) + self.face_geom(eid, f)[0]

    def coil_for(self, case: dict):
        extra = set(case.get("stage_coil", ()))
        return self.coil + [c for c in self.coil_stage if float(c[2].split("@")[1]) in extra]

    def export_faces(self, path: Path):
        """Cavity faces in CalculiX's load order (element, then label) for fea/viewfactors.py: shared corner vertices
        (mm), the normal into the gas (CalculiX's outward normal of the solid's face) and the area."""
        faces = sorted(self.cav, key=lambda t: (t[0], t[1]))
        corners = [self.face_geom(e, f)[1] for e, f, _ in faces]
        ids = sorted({n for c in corners for n in c})
        pos = {n: i for i, n in enumerate(ids)}
        verts = np.array([self.xyz[n] for n in ids])
        tri = np.array([[pos[n] for n in c] for c in corners])
        p0, p1, p2 = verts[tri[:, 0]], verts[tri[:, 1]], verts[tri[:, 2]]
        cr = np.cross(p1 - p0, p2 - p0)
        area = 0.5 * np.linalg.norm(cr, axis=1)
        normals = -cr / (2 * area)[:, None]           # TET_FACES order turns into the solid; CalculiX's normal is outward
        np.savez(path, verts=verts, faces=tri, normals=normals, area=area,
                 eid=np.array([e for e, _, _ in faces]), face=np.array([f for _, f, _ in faces]),
                 part=np.array([p for _, _, p in faces]))
        return len(faces)

    def write(self, job: Path, case: dict, gas_tab: dict, vf: str):
        """vf: 'write' (compute and save view factors), or the path of a .vwf to read."""
        mesh_file = job.parent / f"mesh_{self.level}_{self.mesh_hash}.inp"      # by hash: never a stale mesh
        if not mesh_file.exists():
            ccx.write_mesh(mesh_file, self.nodes, self.elems)
        eps = dict(EPS_SOOT if case.get("soot") else EPS_CLEAN, **case.get("eps_override", {}))
        pm = dict(PART_MAT, **case.get("part_mat", {}))          # per-part material override (design variants)
        T_set = case["T_set_C"] + 273.15 if case.get("T_set_C") is not None else None
        coil = self.coil_for(case)
        coil_ids = {(e, f) for e, f, _ in coil}
        with open(job, "w") as fh:
            fh.write(f"*INCLUDE, INPUT={mesh_file.name}\n")
            ccx.write_nset(fh, "NELEM", [n for _, c in self.elems["ELEMENT"] for n in c])
            fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
            for mname, m in MAT.items():
                kscale = case.get("k_scale", {}).get(mname, 1.0)
                fh.write(f"*MATERIAL, NAME={mname.upper()}\n*CONDUCTIVITY\n")
                for k, T in tab(m["k"]):
                    fh.write(f"{k * kscale:.6g}, {T}\n")
                fh.write("*SPECIFIC HEAT\n")
                for cp, T in tab(m["cp"]):
                    fh.write(f"{cp:.6g}, {T}\n")
                fh.write(f"*DENSITY\n{m['rho']}\n")
            if case["gas"] == "vacuum":          # the gas mesh kept but inert: no conduction, no heat storage
                g = dict(k=[1e-5] * len(gas_tab["T_K"]), cp=[1.0] * len(gas_tab["T_K"]), rho=[1e-6] * len(gas_tab["T_K"]))
            else:
                g = gas_tab["gases"][case["gas"]]
            fconv = case.get("f_conv", 1.0)
            fh.write("*MATERIAL, NAME=GASMIX\n*CONDUCTIVITY\n")
            for k, T in zip(g["k"], gas_tab["T_K"]):
                fh.write(f"{k * fconv:.6g}, {T}\n")
            fh.write("*SPECIFIC HEAT\n")
            for cp, T in zip(g["cp"], gas_tab["T_K"]):
                fh.write(f"{cp:.6g}, {T}\n")
            fh.write("*DENSITY\n")
            for r, T in zip(g["rho"], gas_tab["T_K"]):
                fh.write(f"{r:.6g}, {T}\n")
            for part in self.elems:
                mat = "GASMIX" if part == "GAS" else pm[part].upper()
                fh.write(f"*SOLID SECTION, ELSET=E_{part}, MATERIAL={mat}\n")
            # initial temperatures: the stage near its set point helps the radiation Newton iterations
            if case.get("init_file"):
                fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\n*INCLUDE, INPUT={case['init_file']}\n")
            else:
                hot = set()
                if T_set and not case.get("transient"):
                    hot = {n for p in ("ELEMENT", "BUTTON", "CARRIER", "SI", "FOREST", "STEM") if p in self.elems
                           for _, c in self.elems[p] for n in c}
                    ccx.write_nset(fh, "NHOT", hot)
                fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {T_ROOM}\n")
                if hot:
                    fh.write(f"NHOT, {0.85 * T_set:.2f}\n")
            if case.get("amplitude"):
                fh.write("*AMPLITUDE, NAME=AHEAT\n")
                for t, v in case["amplitude"]:
                    fh.write(f"{t:.6g}, {v:.6g}\n")
            if case.get("transient"):
                tr = case["transient"]
                fh.write(f"*STEP, INC=100000\n*HEAT TRANSFER, DIRECT\n{tr['dt']}, {tr['t_end']}\n")
            else:
                fh.write("*STEP, INC=1000\n*HEAT TRANSFER, STEADY STATE\n1., 1.\n")
            if T_set is not None:
                if case.get("amplitude"):
                    fh.write("*BOUNDARY, AMPLITUDE=AHEAT\nNELEM, 11, 11, 1.0\n")
                else:
                    fh.write(f"*BOUNDARY\nNELEM, 11, 11, {T_set:.3f}\n")
            # outside: natural convection (and the coil), radiation to the room
            fh.write("*FILM\n")
            gw = coil_water_side()
            gp = COIL_GP[case.get("coil", "bare")]
            for eid, f, solid in self.out:
                if (eid, f) in coil_ids:
                    continue
                fh.write(f"{eid}, F{f}, {T_ROOM}, {H_AIR}\n")
            if gp > 0:
                g_tot = 1 / (1 / gp + 1 / gw)
                for eid, f, turn in coil:
                    h = g_tot * 2 * math.pi * G.RO * 1e-3 / self.coil_area[turn] + H_AIR * 0
                    fh.write(f"{eid}, F{f}, {T_WATER}, {h:.6g}\n")
            else:
                for eid, f, turn in coil:
                    fh.write(f"{eid}, F{f}, {T_ROOM}, {H_AIR}\n")
            fh.write("*RADIATE\n")
            for eid, f, solid in self.out:
                e_out = EPS_OUT.get(pm[solid], 0.3)
                fh.write(f"{eid}, R{f}, {T_ROOM}, {e_out}\n")
            plate_mo = case.get("plate_mo", True)
            # The gas region is closed by solids on every side, so each face's view factors must sum to 1. The default
            # view factors are ray traced and closed (fea/viewfactors.py; the file's environment share is 0, so the
            # sink temperature has no effect). With CalculiX's own ("ccx_open") the shortfall goes to a sink at room
            # temperature; "ccx_scaled" uses its row scaling to 1 (negative sink temperature, postview.f).
            t_cav = -1.0 if case.get("vf_method", "mc") == "ccx_scaled" else T_ROOM
            for eid, f, solid in self.cav:
                e = eps[pm[solid]]
                if plate_mo and solid == "PLATE":
                    _, corner, _ = self.face_geom(eid, f)
                    cm = np.mean([self.xyz[n] for n in corner], axis=0)
                    if math.hypot(cm[0], cm[1]) < G.SHIELD_R and cm[2] > -40.0:
                        e = eps["moly_foil"]             # the lower Mo shield lies on the plate there
                fh.write(f"{eid}, R{f}CR, {t_cav}, {e}\n")
            if case.get("glass_sw"):        # short-wave band the gray model put into the glass (cell/glass_sw.py)
                gsw = json.loads((OUT / self.level / case["glass_sw"]).read_text())
                if gsw.get("mesh_hash", self.mesh_hash) != self.mesh_hash:     # element ids belong to one mesh
                    raise SystemExit(f"{case['glass_sw']} was made on mesh {gsw['mesh_hash']}, this one is {self.mesh_hash}")
                fh.write("*DFLUX\n")
                for eid, f, q in gsw["faces"]:
                    fh.write(f"{eid}, S{f}, {q:.6g}\n")
            if vf == "write":
                fh.write("*VIEWFACTOR, WRITE\n")
            elif vf:
                fh.write(f"*VIEWFACTOR, READ, INPUT={vf}\n")
            fh.write("*NODE PRINT, NSET=NELEM, TOTALS=ONLY\nRFL\n")
            tr = case.get("transient", {})
            freq = max(1, round(tr["out_every_s"] / tr["dt"])) if tr.get("out_every_s") else tr.get("out_every", 1)
            fh.write(f"*NODE FILE, FREQUENCY={freq}\nNT\n*END STEP\n")

    # ------------------------------------------------------------------ post-processing
    def part_nodes(self, part):
        return {n for _, c in self.elems.get(part, []) for n in c}

    def surf_nodes(self, key):
        return {n for tri in self.surfs.get(key, set()) for n in tri}

    def face_mean(self, T, eid, f):
        _, _, mid = self.face_geom(eid, f)
        return float(np.mean([T[n] for n in mid]))

    def post(self, T: dict, case: dict, P: float) -> dict:
        r = {}
        def stats(nodes):
            v = np.array([T[n] for n in nodes if n in T]) - 273.15
            return dict(max=round(float(v.max()), 1), min=round(float(v.min()), 1), mean=round(float(v.mean()), 1))
        for part in self.elems:
            if part != "GAS":
                r[part] = stats(self.part_nodes(part))
        def near(p):
            ids = list(T)
            pts = np.array([self.xyz[n] for n in ids])
            return T[ids[int(np.argmin(np.linalg.norm(pts - np.array(p), axis=1)))]] - 273.15
        zs = G.Z_FACE + G.CARRIER[2] + G.SUB[2]
        if "SI" in self.elems:
            si_top = [n for n in self.part_nodes("SI") if abs(self.xyz[n][2] - zs) < 1e-6]
            inner = [n for n in si_top if max(abs(self.xyz[n][0]), abs(self.xyz[n][1])) <= G.FOREST[0] / 2 + 1e-6]
            v_in = np.array([T[n] for n in inner]) - 273.15
            v_all = np.array([T[n] for n in si_top]) - 273.15
            r["substrate"] = dict(center=round(near((0, 0, zs)), 1), forest_area_max=round(float(v_in.max()), 1),
                                  forest_area_min=round(float(v_in.min()), 1), coupon_min=round(float(v_all.min()), 1),
                                  forest_top_center=round(near((0, 0, zs + G.FOREST[2])), 1))
        # viewport glass
        gl = self.part_nodes("VP_GLASS")
        ys = np.array([self.xyz[n][1] for n in gl])
        r["glass"] = dict(stats(gl), center_vac=round(near((0, G.C + G.VP_GLASS_Z0, 0)), 1),
                          center_air=round(near((0, G.C + G.VP_GLASS_Z0 + G.VP_GLASS_T, 0)), 1),
                          rim=round(float(np.mean([T[n] for n in gl if math.hypot(self.xyz[n][0], self.xyz[n][2]) > G.VP_GLASS_R - 0.05])) - 273.15, 1))
        r["glass"]["dT_max_min"] = round(r["glass"]["max"] - r["glass"]["min"], 1)
        # joint planes (copper gasket between the bore and r = 41.3 mm)
        joints = {}
        for key in self.surfs:
            a, b = key.split("|")
            if "CROSS" in (a, b) and "GAS" not in (a, b) and "AIR" not in (a, b):
                ns = [n for n in self.surf_nodes(key)]
                other = b if a == "CROSS" else a
                ax = {"VP_FLANGE": 1, "GV_NIPPLE": 1, "TOP_REDUCER": 2, "STAGE_FLANGE": 2, "IN_ADAPTER": 0, "EX_ADAPTER": 0}[other]
                gs = [n for n in ns if math.hypot(*[self.xyz[n][i] for i in range(3) if i != ax]) <= 41.3]
                joints[other] = round(max(T[n] for n in gs) - 273.15, 1) if gs else None
        r["gasket_joint_max"] = joints
        cpl = [n for n in self.part_nodes("IN_COUPLING") if self.xyz[n][0] < -(G.C + G.AD_L + G.KF_GAP + G.CPL_L) + 10]
        r["seals"] = dict(inlet_kf_ring=r["IN_KFRING"]["max"], exhaust_kf_ring=r["EX_KFRING"]["max"],
                          iso63_ring=r["GV_ISORING"]["max"], gate=r["GV_GATE"]["max"],
                          tube_oring=round(max(T[n] for n in cpl) - 273.15, 1),
                          feedthrough_flange=r["STAGE_FLANGE"]["max"], connector_peek=r["CONNECTOR"]["max"])
        # energy balance
        gw = coil_water_side()
        gp = COIL_GP[case.get("coil", "bare")]
        coil_ids = {(e, f): t for e, f, t in self.coil_for(case)}
        q_conv = q_rad = q_coil = 0.0
        for eid, f, solid in self.out:
            area = self.face_geom(eid, f)[0]
            Tm = self.face_mean(T, eid, f)
            e_out = EPS_OUT.get(PART_MAT[solid], 0.3)
            q_rad += e_out * SIG * area * (Tm ** 4 - T_ROOM ** 4)
            if (eid, f) in coil_ids and gp > 0:
                g_tot = 1 / (1 / gp + 1 / gw)
                h = g_tot * 2 * math.pi * G.RO * 1e-3 / self.coil_area[coil_ids[(eid, f)]]
                q_coil += h * area * (Tm - T_WATER)
            else:
                q_conv += H_AIR * area * (Tm - T_ROOM)
        q_gsw = 0.0
        if case.get("glass_sw"):        # taken out of the glass faces by *DFLUX: passes through the window
            gsw = json.loads((OUT / self.level / case["glass_sw"]).read_text())
            q_gsw = -sum(q * self.face_geom(e, f)[0] for e, f, q in gsw["faces"])
        r["energy_W"] = dict(heater=round(P, 2), coil=round(q_coil, 2), outside_convection=round(q_conv, 2),
                             outside_radiation=round(q_rad, 2), **({"through_glass": round(q_gsw, 2)} if q_gsw else {}),
                             residual=round(P - q_coil - q_conv - q_rad - q_gsw, 2))      # sink share (if open) plus error
        r["coil_water_rise_K"] = round(q_coil / (COIL_LPM / 60 * 4182.0), 3)
        return r


def run_case(model: Model, name: str, case: dict, gas_tab: dict, vf: str, threads=4):
    d = OUT / model.level
    d.mkdir(parents=True, exist_ok=True)
    job = d / f"{name}.inp"
    if case.get("init_from"):
        z = np.load(d / f"{case['init_from']}_T.npz")
        init = d / f"init_{case['init_from']}.inp"
        with open(init, "w") as fh:
            for n, t in zip(z["ids"], z["T"]):
                fh.write(f"{int(n)}, {t:.4f}\n")
        case = dict(case, init_file=init.name)
    model.write(job, case, gas_tab, vf)
    info = ccx.run_ccx(job, threads=threads, timeout=6 * 3600)
    res = ccx.read_frd(job.with_suffix(".frd"))["NDTEMP"]
    tots = [x for x in ccx.read_dat_totals(job.with_suffix(".dat")) if x["set"] == "NELEM"]
    out = dict(case=name, level=model.level, mesh=model.info, mesh_hash=model.mesh_hash, nodes=len(model.nodes), view_factors=vf,
               radiating_faces=len(model.cav), coil_faces=len(model.coil_for(case)), inputs=case, ccx=info)
    if case.get("transient"):
        hist = []
        tmap = {round(x["time"], 6): x["values"][0] for x in tots}
        for t, vals in res:
            T = {n: v[0] for n, v in vals.items()}
            P = tmap.get(round(t, 6), float("nan"))
            pr = model.post(T, case, P)
            hist.append(dict(t_s=t, **{k: pr[k] for k in ("substrate", "glass", "seals", "energy_W", "gasket_joint_max")
                                       if k in pr}, parts={k: pr[k]["max"] for k in pr if isinstance(pr[k], dict) and "max" in pr[k]}))
        out["history"] = hist
        last = {n: v[0] for n, v in res[-1][1].items()}
    else:
        last = {n: v[0] for n, v in res[-1][1].items()}
        P = tots[-1]["values"][0] if tots else float("nan")
        out["result"] = model.post(last, case, P)
    # keep the final field for maps and as a restart (initial conditions of a later transient)
    np.savez_compressed(d / f"{name}_T.npz", ids=np.array(sorted(last)), T=np.array([last[n] for n in sorted(last)]))
    (d / f"{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def base(**kw):
    c = dict(gas="h2ar60", f_conv=1.0, coil="bare", soot=False, T_set_C=950.0)
    c.update(kw)
    return c


CASES = {
    "baseline": [("h2ar60_950_bare", base()), ("h2ar60_750_bare", base(T_set_C=750.0)),
                 ("h2ar60_550_bare", base(T_set_C=550.0))],
    "coil": [("h2ar60_950_none", base(coil="none")), ("h2ar60_950_epoxy", base(coil="epoxy")),
             ("h2ar60_950_solder", base(coil="solder"))],
    "gas": [("byuA_750_bare", base(gas="byu_a", T_set_C=750.0)), ("infil_900_bare", base(gas="infil", T_set_C=900.0)),
            ("ar_950_bare", base(gas="ar"))],
    "conv": [("h2ar60_950_bare_RH", base(f_conv="RH")), ("byuA_750_bare_RH", base(gas="byu_a", T_set_C=750.0, f_conv="RH")),
             ("infil_900_bare_RH", base(gas="infil", T_set_C=900.0, f_conv="RH"))],
    "soot": [("h2ar60_950_bare_soot", base(soot=True)), ("infil_900_bare_soot_RH", base(gas="infil", T_set_C=900.0, soot=True, f_conv="RH"))],
    "alumina96": [("h2ar60_950_bare_al96", base(k_scale={"alumina": 0.75}))],
    # heat-up: room temperature to 950 C at REQ-301's 100 C/min (556.8 s), then held; H2/Ar as in the anneal.
    # Time-step check: dt 10 s over the ramp and the first minutes of the hold, where the rates and powers peak.
    "heatup": [("heatup_950_dt20", base(amplitude=[(0.0, 295.15), (556.8, 1223.15), (1800.0, 1223.15)],
                                        transient=dict(dt=20, t_end=1800.0, out_every_s=60.0))),
               ("heatup_950_dt10", base(amplitude=[(0.0, 295.15), (556.8, 1223.15), (1800.0, 1223.15)],
                                        transient=dict(dt=10, t_end=720.0, out_every_s=60.0)))],
    # cool-down: heater off at the end of a 950 C run, Ar purge; initial field from the steady 950 C case
    "cooldown": [("cooldown_950_ar_dt30", base(gas="ar", T_set_C=None, init_from="h2ar60_950_bare",
                                               transient=dict(dt=30, t_end=1800.0, out_every_s=60.0))),
                 ("cooldown_950_ar_dt15", base(gas="ar", T_set_C=None, init_from="h2ar60_950_bare",
                                               transient=dict(dt=15, t_end=600.0, out_every_s=60.0)))],
    # how hot must the heater run for the substrate to reach 950 C? (the 102746 is rated 1200 C)
    "hot": [("h2ar60_1100_bare", base(T_set_C=1100.0)), ("h2ar60_1200_bare", base(T_set_C=1200.0))],
    # HeatWave's 102746 power in vacuum (part.yaml: 49.8 W at 800 C, 64.1 W at 1000 C, 88.4 W at 1200 C); run with
    # --no-carrier (bare button) and the gas inert
    "vacuum": [(f"vacuum_{T}_button", base(gas="vacuum", T_set_C=float(T))) for T in (800, 1000, 1200)],
    # emissivity of the alumina parts (button, heater layer, carrier): 0.45 by default (literature/properties.yaml)
    "eps": [("h2ar60_950_bare_epsAl30", base(eps_override={"alumina": 0.30}))],
    # design variant: the 44 x 32 x 1.6 mm carrier in molybdenum instead of quartz (emissivity 0.15, polished)
    "carrier": [("h2ar60_950_bare_Mocarrier", base(part_mat={"CARRIER": "moly"}, eps_override={"moly": 0.15}))],
    # with --fill-recess: the 1.35 mm recess under the carrier filled (flat, solid button top); quartz, then Mo carrier
    "boss": [("h2ar60_950_bare_flat", base(design="recess filled: flat button top")),
             ("h2ar60_950_bare_Moflat", base(design="recess filled: flat button top", part_mat={"CARRIER": "moly"},
                                             eps_override={"moly": 0.15}))],
    "vacuum_eps": [(f"vacuum_1000_button_epsAl{int(e * 100)}", base(gas="vacuum", T_set_C=1000.0, eps_override={"alumina": e}))
                   for e in (0.30, 0.20)],
    "ttest": [("ttest_heatup_dt20", base(amplitude=[(0.0, 295.15), (556.8, 1223.15)],
                                         transient=dict(dt=20, t_end=200.0, out_every_s=100.0)))],
    "ccxvf": [("h2ar60_950_bare_ccx_open", base(vf_method="ccx_open")),
              ("h2ar60_950_bare_ccx_scaled", base(vf_method="ccx_scaled"))],
    "rays": [("h2ar60_950_bare_r500", base(rays=500)), ("h2ar60_950_bare_r8000", base(rays=8000))],
    # the Kodial glass's clear band (0.35-2.1 um best estimate; to 2.8 um as an upper bound) passes instead of heating
    # the glass: flux files from cell/glass_sw.py on the h2ar60_950_bare field
    # design variant: coil turns on the stage arm (the design has none there), to cool the PEEK connector (T2)
    "stagecoil": [("h2ar60_950_bare_stagecoil2", base(stage_coil=(40.0, 48.0))),
                  ("h2ar60_950_bare_stagecoil4", base(stage_coil=(40.0, 48.0, 72.0, 80.0))),
                  ("h2ar60_1200_bare_stagecoil2", base(T_set_C=1200.0, stage_coil=(40.0, 48.0))),
                  ("h2ar60_1200_bare_stagecoil4", base(T_set_C=1200.0, stage_coil=(40.0, 48.0, 72.0, 80.0)))],
    # design variant: a sapphire window in the same mount (gray first, then with its 0.17-5 um clear band passing:
    # glass_sw.py --case h2ar60_950_bare_sapphire --lam1 0.17 --lam2 5.0 --rho 0.14 --absorbed 0.02)
    "sapphire": [("h2ar60_950_bare_sapphire", base(part_mat={"VP_GLASS": "sapphire"})),
                 ("h2ar60_950_bare_sapphire_sw", base(part_mat={"VP_GLASS": "sapphire"},
                                                      glass_sw="glass_sw_h2ar60_950_bare_sapphire_l50.json"))],
    # the sapphire window at the heater's top set point (a 955 C substrate), gray, so its stress is an upper bound
    "sapphire1200": [("h2ar60_1200_bare_sapphire", base(T_set_C=1200.0, part_mat={"VP_GLASS": "sapphire"}))],
    # the sapphire window through the heat-up (gray, so its heating is an upper bound); 900 s covers the window's
    # fastest rise, which for Kodial came at 540 s
    "heatup_sapphire": [("heatup_950_dt20_sapphire", base(part_mat={"VP_GLASS": "sapphire"},
                                                          amplitude=[(0.0, 295.15), (556.8, 1223.15), (1800.0, 1223.15)],
                                                          transient=dict(dt=20, t_end=900.0, out_every_s=60.0)))],
    # the same at the heater's top set point: 100 C/min to 1200 C ends at 706.8 s; 960 s covers the window's fastest rise
    "heatup_sapphire1200": [("heatup_1200_dt20_sapphire", base(T_set_C=1200.0, part_mat={"VP_GLASS": "sapphire"},
                                                               amplitude=[(0.0, 295.15), (706.8, 1473.15), (1800.0, 1473.15)],
                                                               transient=dict(dt=20, t_end=960.0, out_every_s=60.0)))],
    # with --heat-shield: a loose fused-silica disc in the viewport arm (geometry.py HS_*), gray like every surface
    "heatshield": [("h2ar60_950_bare_hshield", base(design="fused-silica heat-shield disc in the viewport arm"))],
    # the same, with the light a real disc passes (clear to 3.5 um best estimate, 4.0 um high side) reaching the glass
    # and taken out of the disc: flux files from cell/shield_band.py --lam-d 3.5 / 4.0
    "heatshield_sw": [("h2ar60_950_bare_hshield_sw35", base(design="fused-silica heat-shield disc in the viewport arm",
                                                            glass_sw="shield_band_h2ar60_950_bare_hshield_l35.json")),
                      ("h2ar60_950_bare_hshield_sw40", base(design="fused-silica heat-shield disc in the viewport arm",
                                                            glass_sw="shield_band_h2ar60_950_bare_hshield_l40.json"))],
    "glass_sw": [("h2ar60_950_bare_gsw21", base(glass_sw="glass_sw_h2ar60_950_bare_l21.json")),
                 ("h2ar60_950_bare_gsw28", base(glass_sw="glass_sw_h2ar60_950_bare_l28.json"))],
}


PY312 = os.environ.get("RUN1_PY312", "/tmp/venv312/bin/python")      # Python 3.12 with trimesh and embreex


def view_factor_file(model: "Model", case: dict, rays_default: int) -> str:
    """Name of the .vwf the case reads (in the job directory), creating it if needed; 'write' for CalculiX's own."""
    d = OUT / model.level
    d.mkdir(parents=True, exist_ok=True)
    method = case.get("vf_method", "mc")
    if method != "mc":
        f = d / f"vf_{model.mesh_hash}_{method}.vwf"
        return f.name if f.exists() else "write"
    rays = case.get("rays", rays_default)
    f = d / f"vf_{model.mesh_hash}_mc{rays}.vwf"
    if not f.exists():
        faces = d / f"faces_{model.mesh_hash}.npz"
        model.export_faces(faces)
        t0 = time.time()
        subprocess.run([PY312, str(HERE.parent / "fea" / "viewfactors.py"), "--faces", str(faces), "--out", str(f),
                        "--rays", str(rays), "--json", str(d / f"vf_{model.mesh_hash}_mc{rays}.json")], check=True)
        print(f"[{time.strftime('%H:%M:%S')}] view factors ({rays} rays per face): {time.time() - t0:.0f} s", flush=True)
    return f.name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="medium")
    ap.add_argument("--cases", default="baseline")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--only", default="", help="comma-separated case names within the groups")
    ap.add_argument("--rays", type=int, default=2000, help="Monte Carlo rays per face for the view factors")
    ap.add_argument("--no-carrier", action="store_true", help="bare button: no carrier, substrate or forest")
    ap.add_argument("--fill-recess", action="store_true", help="button without its recessed field (flat top)")
    ap.add_argument("--heat-shield", action="store_true", help="fused-silica heat-shield disc in the viewport arm")
    a = ap.parse_args()
    # the geometry flags change the mesh but not the case names: refuse a mix that would overwrite another case's results
    for group in a.cases.split(","):
        for name, _ in CASES[group]:
            if a.only and name not in a.only.split(","):
                continue
            if ("hshield" in name) != a.heat_shield or ("flat" in name) != a.fill_recess:
                raise SystemExit(f"{name}: run the hshield cases with --heat-shield and the flat cases with --fill-recess, "
                                 "and no others with them")
    gas_tab = json.loads((OUT / "gas_tables.json").read_text())
    model = Model(a.level, with_carrier=not a.no_carrier, fill_recess=a.fill_recess, heat_shield=a.heat_shield)
    print(f"[{time.strftime('%H:%M:%S')}] mesh {a.level}: {len(model.nodes)} nodes, {len(model.cav)} radiating faces, "
          f"{len(model.out)} outside faces, {len(model.coil)} coil faces, setup {model.info['setup_s']} s", flush=True)
    for group in a.cases.split(","):
        for name, case in CASES[group]:
            if a.only and name not in a.only.split(","):
                continue
            if case.get("f_conv") == "RH":      # Raithby-Hollands ratio for the gas and set point (gas_tables.py)
                rh = gas_tab["gases"][case["gas"]]["raithby_hollands"][str(int(case["T_set_C"]))]
                case = dict(case, f_conv=rh["ratio"], f_conv_source=f"Raithby-Hollands, Ra* {rh['Ra_s']:.3g}")
            vf = view_factor_file(model, case, a.rays)
            t0 = time.time()
            out = run_case(model, name, case, gas_tab, vf, a.threads)
            if vf == "write":
                src = OUT / a.level / f"{name}.vwf"
                if src.exists():
                    src.rename(OUT / a.level / f"vf_{model.mesh_hash}_{case['vf_method']}.vwf")
            if "result" not in out:
                h = out["history"][-1]
                print(f"[{time.strftime('%H:%M:%S')}] {name}: {time.time() - t0:.0f} s | {len(out['history'])} frames | "
                      f"t {h['t_s']:.0f} s: P {h['energy_W']['heater']} W, substrate {h.get('substrate', {}).get('center')} C, "
                      f"glass {h['glass']['max']} C (dT {h['glass']['dT_max_min']}), seals {h['seals']}", flush=True)
                continue
            r = out["result"]
            print(f"[{time.strftime('%H:%M:%S')}] {name}: {time.time() - t0:.0f} s | P {r['energy_W']['heater']:.1f} W | "
                  f"substrate {r.get('substrate', {}).get('center')} C | glass {r['glass']['max']} C (dT {r['glass']['dT_max_min']}) | "
                  f"seals {r['seals']} | energy {r['energy_W']}", flush=True)


if __name__ == "__main__":
    main()
