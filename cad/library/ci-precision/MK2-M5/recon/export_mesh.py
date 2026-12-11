"""Tessellate build.py's colored parts for the view checks (CadQuery env). Writes an .npz per state with, for each
part, vertices (mm, head frame) and triangles. Usage: python export_mesh.py OUT_DIR"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for state in ("covered", "open"):
        arrays = {}
        for name, (wp, color) in B.parts(state).items():
            V, F, off = [], [], 0
            for shp in wp.vals():
                if not hasattr(shp, "tessellate"):
                    continue
                v, f = shp.tessellate(0.05, 0.2)
                V += [(p.x, p.y, p.z) for p in v]
                F += [(a + off, b + off, c + off) for a, b, c in f]
                off += len(v)
            arrays[f"{name}__v"] = np.array(V, float)
            arrays[f"{name}__f"] = np.array(F, np.int32)
            arrays[f"{name}__c"] = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
        np.savez_compressed(out / f"mk2m5_{state}.npz", **arrays)
        print(state, len(arrays) // 3, "parts")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/work/mesh")
