#!/usr/bin/env python3
"""Tessellated parts of each subsystem model, cached for the build animations (PR 70, ping B).

Each model's own `build()` is the only geometry source (cad-and-visualization rule 2.1): this file only calls it
and turns every solid of every part into a triangle mesh, kept per solid so a clip can drive one bolt set or
one screw at a time out of a part that the model draws as a compound (for example `hw_top`, the gaskets and
bolt sets of three CF joints). The cache lives in `cache/` (gitignored) and is rebuilt when the model file
changes (its sha256 is in the cache key).

    python design/build-animations/meshcache.py growth insitu mechanical robotics safety   # build the caches
"""
from __future__ import annotations

import hashlib
import importlib.util
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = HERE / "cache"
TOL, ANG = 0.2, 0.3          # tessellation: 0.2 mm chord, 0.3 rad (about 1.9 M triangles for the growth module)


def _load(path: Path, key: str):
    if key in sys.modules:
        return sys.modules[key]
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(key, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[key] = m
    spec.loader.exec_module(m)
    return m


def _shape(s):
    """cq.Workplane, cq.Shape or a list of either -> one cq.Shape."""
    import cadquery as cq
    if isinstance(s, cq.Workplane):
        vals = [v for v in s.vals() if isinstance(v, cq.Shape)]
        return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    return s


# ------------------------------------------------------------------ the models (each returns name -> dict)
def growth():
    M = _load(ROOT / "design/growth/cad/model.py", "growth_model")
    return M.build(M.Params(), hose="full")


def insitu():
    M = _load(ROOT / "design/in-situ/cad/model.py", "insitu_model")
    return M.build(M.Params())


def mechanical():
    M = _load(ROOT / "design/mechanical/cad/model.py", "mech_model")
    return M.build(M.Params(), config="retracted")


def _location(t):
    """4 x 4 rigid transform -> cq.Location (the rotation re-orthonormalized, so OCCT accepts it)."""
    import cadquery as cq
    from OCP.gp import gp_Trsf
    t = np.asarray(t, dtype=float)
    u, _, vt = np.linalg.svd(t[:3, :3])
    r = u @ vt
    tr = gp_Trsf()
    tr.SetValues(*r[0], t[0, 3], *r[1], t[1, 3], *r[2], t[2, 3])
    return cq.Location(tr)


def robotics():
    """The robotics task's drawn parts and the end effector they mount on. The end effector (coupling, Hand-E,
    fingers with their V-inserts, camera bracket, D405) is placed in UR's tool flange frame exactly as the
    robotics model places it (Robot.__init__: HANDE_IN_FLANGE, BRKT.camera_pose()); the carrier, hotel, pod,
    fiducial plate and VL-marker stay in their own part frames and the clip lays them out."""
    import cadquery as cq
    M = _load(ROOT / "design/robotics/cad/model.py", "robotics_model")
    seat = cq.Location(cq.Vector(0, 0, M.CPL.C["seat_z"]))
    s0 = M.FING.F["grip_stroke"]
    face = s0 - M.FING.F["face_offset"]
    org, xd, zd = M.BRKT.camera_pose()
    t_cam = M.HANDE_IN_FLANGE @ M.tf(org, np.column_stack([xd, np.cross(zd, xd), zd]))
    ins = M.FING.v_insert(face)

    def P(shape, color, bom, opacity=1.0, material=None):
        return dict(shape=_shape(shape), color=color, opacity=opacity, bom=bom, material=material)

    return {
        "coupling": P(M.CPL.build("drawing")[0], "#2f3338", "R2 (Robotiq coupling)"),
        "hand_e": P(_shape(M.HND.build("drawing")[0]).moved(seat), "#3a3f45", "R2 (Robotiq Hand-E)"),
        "finger_px": P(_shape(M.FING.build(1, s0, insert=False)).moved(seat), "#cfd4d9", "R3", material="6061"),
        "finger_mx": P(_shape(M.FING.build(-1, s0, insert=False)).moved(seat), "#cfd4d9", "R3", material="6061"),
        "insert_px": P(_shape(ins).moved(seat), "#c8a165", "R3", material="PEEK"),
        "insert_mx": P(_shape(ins).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).moved(seat), "#c8a165",
                       "R3", material="PEEK"),
        "camera_bracket": P(_shape(M.BRKT.build()).moved(seat), "#b9c0c7", "R5", material="5052"),
        "d405": P(_shape(M.D405.build()).moved(_location(t_cam)), "#22262b", "R4 (Intel RealSense D405)"),
        "carrier": P(M.CARR.build(), "#d6eef7", "R8", opacity=0.75, material="fused quartz"),
        "hotel_plate": P(M.HOTEL.build("plate"), "#cfd4d9", "R9", material="6061"),
        "hotel_lid": P(M.HOTEL.build("lid"), "#cfe3f0", "R9", opacity=0.35, material="polycarbonate"),
        "pod_plate": P(M.POD.build("plate"), "#cfd4d9", "R10", material="6061"),
        "pod_lid": P(M.POD.build("lid"), "#cfe3f0", "R10", opacity=0.35, material="polycarbonate"),
        "fiducial": P(M.FIDU.build(), "#e9ecef", "R6", material="6061"),
        "vl_marker": P(M.VLM.build(), "#b9c0c7", "R7", material="5052"),
    }


