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


MODELS = {"growth": ("design/growth/cad/model.py", growth),
          "insitu": ("design/in-situ/cad/model.py", insitu),
          "mechanical": ("design/mechanical/cad/model.py", mechanical)}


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
