"""Export the cell mesh for rendering: node ids and coordinates (mm), linear tets (the C3D10 corner nodes) and the
part of each tet. Run with the system python (gmsh 4.14, the same mesh as the thermal cases):

    python3 simulation/thermal-fea/viz/export_mesh.py --level coarse

Writes out/cell/<level>/vizmesh_<hash>.npz (git-ignored; regenerate).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cell"))
from run import OUT, Model  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="coarse")
    a = ap.parse_args()
    m = Model(a.level)
    ids = np.array(sorted(m.xyz))
    pos = {n: i for i, n in enumerate(ids)}
    xyz = np.array([m.xyz[n] for n in ids])
    parts = list(m.elems)
    tets, pid = [], []
    for k, part in enumerate(parts):
        for _, c in m.elems[part]:
            tets.append([pos[n] for n in c[:4]])
            pid.append(k)
    out = OUT / a.level / f"vizmesh_{m.mesh_hash}.npz"
    np.savez_compressed(out, ids=ids, xyz=xyz, tets=np.array(tets), pid=np.array(pid), parts=np.array(parts))
    print(out)


if __name__ == "__main__":
    main()
