#!/usr/bin/env python3
"""Case lists for the reactor-options mesh checks on ORC (one JSON spec per line), in the parent ORC campaign's
format (../../orc/specs.py):

- b_mesh: option B2 (bottom and top heaters at 950 C, preheater off, BYU recipe A at 1200 sccm, 15 mm coupon) on the
          medium and fine meshes of the cell with the top heater. Run by ../../orc/case.sbatch, which builds each
          mesh once (mesh_build) and then runs cht/case.py, post.py and chem/loop.py. Each carries the parent mesh
          list's velocity damping above 2 m/s (UMax): the parent model's medium mesh ran away in a few cells beside
          two stage posts without it (../../orc/BRIEF.md, step 6, applies here too).
- c_mesh: option C (hot-wall tube, growth furnace 750 C, preheater 750 C) on the medium and fine meshes of
          options/c_mesh.py. Run by c_case.sbatch: c_mesh.py, c_case.py, c_post.py, c_window_stress.py.

    python options/orc/specs.py         writes options/orc/specs/{b_mesh,c_mesh}.jsonl
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BYUA = {"H2": 500, "C2H4": 700}
VAR_B = {"sub": [15, 15, 0.5], "top_heater": {"gap": 8.0}}


def b_mesh():
    out = []
    for lvl, it in (("medium", 4000), ("fine", 6000)):
        m = f"{lvl}_bare_sub15_topB"
        out.append(dict(name=f"optB2_top950_pre0_{lvl}", mesh=m, mesh_build=[lvl, True, VAR_B, m], variant=VAR_B,
                        gas=BYUA, sccm=1200.0, T_inlet=315.0, T_set_C=950.0, T_set_top_C=950.0, carrier="quartz",
                        coil="bare", iters=it, writeInterval=1000, UMax=2.0))
    return out


def c_mesh():
    return [dict(name=f"c_pre750_{lvl}", preheat="750", mesh=f"c_{lvl}", mesh_level=lvl, iters=it, writeInterval=1000)
            for lvl, it in (("medium", 4000), ("fine", 6000))]


def main():
    d = HERE / "specs"
    d.mkdir(exist_ok=True)
    for name, f in (("b_mesh", b_mesh), ("c_mesh", c_mesh)):
        rows = f()
        (d / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"{name}: {len(rows)} cases")


if __name__ == "__main__":
    main()
