#!/usr/bin/env python3
"""Tessellate the growth model's parts (the reconstruction, never vendor CAD) for the mode-shape animation.

    CNT_VENDOR_CAD=off /tmp/sv/bin/python simulation/structural/render_meshes.py   # writes /tmp/run4_meshes.npz

The file stays outside the repo (it is a cache for animate_modes.py). CNT_VENDOR_CAD=off is also set here, and
the script's name says "render", so libcad uses the reconstruction for every library part.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ["CNT_VENDOR_CAD"] = "off"
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geometry  # noqa: E402


def main(out="/tmp/run4_meshes.npz"):
    t0 = time.time()
    m = geometry.load_model()
    P = m.build(m.Params())
    data, names, colors, opac = {}, [], [], []
    for name, d in P.items():
        wp = d["shape"]
        sols = [s for v in wp.vals() for s in (v.Solids() if hasattr(v, "Solids") else [v])]
        if not sols:
            continue
        V, F = [], []
        for s in sols:
            vs, ts = s.tessellate(0.6, 0.35)
            off = len(V)
            V += [(v.x, v.y, v.z) for v in vs]
            F += [(a + off, b + off, c + off) for a, b, c in ts]
        if not F:
            continue
        data[f"v_{len(names)}"] = np.asarray(V, np.float32)
        data[f"f_{len(names)}"] = np.asarray(F, np.int32)
        names.append(name)
        colors.append(str(d.get("color") or "#b0b0b0"))
        opac.append(float(d.get("opacity") or 1.0))
    np.savez_compressed(out, names=np.asarray(names), colors=np.asarray(colors), opacity=np.asarray(opac), **data)
    print(f"{len(names)} parts, {sum(len(v) for k, v in data.items() if k.startswith('f_'))} triangles, {time.time() - t0:.0f} s -> {out}")


if __name__ == "__main__":
    main()
