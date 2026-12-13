#!/usr/bin/env python3
"""Case lists for the ORC campaign (one JSON spec per line; case.sbatch runs line SLURM_ARRAY_TASK_ID + 1).

    python orc/specs.py            writes orc/specs/{base,mesh,rays,sweep,coupons}.jsonl

- base:  the two reference cases the others restart from: BYU A (500 H2 + 700 C2H4 sccm, 950 C, quartz carrier,
         bare 20 mm coupon) and the run 1 validation recipe (H2/Ar 60/40, 1200 sccm, forest), coarse mesh.
- mesh:  the same two recipes on the medium and fine meshes (mesh convergence; each starts from a uniform field).
         Each carries a velocity damping above 2 m/s (UMax): the runner's medium mesh ran away in a few cells beside
         two stage posts without it, and kept 122 runaway cells there even with it (BRIEF.md: fix those cells
         first). Converged gas peaks at 0.8 m/s, so the damping must end idle; post.py reports the peak speed and the
         cells at the cap ("gas_speed").
- rays:  the BYU A case at coarse with 48 and 96 fvDOM directions instead of 24 (the viewport glass runs cooler
         here than in run 1's exact view factors, see out/README.md).
- sweep: the 64-run scrambled Sobol design in doe/orc_design.csv, each restarted from base/byua and run 5,000
         iterations. The coupon settles within 1,000, but with the preheater on the inlet hardware warms slowly: on
         the runner recipe A's inlet coupling read 253, 262, 292 C at iterations 1,500, 1,700 and 3,400 (settling
         constant about 960 iterations). post.py compares every part's hottest cell between the last two writes
         (4,500 and 5,000; "parts_change"), and a case whose largest change exceeds 2 K is continued.
- coupons: coupon side (10, 12, 15, 18, 20 mm) x carrier (quartz, SiC) x heated field (the 1 in. button as drawn,
         or a 2 in. button with a 36.6 mm heated field), BYU A at 950 C, from a uniform start: the uniform zone
         against coupon size for the substrate run's coupon format (DEC-201). Each geometry builds its own mesh.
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
                        iters=it, writeInterval=1000, UMax=2.0))
        out.append(dict(name=f"mesh_h2ar60_{lvl}", mesh=lvl, mesh_build=[lvl, False], gas=H2AR, sccm=1200.0,
                        iters=it, writeInterval=1000, UMax=2.0))
    return out


def rays():
    return [dict(name=f"rays_byua_{p}x{t}", mesh="coarse_bare", gas=BYUA, sccm=1200.0, nPhi=p, nTheta=t,
                 iters=1500, writeInterval=500, init_from="base_byua") for p, t in ((3, 4), (4, 6))]


def sweep():
    out = []
    with open(ROOT / "doe" / "orc_design.csv") as fh:
        for r in csv.DictReader(fh):
            out.append(dict(name=r["run"], mesh="coarse_bare", gas=json.loads(r["gas"]), sccm=float(r["sccm"]),
                            T_set_C=float(r["T_set_C"]), T_inlet=float(r["T_inlet"]), iters=5000,
                            writeInterval=500, init_from="base_byua", mesh_from="base_byua"))
    return out


TWO_IN = {"btn_r": 25.4, "rec_r": 9.15, "elem_r": 18.3}   # 2 in. alumina button, heated field 36.6 mm across


def coupons():
    out = []
    for side in (10, 12, 15, 18, 20):
        for heater, var in (("1in", {}), ("2in", TWO_IN)):
            v = dict(var, sub=[side, side, 0.5])
            mname = f"coarse_bare_c{side}_{heater}"
            for carrier in ("quartz", "sic"):
                out.append(dict(name=f"coupon_{side}_{carrier}_{heater}", mesh=mname,
                                mesh_build=["coarse", True, v, mname], variant=v, carrier=carrier, gas=BYUA,
                                sccm=1200.0, iters=3000, writeInterval=1000))
    return out


def main():
    d = HERE / "specs"
    d.mkdir(exist_ok=True)
    for name, f in (("base", base), ("mesh", mesh), ("rays", rays), ("sweep", sweep), ("coupons", coupons)):
        rows = f()
        (d / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"{name}: {len(rows)} cases")


if __name__ == "__main__":
    main()
