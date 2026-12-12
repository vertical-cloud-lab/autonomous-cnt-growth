#!/usr/bin/env python3
"""Case lists for the ORC campaign (one JSON spec per line; case.sbatch runs line SLURM_ARRAY_TASK_ID + 1).

    python orc/specs.py            writes orc/specs/{base,mesh,rays,sweep}.jsonl

- base:  the two reference cases the others restart from: BYU A (500 H2 + 700 C2H4 sccm, 950 C, quartz carrier,
         bare 20 mm coupon) and the run 1 validation recipe (H2/Ar 60/40, 1200 sccm, forest), coarse mesh.
- mesh:  the same two recipes on the medium and fine meshes (mesh convergence; each starts from a uniform field).
- rays:  the BYU A case at coarse with 48 and 96 fvDOM directions instead of 24 (the viewport glass runs cooler
         here than in run 1's exact view factors, see out/README.md).
- sweep: the 64-run scrambled Sobol design in doe/orc_design.csv, each restarted from base/byua.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BYUA = {"H2": 500, "C2H4": 700}
H2AR = {"H2": 720, "AR": 480}


def base():
    return [dict(name="base_byua", mesh="coarse_bare", gas=BYUA, sccm=1200.0, iters=3000, writeInterval=1000),
            dict(name="base_h2ar60", mesh="coarse", gas=H2AR, sccm=1200.0, iters=3000, writeInterval=1000)]


def mesh():
    out = []
    for lvl, it in (("medium", 4000), ("fine", 6000)):
        out.append(dict(name=f"mesh_byua_{lvl}", mesh=f"{lvl}_bare", mesh_build=[lvl, True], gas=BYUA, sccm=1200.0,
                        iters=it, writeInterval=1000))
        out.append(dict(name=f"mesh_h2ar60_{lvl}", mesh=lvl, mesh_build=[lvl, False], gas=H2AR, sccm=1200.0,
                        iters=it, writeInterval=1000))
    return out


def rays():
    return [dict(name=f"rays_byua_{p}x{t}", mesh="coarse_bare", gas=BYUA, sccm=1200.0, nPhi=p, nTheta=t,
                 iters=1500, writeInterval=500, init_from="base_byua") for p, t in ((3, 4), (4, 6))]


def sweep():
    out = []
    with open(ROOT / "doe" / "orc_design.csv") as fh:
        for r in csv.DictReader(fh):
            out.append(dict(name=r["run"], mesh="coarse_bare", gas=json.loads(r["gas"]), sccm=float(r["sccm"]),
                            T_set_C=float(r["T_set_C"]), T_inlet=float(r["T_inlet"]), iters=1500,
                            writeInterval=500, init_from="base_byua", mesh_from="base_byua"))
    return out


def main():
    d = HERE / "specs"
    d.mkdir(exist_ok=True)
    for name, f in (("base", base), ("mesh", mesh), ("rays", rays), ("sweep", sweep)):
        rows = f()
        (d / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"{name}: {len(rows)} cases")


if __name__ == "__main__":
    main()
