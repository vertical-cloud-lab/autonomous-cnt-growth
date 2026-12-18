"""Summary table of the preheat-tube runs (tube/out/run_*.json, exposure_*.json, profile_*.csv) as markdown, for the
README and the report: residence and exposure (REQ-302), outlet gas temperature, O-ring and coupling temperatures.

Usage: python summarize.py   (writes tube/out/summary.md and tube/out/summary.json)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

OUT = HERE / "out"


def row(name):
    r = json.loads((OUT / f"run_{name}.json").read_text())
    e = json.loads((OUT / f"exposure_{name}.json").read_text()) if (OUT / f"exposure_{name}.json").exists() else None
    a = np.genfromtxt(OUT / f"profile_{name}.csv", delimiter=",", names=True)

    def at(x, c):
        return float(np.interp(x, a["x_mm"], a[c]))
    d = {"name": name, "case": r["case"], "q_sccm": r["q_sccm"], "t_set_C": r["t_set_C"], "mesh": r["mesh"],
         "shape": r["shape"], "g": r.get("g_cap") if r["shape"] == "chart" else r.get("g100"),
         "T_out_bulk_C": r["T_bulk_outlet_K"] - 273.15, "T_bulk_max_C": r["T_bulk_max_K"] - 273.15,
         "T_quartz_outer_at_oring_C": at(G.X_SEAL0 + 5.0, "T_quartz_outer_K") - 273.15,
         "T_quartz_outer_max_in_coupling_C": float(np.max(a["T_quartz_outer_K"][(a["x_mm"] >= G.X_SEAL0) &
                                                                             (a["x_mm"] <= G.X_SEAL0 + 50.3)])) - 273.15,
         "t_transit_bulk_s": float(a["t_bulk_s"][-1]), "age_out_s": float(a["age_bulk_s"][-1])}
    if e:
        for k in ("heated", "w10", "w25", "w50", "above600C", "transit"):
            d[k] = {q: e[k][q] for q in ("mean", "p05", "p95", "frac_ge_1s")}
    return d


def main():
    names = sorted(p.stem.replace("run_", "") for p in OUT.glob("run_*.json") if "-3d-" not in p.stem)
    rows = [row(n) for n in names]
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1))
    L = ["| Recipe | sccm | Set point (°C) | Mesh, furnace profile | Heated zone (s), mean | Within 25 K (s): mean "
         "[p05, p95] | Share with 1 s within 25 K | Above 600 °C (s), mean | Gas out (°C) | Quartz at O-ring (°C) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for d in sorted(rows, key=lambda d: (d["case"], -d["q_sccm"], d["t_set_C"], d["mesh"], str(d["g"]))):
        prof = f"{d['mesh']}, {d['shape']} {d['g']}"
        if "w25" in d:
            w = d["w25"]
            L.append(f"| {d['case']} | {d['q_sccm']:g} | {d['t_set_C']:g} | {prof} | {d['heated']['mean']:.2f} | "
                     f"{w['mean']:.2f} [{w['p05']:.2f}, {w['p95']:.2f}] | {w['frac_ge_1s'] * 100:.1f} % | "
                     f"{d['above600C']['mean']:.2f} | {d['T_out_bulk_C']:.1f} | {d['T_quartz_outer_at_oring_C']:.0f} |")
        else:
            L.append(f"| {d['case']} | {d['q_sccm']:g} | {d['t_set_C']:g} | {prof} | | | | | {d['T_out_bulk_C']:.1f} | "
                     f"{d['T_quartz_outer_at_oring_C']:.0f} |")
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
