#!/usr/bin/env python3
"""Is the C2H4 deposition rate calibrated on BYU's beams consistent with the classical pyrolytic
carbon kinetics and with BYU's own direct coating rates? (labeled "Simulation")

Compared, all as an effective first-order surface rate constant k_s (m/s; deposition rate in mol
C2H4 per m2 of carbon surface per s = k_s c_C2H4) in BYU's recipe (C2H4 338 + H2 311 sccm,
x_C2H4 = 0.521, about 86 kPa in Provo):

* this run's fit (calibrate_byu.py, out/calibrate_byu.json): k_s(900 C) and Ea, with their SDs;
* Li et al. 2008 (Compos. Sci. Technol. 68:1097, Table 1): k = 72.4 m/s exp(-155 kJ/mol / RT) for
  C2H4, times their hydrogen inhibition K/(K + [H2]/[C2H4]) with K = 1.104 (Li et al. 2007);
* Norinaga et al. 2006 (Carbon 44:1790) at 900 C, pure C2H4 at 2-15 kPa and 0.25-1 s (Run 10's
  computed k_s), carried to 44.8 kPa of C2H4 with their apparent order 0.60-0.71 and given the same
  hydrogen inhibition;
* BYU's radial coating rates at 900 C in the same recipe (Roberts 2026, Table 1) and in a similar
  one (Bowden 2023), converted with the deposit density 1800 kg/m3 (Snow 2020).
* A non-BYU CNT assembly with another precursor, as a cross-check of "CNT surfaces against classical
  pyrocarbon kinetics": Faraji 2015's acetylene CVI of stacked aligned CNT sheets (800 C, 4.0 kPa
  C2H2, no H2; TEM diameters) against Li 2008's C2H2 rate constant.

Also: the set-point offset Hart 2006 measured in a 22 mm tube (sample 35 C hotter than the
controller) applied to the beam data, as a bracket on what "900 C" means in a tube furnace.

    python kinetics_check.py [--out out]

Writes out/kinetics_check.json, .md and out/fig_kinetics_check.png. Run time a few seconds.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

import gas_props as gp

HERE = Path(__file__).resolve().parent
VD = HERE.parent / "validation-data"
R = gp.R
M_C = 12.011e-3
RHO_PYC = 1800.0                      # kg/m3, Snow 2020 p. 11 (as calibrate_byu.py)
P_PROVO = 86.0e3
X_C2H4 = 0.521                        # 338 / (338 + 311)
H2_OVER_C2H4 = 311.0 / 338.0
K_INHIB = 1.104                       # Li 2007 Eqs. 12-13 (C2H4)
OFFSET_C = 35.0                       # Hart 2006 thesis p. 234: inside the 22 x 26 mm tube reads about 35 C above the controller


def read_csv(path: Path) -> list[dict]:
    with open(path) as fh:
        return list(csv.DictReader([ln for ln in fh if not ln.startswith("#")]))


def c_c2h4(T_K: float, x: float = X_C2H4, P: float = P_PROVO) -> float:
    return x * P / (R * T_K)


def k_from_radial(v_nm_min: float, T_K: float) -> float:
    """k_s (m/s) that gives a radial deposit growth of v at the outside gas: v = 2 k c M_C / rho."""
    return v_nm_min * 1e-9 / 60.0 * RHO_PYC / (2.0 * c_c2h4(T_K) * M_C)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()

    cal = json.loads((HERE / "out" / "calibrate_byu.json").read_text())["fit"]
    k900, sdlog, Ea, Ea_sd = cal["k900_m_s"], cal["k900_sd_log"], cal["Ea_kJ_mol"] * 1e3, cal["Ea_sd_kJ_mol"] * 1e3
    inhib = K_INHIB / (K_INHIB + H2_OVER_C2H4)

    pyc = read_csv(VD / "infiltration" / "pyc_deposition_rate_ethylene_compiled.csv")
    li = [r for r in pyc if r["source_key"] == "Li2008" and r["precursor"] == "C2H4"][0]
    A_li, E_li = float(li["A_m_s"]), float(li["Ea_kJ_mol"]) * 1e3

    def k_fit(T_K):
        return k900 * math.exp(-Ea / R * (1.0 / T_K - 1.0 / 1173.15))

    def k_li(T_K):
        return A_li * math.exp(-E_li / (R * T_K)) * inhib

    # Norinaga 2006 at 900 C, carried to 44.8 kPa C2H4 with the apparent order (Run 10's rows)
    nor = [r for r in pyc if r["source_key"] == "Norinaga2006" and r["p_total_kPa"]]
    orders = [float(r["order"]) for r in pyc if r["source_key"] == "Norinaga2006" and r["order"] and not r["p_total_kPa"]]
    p_byu_kPa = X_C2H4 * P_PROVO / 1e3
    nor_rows = []
    for r in nor:
        p = float(r["p_total_kPa"])
        k = float(r["k_surface_m_s"])
        lo = k * (p_byu_kPa / p) ** (max(orders) - 1.0) * inhib
        hi = k * (p_byu_kPa / p) ** (min(orders) - 1.0) * inhib
        nor_rows.append({"p_kPa": p, "tau_s": float(r["residence_time_s"]), "k_measured_m_s": k,
                         "k_byu_recipe_low": min(lo, hi), "k_byu_recipe_high": max(lo, hi)})
    nor_15 = [r for r in nor_rows if r["p_kPa"] == 15.0]

    # BYU radial coating rates at 900 C (Run 10: byu_short_infiltration_diameter.csv)
    rad = read_csv(VD / "infiltration" / "byu_short_infiltration_diameter.csv")
    rob = {float(r["time"]): float(r["diameter"]) for r in rad if r["source_key"] == "Roberts2026"}
    bow = sorted((float(r["time"]), float(r["diameter"])) for r in rad if r["source_key"] == "Bowden2023")
    v_rob_0_30 = (rob[30.0] - rob[0.0]) / 2.0 / 0.5             # nm/min radial, 0-30 s
    v_rob_15_30 = (rob[30.0] - rob[15.0]) / 2.0 / 0.25          # 15-30 s
    tb = np.array([t for t, _ in bow]) / 60.0
    db = np.array([d for _, d in bow])
    v_bow = float(np.polyfit(tb, db, 1)[0]) / 2.0               # nm/min radial, slope over 2-15.5 min
    T900 = 1173.15
    radial = {"roberts2026_0_30s": {"v_nm_min": v_rob_0_30, "k_m_s": k_from_radial(v_rob_0_30, T900)},
              "roberts2026_15_30s": {"v_nm_min": v_rob_15_30, "k_m_s": k_from_radial(v_rob_15_30, T900)},
              "bowden2023_2_15min": {"v_nm_min": v_bow, "k_m_s": k_from_radial(v_bow, T900)}}

    # Faraji 2015 (Run 10: faraji2015_acetylene_cvi_cnt_sheets.csv): C2H2 at 800 C, 4.0 kPa, kinetically limited
    far = {float(r["time"]): float(r["mean_cnt_diameter"]) for r in read_csv(VD / "infiltration" / "faraji2015_acetylene_cvi_cnt_sheets.csv")}
    li2 = [r for r in pyc if r["source_key"] == "Li2008" and r["precursor"] == "C2H2"][0]
    T800 = 1073.15
    k_li_c2h2 = float(li2["A_m_s"]) * math.exp(-float(li2["Ea_kJ_mol"]) * 1e3 / (R * T800))
    c_c2h2 = 4.0e3 / (R * T800)
    v_li_c2h2 = 2.0 * k_li_c2h2 * c_c2h2 * M_C / RHO_PYC * 1e9 * 60.0          # nm/min radial, no H2 (no inhibition)
    v_far = {"0_60min": (far[60.0] - far[0.0]) / 2.0 / 60.0, "60_120min": (far[120.0] - far[60.0]) / 2.0 / 60.0}
    faraji = {"T_C": 800.0, "p_C2H2_kPa": 4.0, "li2008_c2h2_k_m_s": k_li_c2h2, "li2008_radial_nm_min": v_li_c2h2,
              "measured_radial_nm_min": v_far, "ratio_measured_to_li": {k: v / v_li_c2h2 for k, v in v_far.items()},
              "note": "TEM diameters of dispersed tubes; Faraji's bulk density rises less than these diameters imply (Run 10's note)"}
    # Faraji's dissertation (Run 10: faraji2015phd_cnt_diameter_density_vs_cvi_time.csv): single 20 um sheets, same CVI,
    # TEM diameters at 0 to 80 min (Table 4.1, p. 75); no diffusion limit by the author's account
    phd = sorted((float(r["time"]), float(r["mean_cnt_diameter"])) for r in
                 read_csv(VD / "infiltration" / "faraji2015phd_cnt_diameter_density_vs_cvi_time.csv")
                 if r["series"] == "ch4_single_sheet" and r["mean_cnt_diameter"])
    v_phd = {f"{int(t0)}_{int(t1)}min": (d1 - d0) / 2.0 / (t1 - t0) for (t0, d0), (t1, d1) in zip(phd[:-1], phd[1:])}
    v_phd["0_80min"] = (phd[-1][1] - phd[0][1]) / 2.0 / (phd[-1][0] - phd[0][0])
    faraji["phd_single_sheet_radial_nm_min"] = v_phd
    faraji["phd_ratio_to_li"] = {k: v / v_li_c2h2 for k, v in v_phd.items()}

    # the fit's 900 C beam value read as if the samples sat OFFSET_C above the controller
    k_fit_offset = k_fit(T900 - OFFSET_C)          # intrinsic k at the true temperature equals the fit at the set point
    out = {
        "fit": {"k900_m_s": k900, "k900_sd_log": sdlog, "Ea_kJ_mol": Ea / 1e3, "Ea_sd_kJ_mol": Ea_sd / 1e3,
                "radial_nm_min_900C": 2 * k900 * c_c2h4(T900) * M_C / RHO_PYC * 1e9 * 60},
        "h2_inhibition_factor": inhib,
        "li2008": {"A_m_s": A_li, "Ea_kJ_mol": E_li / 1e3, "k900_byu_recipe_m_s": k_li(T900),
                   "ratio_to_fit_900C": k_li(T900) / k900,
                   "ratio_to_fit_800C": k_li(1073.15) / k_fit(1073.15), "ratio_to_fit_950C": k_li(1223.15) / k_fit(1223.15)},
        "norinaga2006": {"orders": orders, "p_byu_kPa": p_byu_kPa, "rows": nor_rows,
                         "k_byu_recipe_range_15kPa": [min(r["k_byu_recipe_low"] for r in nor_15), max(r["k_byu_recipe_high"] for r in nor_15)],
                         "k_byu_recipe_range_all": [min(r["k_byu_recipe_low"] for r in nor_rows), max(r["k_byu_recipe_high"] for r in nor_rows)]},
        "byu_radial_900C": radial,
        "faraji2015_c2h2_cnt_sheets": faraji,
        "offset": {"offset_C": OFFSET_C, "source": "Hart 2006 MIT thesis p. 234 (22 x 26 mm tube; inside reads higher)",
                   "li_at_true_T_over_fit": k_li(T900 + OFFSET_C) / k900,
                   "fit_Ea_unchanged": "a constant offset shifts 1/T almost uniformly over 800-950 C, so Ea changes by under 6 %"},
    }
    nr = out["norinaga2006"]
    ratios = {"Li 2008 (with H2 inhibition)": out["li2008"]["ratio_to_fit_900C"],
              "Norinaga 2006, 15 kPa carried to 44.8 kPa (low)": nr["k_byu_recipe_range_15kPa"][0] / k900,
              "Norinaga 2006, 15 kPa carried to 44.8 kPa (high)": nr["k_byu_recipe_range_15kPa"][1] / k900,
              "Roberts 2026, 0-30 s": radial["roberts2026_0_30s"]["k_m_s"] / k900,
              "Roberts 2026, 15-30 s": radial["roberts2026_15_30s"]["k_m_s"] / k900,
              "Bowden 2023, 2-15.5 min": radial["bowden2023_2_15min"]["k_m_s"] / k900}
    out["ratio_to_fit_900C"] = ratios
    (a.out / "kinetics_check.json").write_text(json.dumps(out, indent=1))

    # ---- figure: Arrhenius plot ----------------------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    Tc = np.linspace(790, 960, 120)
    TK = Tc + 273.15
    kf = np.array([k_fit(t) for t in TK])
    # 1-sigma band from the fit (log SD of k900 and SD of Ea, taken independent: conservative)
    band = np.sqrt(sdlog**2 + (Ea_sd / R * (1 / TK - 1 / 1173.15)) ** 2)
    ax.fill_between(1000 / TK, kf * np.exp(-band), kf * np.exp(band), color=PAL[0], alpha=0.18, lw=0)
    ax.plot(1000 / TK, kf, color=PAL[0], lw=2.0, label=f"BYU beams, this run's fit (Ea {Ea/1e3:.0f} kJ/mol)")
    ax.plot(1000 / TK, [k_li(t) for t in TK], color=PAL[1], lw=1.8, ls="--",
            label=f"Li 2008 with H2 inhibition (Ea {E_li/1e3:.0f} kJ/mol)")
    ax.plot(1000 / (TK + OFFSET_C), kf, color=PAL[0], lw=1.0, ls=":",
            label=f"fit if the beams sat {OFFSET_C:.0f} C above set point (Hart 2006)")
    x9 = 1000 / T900
    lo, hi = nr["k_byu_recipe_range_15kPa"]
    ax.errorbar([x9 - 0.004], [math.sqrt(lo * hi)], yerr=[[math.sqrt(lo * hi) - lo], [hi - math.sqrt(lo * hi)]], fmt="s",
                color=PAL[2], ms=5, capsize=3, label="Norinaga 2006, 15 kPa, carried to this recipe")
    mk = {"roberts2026_0_30s": ("o", "Roberts 2026, 0-30 s"), "roberts2026_15_30s": ("^", "Roberts 2026, 15-30 s"),
          "bowden2023_2_15min": ("D", "Bowden 2023, 2-15.5 min")}
    for i, (key, (m, lab)) in enumerate(mk.items()):
        ax.plot([x9 + 0.004 * (i + 1)], [radial[key]["k_m_s"]], m, color=PAL[3 + i] if i < 3 else "k", ms=6,
                label=f"{lab} (radial {radial[key]['v_nm_min']:.0f} nm/min)")
    ax.set_yscale("log")
    ax.set_xlabel("1000 / T (1/K)")
    ax.set_ylabel("C2H4 surface rate constant k_s (m/s)\nin BYU's H2 + C2H4 recipe")
    sec = ax.secondary_xaxis("top", functions=(lambda x: 1000 / np.maximum(x, 1e-9) - 273.15, lambda c: 1000 / (c + 273.15)))
    sec.set_xlabel("temperature (C)")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    ax.text(0.99, 0.97, "Simulation (900 C points spread sideways for legibility)", transform=ax.transAxes,
            ha="right", va="top", fontsize=8, color="0.3")
    fig.tight_layout()
    fig.savefig(a.out / "fig_kinetics_check.png", dpi=150)

    md = ["# C2H4 deposition kinetics: the beam calibration against published and BYU coating rates (simulation)", "",
          f"All values are first-order surface rate constants in BYU's recipe (x_C2H4 = {X_C2H4}, {P_PROVO/1e3:.0f} kPa), "
          f"hydrogen inhibition {inhib:.3f} (Li 2007, K = {K_INHIB}) applied to the H2-free sources.", "",
          f"This run's fit: k_s(900 C) = {k900:.2e} m/s (log SD {sdlog:.2f}), Ea = {Ea/1e3:.0f} +/- {Ea_sd/1e3:.0f} kJ/mol.", "",
          "| source | k_s at 900 C (m/s) | ratio to the fit |", "|---|---|---|",
          f"| Li 2008, A {A_li} m/s, Ea {E_li/1e3:.0f} kJ/mol, with inhibition | {k_li(T900):.2e} | {ratios['Li 2008 (with H2 inhibition)']:.1f} |",
          f"| Norinaga 2006, 15 kPa, 0.25-1 s, carried to {p_byu_kPa:.1f} kPa (order {min(orders):.2f}-{max(orders):.2f}) | "
          f"{nr['k_byu_recipe_range_15kPa'][0]:.2e} to {nr['k_byu_recipe_range_15kPa'][1]:.2e} | "
          f"{ratios['Norinaga 2006, 15 kPa carried to 44.8 kPa (low)']:.1f} to {ratios['Norinaga 2006, 15 kPa carried to 44.8 kPa (high)']:.1f} |"]
    for key, (m, lab) in mk.items():
        md.append(f"| {lab}, radial {radial[key]['v_nm_min']:.1f} nm/min | {radial[key]['k_m_s']:.2e} | {radial[key]['k_m_s']/k900:.1f} |")
    md += ["", f"Li 2008 over the fit at 800 C: {out['li2008']['ratio_to_fit_800C']:.1f}; at 950 C: {out['li2008']['ratio_to_fit_950C']:.1f} "
           f"(the activation energies differ: {Ea/1e3:.0f} against {E_li/1e3:.0f} kJ/mol).", "",
           f"If the beams sat {OFFSET_C:.0f} C above the controller, as in Hart 2006's 22 mm tube, Li 2008 at the true temperature "
           f"would be {out['offset']['li_at_true_T_over_fit']:.1f} times the fit: the offset widens the gap rather than closing it.", "",
           f"Cross-check on another CNT assembly and precursor (Faraji 2015, stacked aligned CNT sheets, C2H2 at 800 C and 4.0 kPa, "
           f"no H2): measured radial coating {v_far['0_60min']:.2f} nm/min (0-60 min) and {v_far['60_120min']:.2f} nm/min (60-120 min) "
           f"against {v_li_c2h2:.1f} nm/min from Li 2008's C2H2 rate constant ({k_li_c2h2:.2e} m/s): "
           f"{faraji['ratio_measured_to_li']['0_60min']:.2f} and {faraji['ratio_measured_to_li']['60_120min']:.2f} of it. "
           f"Faraji's dissertation (single 20 um sheets, same CVI, TEM diameters at 0 to 80 min) gives "
           + ", ".join(f"{v:.2f}" for k, v in v_phd.items() if k != "0_80min")
           + f" nm/min over successive intervals ({faraji['phd_ratio_to_li']['0_80min']:.2f} of Li 2008 over 0-80 min). "
           "So the BYU beam fit and Faraji's sheets both coat more slowly than the classical pyrocarbon kinetics, while BYU's "
           "short-forest radial rates (Roberts, Bowden) come within a factor of about 1.6 of Li 2008.", "",
           "Figure: out/fig_kinetics_check.png. Command: `python kinetics_check.py`."]
    (a.out / "kinetics_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
