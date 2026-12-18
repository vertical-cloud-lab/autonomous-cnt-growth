#!/usr/bin/env python3
"""Coupon temperature field on the HeatWave 1 in. button heater, for the coupon-size trade (ping I, PR 70).

Runs the simulation wave's thermal FE model of the reaction cell (CalculiX, `simulation/thermal-fea/` on
`claude/simulation-wave`, pinned below) with three changes, and keeps the coupon's top-face temperatures:

- the coupon resized (SUB in geometry.py), with the 1 mm forest block on its catalyst square, 2 mm narrower
  (a 1 mm bare border, as the deposition carrier's ledge masks it; FOREST). The 20 mm runs keep the wave's
  16 mm forest (--forest-border 2), so they reproduce its coarse case exactly (center 778.6 C);
- the 44 x 32 x 1.6 mm carrier in fused quartz (as designed), molybdenum (the wave's variant) or sintered
  alpha-SiC (added here: Munro 1997, J. Phys. Chem. Ref. Data 26, 1195, doi:10.1063/1.556000);
- after each case, the top-face nodes of the coupon (x, y, T) are written to CSV and summarized: the spread
  (max - min) inside centered squares of growing side, and the largest square within 10, 20 and 40 K
  (+/-5, +/-10, +/-20 K about that square's middle temperature).

The thermal model's own assumptions hold here (its README section 8): the heater element spans only the
recess radius (9.15 mm), contacts are perfect, the gas is conductive but still (no flow), and the forest is a
1 mm block. So this is a first estimate of the uniform zone; the coupled heat-and-flow sibling run
(simulation/coupled-cht/) replaces it when its table lands.

    # the FE code from the pinned commit, into a scratch folder (not committed here)
    git archive f041611 simulation/thermal-fea | tar -x -C /tmp/fea
    RUN1_PY312=/tmp/cadvenv/bin/python python3 design/substrate/thermal/coupon_field.py \
        --fea /tmp/fea/simulation/thermal-fea --level coarse --sizes 20 --forest-border 2 --carriers quartz,moly,sic --tsets 950,750

System python3 needs gmsh (python3-gmsh) and CalculiX 2.21 (calculix-ccx); RUN1_PY312 points at a Python with
trimesh and embreex for the ray-traced view factors (as in the thermal README, section 10).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FEA_COMMIT = "f041611"          # claude/simulation-wave, simulation/thermal-fea as of 2026-12-11

# sintered alpha-SiC (Hexoloy SA class): Munro 1997 Eq. for k(T) = 52000 exp(-1.24e-5 T) / (T + 437), T in C:
# 112 W/m K at 300 K, 53.6 at 800 K, 37.7 at 1200 K; cp from the same paper's fit (about 680, 1090, 1190 J/kg K);
# rho 3160 kg/m3; emissivity 0.85 (oxidized or as-fired SiC, 0.83 to 0.9 over 800 to 1200 K, agent-proposed)
SIC = dict(k=(112.0, 53.6, 37.7), cp=(680.0, 1090.0, 1190.0), rho=3160)
EPS = {"quartz": None, "moly": 0.15, "sic": 0.85}


def squares(x, y, t, side_max, step=0.5):
    """Spread of T inside centered squares of side s (|x|, |y| <= s/2), s from 1 mm up to side_max."""
    rows = []
    s = 1.0
    while s <= side_max + 1e-9:
        m = (np.abs(x) <= s / 2 + 1e-6) & (np.abs(y) <= s / 2 + 1e-6)
        if m.sum() >= 3:
            v = t[m]
            rows.append(dict(side_mm=round(s, 2), n=int(m.sum()), t_min=float(v.min()), t_max=float(v.max()),
                             spread_K=float(v.max() - v.min()), t_mean=float(v.mean())))
        s += step
    return rows


def largest(rows, limit):
    ok = [r["side_mm"] for r in rows if r["spread_K"] <= limit]
    return max(ok) if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fea", default="/tmp/fea/simulation/thermal-fea")
    ap.add_argument("--level", default="coarse")
    ap.add_argument("--sizes", default="20", help="coupon sides in mm, comma-separated")
    ap.add_argument("--carriers", default="quartz,moly,sic")
    ap.add_argument("--tsets", default="950,750")
    ap.add_argument("--gas", default="h2ar60")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--forest-border", type=float, default=1.0,
                    help="bare border around the forest block, mm (2.0 reproduces the wave's 16 mm forest on 20 mm)")
    a = ap.parse_args()

    fea = Path(a.fea).resolve()
    sys.path.insert(0, str(fea / "cell"))
    sys.path.insert(0, str(fea / "fea"))
    import geometry as G  # noqa: E402
    import run as R  # noqa: E402

    R.MAT["sic"] = SIC
    R.EPS_CLEAN["sic"] = EPS["sic"]
    R.EPS_OUT["sic"] = EPS["sic"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    gas_tab = json.loads((R.OUT / "gas_tables.json").read_text())
    summary_path = out / "coupon_field_summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {"cases": {}}
    summary.update(fea_commit=FEA_COMMIT, level=a.level, gas=a.gas,
                   note="thermal FE of the cell (simulation-wave), coupon resized; still gas, perfect contacts, "
                        "element within the 9.15 mm recess radius")

    for size in [float(s) for s in a.sizes.split(",")]:
        G.SUB = (size, size, 0.5)
        fw = max(size - 2 * a.forest_border, 2.0)
        G.FOREST = (fw, fw, 1.0)
        t0 = time.time()
        model = R.Model(a.level)
        print(f"[{time.strftime('%H:%M:%S')}] coupon {size:.0f} mm: mesh {len(model.nodes)} nodes, "
              f"{len(model.cav)} radiating faces, hash {model.mesh_hash} ({time.time() - t0:.0f} s)", flush=True)
        zs = G.Z_FACE + G.CARRIER[2] + G.SUB[2]
        top = [n for n in model.part_nodes("SI") if abs(model.xyz[n][2] - zs) < 1e-6]
        for carrier in a.carriers.split(","):
            for tset in [float(t) for t in a.tsets.split(",")]:
                name = f"coupon{size:.0f}_f{fw:.0f}_{carrier}_{a.gas}_{tset:.0f}"
                case = R.base(gas=a.gas, T_set_C=tset)
                if carrier != "quartz":
                    case.update(part_mat={"CARRIER": carrier}, eps_override={carrier: EPS[carrier]})
                vf = R.view_factor_file(model, case, 2000)
                t1 = time.time()
                res = R.run_case(model, name, case, gas_tab, vf, a.threads)
                z = np.load(R.OUT / a.level / f"{name}_T.npz")
                tmap = dict(zip(z["ids"].tolist(), z["T"].tolist()))
                pts = np.array([[model.xyz[n][0], model.xyz[n][1], tmap[n] - 273.15] for n in top])
                with open(out / f"{name}_top.csv", "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(["x_mm", "y_mm", "T_C"])
                    for p in pts:
                        w.writerow([f"{p[0]:.3f}", f"{p[1]:.3f}", f"{p[2]:.2f}"])
                rows = squares(pts[:, 0], pts[:, 1], pts[:, 2], size)
                r = res["result"]
                summary["cases"][name] = dict(
                    coupon_mm=size, forest_mm=fw, carrier=carrier, T_set_C=tset, gas=a.gas, mesh_hash=model.mesh_hash,
                    nodes=len(model.nodes), top_nodes=len(top), ccx_s=round(time.time() - t1, 1),
                    center_C=r["substrate"]["center"], coupon_min_C=r["SI"]["min"], coupon_max_C=r["SI"]["max"],
                    coupon_mean_C=r["SI"]["mean"], heater_W=r["energy_W"].get("heater"),
                    largest_square_mm={"10K": largest(rows, 10.0), "20K": largest(rows, 20.0), "40K": largest(rows, 40.0)},
                    squares=rows)
                summary_path.write_text(json.dumps(summary, indent=1) + "\n")
                print(f"[{time.strftime('%H:%M:%S')}] {name}: center {r['substrate']['center']} C, coupon "
                      f"{r['SI']['min']}-{r['SI']['max']} C, within 10/20/40 K: "
                      f"{summary['cases'][name]['largest_square_mm']} ({time.time() - t1:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
