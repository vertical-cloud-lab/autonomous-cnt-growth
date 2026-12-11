#!/usr/bin/env python3
"""Markdown tables for the README and the run report (run 8), from summarize.py's and
summarize_dissolution.py's outputs in out/: summary_conditions.csv, arrhenius.json and
dissolution_summary.json. Writes out/report_tables.md. Every value is mean ± SD over seeds (n given).

    python report_tables.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def pm(row, key, nd=2, scale=1.0):
    m, s = row.get(f"{key}_mean"), row.get(f"{key}_sd")
    if m in (None, ""):
        return "n/a"
    m = float(m) * scale
    if s in (None, "", "None"):
        return f"{m:.{nd}f}"
    return f"{m:.{nd}f} ± {float(s) * scale:.{nd}f}"


def main():
    rows = list(csv.DictReader(open(OUT / "summary_conditions.csv")))
    arr = json.loads((OUT / "arrhenius.json").read_text())
    wl = next(k for k in rows[0] if k.startswith("C_bound_") and k.endswith("ps_mean"))[len("C_bound_"):-len("_mean")]
    t0, t1 = (float(x) for x in wl[:-2].split("_"))
    tm = (t0 + t1) / 2  # rates are counts divided by the window's mid time
    L = []
    base = [r for r in rows if r["variant"] == "base"]
    L += [f"**Temperature series** (Fe65 in 28 C2H4 + 20 H2; counts are means over {wl.replace('_', ' to ').replace('ps', ' ps')}; "
          "mean ± SD over seeds):", "",
          "| T (K) | Seeds | C bound per ps, first 10 ps | Fraction of C bound | Fraction of C-H bonds broken | "
          "Bound C with no H | Net change in H2 molecules | H atoms on Fe | C dissolved | Lindemann index, 50 to 60 ps | Fe T (K) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in base:
        h2 = (f"{float(r['h2_release_mean']) * tm:+.1f} ± {float(r['h2_release_sd']) * tm:.1f}"
              if r.get("h2_release_sd") not in (None, "", "None") else f"{float(r['h2_release_mean']) * tm:+.1f}")
        L.append(f"| {r['T_K']} | {r['n_seeds']} | {pm(r, 'uptake_10ps')} | {pm(r, 'f_C_bound')} | {pm(r, 'f_CH_broken')} | "
                 f"{pm(r, 'f_bound_C_bare')} | {h2} | {pm(r, f'H_on_Fe_{wl}', 1)} | {pm(r, f'C_dissolved_{wl}', 2)} | "
                 f"{pm(r, 'lindemann_50_60ps', 3)} | {pm(r, 'T_Fe_mean_K', 0)} |")
    names = {"ch_scission": "C-H bonds broken per ps", "uptake_10ps": "C bound per ps, first 10 ps",
             "h2_release": "net H2 release per ps", "dissolution": "C dissolved per ps",
             "full_dehydrogenation": "bound C with no H left, per ps"}
    L += ["", "**Apparent activation energies** (slope of ln rate against 1/kT; bootstrap over seeds within each "
          "temperature, 4000 resamples):", "", "| Rate | Ea (eV) | 68 % interval | 95 % interval | Runs used per T |",
          "|---|---|---|---|---|"]
    for k, a in arr.items():
        if not a:
            L.append(f"| {names.get(k, k)} | not defined (no positive rates at two or more temperatures) | | | |")
            continue
        L.append(f"| {names.get(k, k)} | {a['Ea_eV']:.2f} | {a['Ea_p16_eV']:.2f} to {a['Ea_p84_eV']:.2f} | "
                 f"{a['Ea_p2.5_eV']:.2f} to {a['Ea_p97.5_eV']:.2f} | "
                 + ", ".join(f"{T} K: {n}" for T, n in a["n_per_T"].items())
                 + (f" ({a['n_zero_rate_runs_dropped']} runs with a zero or negative rate left out, so the value is biased upward)" if a.get("n_zero_rate_runs_dropped") else "") + " |")
    others = [r for r in rows if r["variant"] != "base"]
    if others:
        Tv = others[0]["T_K"]
        comp = [r for r in rows if r["T_K"] == Tv and r["variant"] in ("base", "R7.5", "R9.5", "noH2", "H2x3", "H2x0",
                                                                        "C2H4x0.5", "C2H4x2")]
        L += ["", f"**Particle size and gas at {Tv} K** (intensive measures; both sizes have 15 to 16 Å² of particle "
              "surface per C2H4):", "",
              "| Case | Seeds | C bound per nm² per ps, first 10 ps | Fraction of C bound | Fraction of C-H bonds broken | "
              "Bound C with no H | Lindemann index, 50 to 60 ps |", "|---|---|---|---|---|---|---|"]
        lab = {"base": "Fe65 (R 6 Å)", "R7.5": "Fe169 (R 7.5 Å)", "R9.5": "Fe331 (R 9.5 Å)"}
        for r in comp:
            L.append(f"| {lab.get(r['variant'], r['variant'])} | {r['n_seeds']} | {pm(r, 'uptake_per_nm2_ps')} | "
                     f"{pm(r, 'f_C_bound')} | {pm(r, 'f_CH_broken')} | {pm(r, 'f_bound_C_bare')} | {pm(r, 'lindemann_50_60ps', 3)} |")
    dfile = OUT / "dissolution_summary.json"
    if dfile.exists():
        d = json.loads(dfile.read_text())
        w0, w1 = d["window_ps"]
        L += ["", f"**Carbon from the surface into the particle** (20 bare C adatoms on Fe65, no gas; means over "
              f"{w0:g} to {w1:g} ps; mean ± SD over seeds):", "",
              "| T (K) | Seeds | Inside the hull by > 0.5 Å | Deeper than 1.0 Å (subsurface) | 6 or more Fe neighbors | "
              "Mean depth (Å) | In C chains of 3 or more |", "|---|---|---|---|---|---|---|"]
        for T, r in d["by_T"].items():
            f = lambda k, nd=2: (f"{r[k + '_mean']:.{nd}f}" + (f" ± {r[k + '_sd']:.{nd}f}" if r.get(k + "_sd") is not None else ""))  # noqa: E731
            L.append(f"| {T} | {r['n_seeds']} | {f('f_in05')} | {f('f_sub')} | {f('f_cn6')} | {f('depth')} | {f('f_chain')} |")
        tr = d.get("trend_vs_T") or {}
        if tr:
            nm = {"f_in05": "inside by > 0.5 Å", "f_sub": "subsurface", "f_cn6": "6 or more Fe neighbors",
                  "depth": "mean depth (Å)", "f_chain": "C chains"}
            L += ["", "Change per 100 K (least-squares slope; 95 % bootstrap interval over seeds): "
                  + "; ".join(f"{nm[k]} {v['slope_per_100K']:+.3f} ({v['p2.5']:+.3f} to {v['p97.5']:+.3f})"
                              for k, v in tr.items()) + "."]
    (OUT / "report_tables.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