def safety():
    """The safety and control panel (design/safety/cad/panel.py), turned so its subpanel stands upright: panel
    +y (up the subpanel) -> +z, panel +z (toward the door) -> -y (toward the viewer at the front)."""
    import cadquery as cq
    M = _load(ROOT / "design/safety/cad/panel.py", "safety_panel")
    out = {}
    for n, d in M.build().items():
        if d.get("shape") is None:
            continue
        d = dict(d)
        d["shape"] = _shape(d["shape"]).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)
        out[n] = d
    return out


MODELS = {"growth": ("design/growth/cad/model.py", growth),
          "insitu": ("design/in-situ/cad/model.py", insitu),
          "mechanical": ("design/mechanical/cad/model.py", mechanical),
          "robotics": ("design/robotics/cad/model.py", robotics),
          "safety": ("design/safety/cad/panel.py", safety)}


def tess(shape) -> list[tuple[np.ndarray, np.ndarray, tuple]]:
    """[(points (n, 3) float32, triangles (m, 3) int32, bbox center)] for each solid of the shape."""
    import cadquery as cq
    sh = _shape(shape)
    solids = sh.Solids() if hasattr(sh, "Solids") else []
    if not solids:
        solids = [sh]
    out = []
    for so in solids:
        try:
            vs, tris = so.tessellate(TOL, ANG)
        except Exception:
            continue
        if not tris:
            continue
        pts = np.array([(v.x, v.y, v.z) for v in vs], dtype=np.float32)
        out.append((pts, np.asarray(tris, dtype=np.int32), tuple(pts.mean(axis=0))))
    return out


def key_for(name: str) -> str:
    rel, _ = MODELS[name]
    h = hashlib.sha256()
    for f in sorted((ROOT / rel).parent.rglob("*.py")):
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def get(name: str) -> dict:
    """name -> {part: dict(color, opacity, material, bom, solids=[(pts, tris, center)])}, from the cache if current."""
    CACHE.mkdir(exist_ok=True)
    k = key_for(name)
    f = CACHE / f"{name}-{k}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    t0 = time.time()
    parts = MODELS[name][1]()
    print(f"[meshcache] {name}: built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    out = {}
    for n, d in parts.items():
        if not isinstance(d, dict) or d.get("shape") is None:
            continue
        sol = tess(d["shape"])
        if sol:
            out[n] = dict(color=d.get("color") or "#b0b0b0", opacity=float(d.get("opacity", 1.0) or 1.0),
                          material=d.get("material"), bom=d.get("bom"), solids=sol)
    f.write_bytes(pickle.dumps(out, protocol=pickle.HIGHEST_PROTOCOL))
    print(f"[meshcache] {name}: {sum(len(v['solids']) for v in out.values())} solids, "
          f"{sum(len(s[1]) for v in out.values() for s in v['solids'])} triangles, {time.time() - t0:.0f} s", flush=True)
    return out


if __name__ == "__main__":
    for nm in sys.argv[1:] or list(MODELS):
        get(nm)
