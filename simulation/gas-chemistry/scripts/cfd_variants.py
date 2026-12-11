"""Run 2's tube sensitivity runs carried through the chemistry (BYU feed, 1200 sccm, preheat 750 C).

Run 2 ran its 1200 sccm, 750 C tube case (simulation/cfd/tube/out/profile_byuA-1200sccm-750C-*.csv):

  mesh        coarse, medium (the profiles.csv mesh) and fine
  wall shape  the furnace wall beyond MTI's chart: 0.3 and 0.7 of the rise at the end-cap face against 0.5 in
              the baseline (medium), and MTI's stated 60 mm uniform zone with a Gaussian fall (gauss085)
  buoyancy    a 3-D gas-only tube with gravity off (3d-g0) and on (3d-g1), same mesh, same wall temperature

Each variant's mixing-cup gas temperature is imposed on this folder's plug flow (energy equation off, reading
A of cfd_rerun.py, at the reacting gas's own velocity), followed by the 0.2 s substrate zone at 750 C, for
each mechanism. Factors are taken against the right reference: mesh and wall shape against the medium
baseline, buoyancy against the 3-D run with gravity off (the 3-D mesh differs from the axisymmetric one).
The spread is run 2's own field uncertainty carried to the species at the catalyst. Each file's SHA-256 goes
in the output, so a later version of a profile is a rerun, not a silent change.

    python simulation/gas-chemistry/scripts/cfd_variants.py [--mechs creck aramco3 norinaga] [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import cfd_rerun as R

TUBE = R.REPO / "simulation" / "cfd" / "tube" / "out"
CASE = "byuA-1200sccm-750C"
VARIANTS = {  # name: (group, reference)
    "medium": ("baseline", None),
    "coarse": ("mesh", "medium"), "fine": ("mesh", "medium"),
    "medium-gcap03": ("wall shape", "medium"), "medium-gcap07": ("wall shape", "medium"),
    "medium-gauss085": ("wall shape", "medium"),
    "3d-g0": ("3-D, gravity off", None), "3d-g1": ("buoyancy", "3d-g0"),
}
KEYS = ["CH4", "C2H2", "C2H6", "C3H6", "C4H4", "C4H6", "C6H6", "H2"]


def load_variant(v: str) -> dict:
    path = TUBE / f"profile_{CASE}-{v}.csv"
    rows = list(csv.DictReader(open(path)))
    x = np.array([float(r["x_mm"]) for r in rows])
    T = np.array([float(r["T_bulk_K"]) for r in rows])
    return {"comp": "byuA", "q": 1200.0, "t_set": 750.0, "s_mm": x - R.X_INLET, "T_bulk_K": T,
            "file": str(path.relative_to(R.REPO)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "T_bulk_max_C": float(T.max() - 273.15), "T_bulk_out_C": float(T[-1] - 273.15)}


def job(args):
    v, c, mech = args
    r = R.run((v, c, mech, "A bulk"))
    r.pop("track", None)
    r.update(variant=v, file=c["file"], sha256=c["sha256"], T_bulk_max_file_C=c["T_bulk_max_C"])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mechs", nargs="*", default=["creck", "aramco3", "norinaga"])
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    R.OUT.mkdir(parents=True, exist_ok=True)
    cases = {v: load_variant(v) for v in VARIANTS}
    jobs = [(v, c, m) for m in a.mechs for v, c in cases.items()]
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(job, jobs))
    by = {(r["mech"], r["variant"]): r for r in res if "error" not in r}
    summary = {}
    for m in a.mechs:
        s = {}
        for v, (group, ref) in VARIANTS.items():
            if ref is None or (m, v) not in by or (m, ref) not in by:
                continue
            s[v] = {"group": group, "against": ref,
                    "t_within_50K_ratio": by[(m, v)]["t_within_50K_s"] / by[(m, ref)]["t_within_50K_s"],
                    **{k: math.log10(by[(m, v)]["X_cat"][k] / by[(m, ref)]["X_cat"][k]) for k in KEYS
                       if by[(m, v)]["X_cat"][k] > 0 and by[(m, ref)]["X_cat"][k] > 0}}
        summary[m] = s
    out = {"case": CASE, "substrate_zone": "0.2 s at 750 C", "summary_log10_factor": summary, "results": res,
           "wall_s": time.time() - t0}
    (R.OUT / "tube_variants.json").write_text(json.dumps(out, indent=1, default=float))
    with open(R.OUT / "tube_variants.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mech", "variant", "group", "against", "T_bulk_max_C", "t_within_50K_s", "t_ratio"]
                   + [f"{k}_ppm_cat" for k in KEYS] + [f"{k}_log10_factor" for k in KEYS])
        for r in res:
            if "error" in r:
                w.writerow([r["mech"], r["variant"], "error"] + r["error"][:1])
                continue
            g, ref = VARIANTS[r["variant"]]
            sm = summary.get(r["mech"], {}).get(r["variant"], {})
            w.writerow([r["mech"], r["variant"], g, ref or "", f"{r['T_bulk_max_file_C']:.2f}",
                        f"{r['t_within_50K_s']:.4f}", f"{sm['t_within_50K_ratio']:.4f}" if sm else ""]
                       + [f"{1e6 * r['X_cat'][k]:.5g}" for k in KEYS]
                       + [f"{sm[k]:+.3f}" if k in sm else "" for k in KEYS])
    print(f"{len(res)} runs in {time.time() - t0:.0f} s; errors: {sum('error' in r for r in res)}")
    for m, s in summary.items():
        for v, d in s.items():
            print(f"{m:9s} {v:16s} t x{d['t_within_50K_ratio']:.3f}  "
                  + "  ".join(f"{k} {d[k]:+.3f}" for k in ("CH4", "C2H2", "C4H6", "C6H6") if k in d))


if __name__ == "__main__":
    main()
