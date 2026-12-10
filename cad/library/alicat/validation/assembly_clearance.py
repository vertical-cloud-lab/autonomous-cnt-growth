"""Free length above each MFC's DB-9 and DC jack in the growth assembly.

    python cad/library/alicat/validation/assembly_clearance.py [out.json]


Builds design/growth/cad/model.py (run configuration) and sweeps a keep-out column up from each connector along the
MFC's local +z (40 x 18 mm for a DB-9 cable hood, 14 x 14 mm for the DC jack plug), reporting the first part it meets.
While _swagelok.HEX_TOP is missing (removed in ed87684, still used by cad/library/agilent/KASW025025/build.py) it
supplies the old value, 2.2, at run time.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "cad/library/swagelok"))
import _swagelok  # noqa: E402
if not hasattr(_swagelok, "HEX_TOP"):
    _swagelok.HEX_TOP = 2.2
spec = importlib.util.spec_from_file_location("growth_model", ROOT / "design/growth/cad/model.py")
m = importlib.util.module_from_spec(spec)
sys.modules["growth_model"] = m
spec.loader.exec_module(m)
import cadquery as cq  # noqa: E402

sys.path.insert(0, str(ROOT / "cad/library/alicat"))
import _mc  # noqa: E402

t0 = time.time()
P = m.build(m.Params())
print("built", len(P), "parts in", round(time.time() - t0), "s", flush=True)
H = _mc.H
out = {}


def solids(v):
    return [s for s in v["shape"].vals() if isinstance(s, cq.Shape)]


boxes = {k: [(s, s.BoundingBox()) for s in solids(v)] for k, v in P.items()}

for name in sorted(k for k in P if k.startswith("mfc_")):
    bb = P[name]["shape"].val().BoundingBox()
    ext = (round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2))
    tX, tY, tZ = bb.xmin + 0.25, bb.ymax, bb.zmax          # x' = R x + t with R_MFC: x->-Z, y->+X, z->-Y
    res = {"bbox_extent_xyz": ext, "t": [round(tX, 2), round(tY, 2), round(tZ, 2)]}
    for feat, (xc, hx), (yc, hy), z0 in (("DB-9 hood", (_mc.DB9_X, 20.0), (_mc.DB9_Y, 9.0), H + 0.8),
                                          ("DC jack plug", (_mc.DC_JACK[0], 7.0), (_mc.DC_JACK[1], 7.0), H)):
        z1 = H + 400.0
        gx = sorted([yc - hy + tX, yc + hy + tX])
        gy = sorted([-z0 + tY, -z1 + tY])
        gz = sorted([-(xc - hx) + tZ, -(xc + hx) + tZ])
        col = cq.Solid.makeBox(gx[1] - gx[0], gy[1] - gy[0], gz[1] - gz[0], cq.Vector(gx[0], gy[0], gz[0]))
        cb = col.BoundingBox()
        best = None
        for k, lst in boxes.items():
            if k == name:
                continue
            for s, b in lst:
                if b.xmax < cb.xmin or b.xmin > cb.xmax or b.ymax < cb.ymin or b.ymin > cb.ymax or b.zmax < cb.zmin or b.zmin > cb.zmax:
                    continue
                try:
                    inter = col.intersect(s)
                except Exception:
                    continue
                if inter.Volume() < 1e-3:
                    continue
                ib = inter.BoundingBox()
                free = (tY - ib.ymax) - z0                    # local z of the nearest hit, above the start
                if best is None or free < best[0]:
                    best = (free, k)
        res[feat] = {"free_mm": round(best[0], 1) if best else None, "first_part": best[1] if best else "none within 400 mm",
                     "column_local": {"x": [round(xc - hx, 1), round(xc + hx, 1)], "y": [round(yc - hy, 1), round(yc + hy, 1)],
                                      "z_from": round(z0, 1)}}
    out[name] = res
    print(name, json.dumps(res), flush=True)
Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("assembly_clearance.json")).write_text(json.dumps(out, indent=1) + "\n")
print("total", round(time.time() - t0), "s")
