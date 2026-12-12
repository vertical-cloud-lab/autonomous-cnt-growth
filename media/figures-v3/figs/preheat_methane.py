"""Gas chemistry (run 3): methane leaving the preheater against its setting, with Plata's measured range.

Replots simulation/gas-chemistry/out/figures/dose_vs_preheat.png (PR 65, scene 9). The old figure had six
species panels and four lines each; at 48 px text that cannot be read. Methane is the species the dose
match leads with (README, "The published thermal-treatment range"), so this keeps methane at the design
flow (BYU feed, 700/500 sccm C2H4/H2, 1200 sccm) with the base mechanism (CRECK C1-C3 HT) in the emphasis
color, Plata's measured preheater output (thesis 2009, Ch. 4 Fig. 3, 860 to 1040 C) as a band, and the
settings where the line enters and leaves the band. The two other mechanisms are given as the window
they predict instead of two more lines.

    python figs/preheat_methane.py
"""
import csv
import io
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

SWEEP = "simulation/gas-chemistry/out/dose/dose_sweep.json"
MATCH = "simulation/gas-chemistry/out/dose/dose_match.csv"
PLATA = "simulation/gas-chemistry/literature/validation_data/plata2009_thesis_effluent.csv"
COND = "BYU feed 1200 sccm"
DATA = Path(__file__).resolve().parents[1] / "data"


def sweep(res, mech):
    rr = sorted([r for r in res if r["case"]["mech"] == mech and r["case"]["condition"] == COND
                 and r["case"]["t_pre"] is not None and "error" not in r], key=lambda r: r["case"]["t_pre"])
    return np.array([r["case"]["t_pre"] for r in rr]), np.array([r["X_exit"]["CH4"] for r in rr]) * 1e6


def main():
    res = json.loads(S.git_show(SIM, SWEEP))["results"]
    plata = {}
    rows = csv.DictReader(ln for ln in S.git_show(SIM, PLATA).decode().splitlines() if not ln.startswith("#"))
    for r in rows:
        if r["condition_id"] in ("F3_1.75A", "F3_2.00A") and r["species"] == "methane":
            plata[float(r["preheat_T_C"])] = float(r["value_ppmv"])
    lo, hi = plata[860.0], plata[1040.0]
    match = [r for r in csv.DictReader(io.StringIO(S.git_show(SIM, MATCH).decode()))
             if r["condition"] == COND and r["species"] == "CH4"]
    win = {}
    for r in match:
        win.setdefault(r["mech"], {})[float(r["Tp_C"])] = float(r["Tpre_needed_C"])
    t_lo, t_hi = win["creck"][860.0], win["creck"][1040.0]
    x, y = sweep(res, "creck")
    # check the committed crossings against the sweep itself (log-linear between the 25 C points)
    for target, t in ((lo, t_lo), (hi, t_hi)):
        assert abs(np.interp(np.log(target), np.log(y), x) - t) < 3.0, (target, t)
    others = [win[m][860.0] for m in ("aramco3", "norinaga")] + [win[m][1040.0] for m in ("aramco3", "norinaga")]
    o_lo, o_hi = min(others), max(others)

    fig, ax = S.frame(f"Set to {t_lo:.0f} to {t_hi:.0f} °C, the preheater makes the methane levels Plata "
                      f"measured in growth runs",
                      tag="SIMULATED, gas chemistry of the preheater (run 3), not validated",
                      rect=(0.17, 0.20, 0.56, 0.55))
    ax.set_yscale("log")
    ax.set_xlim(600, 1000)
    ax.set_ylim(0.5, 6e5)
    ax.axhspan(lo, hi, color=S.FAINT, lw=0, zorder=0)
    ax.plot(x, y, color=S.EMPH, lw=S.LW, zorder=3, solid_capstyle="round")
    for t, v in ((t_lo, lo), (t_hi, hi)):
        ax.plot([t, t], [25, v], color=S.EMPH, lw=2.5, zorder=2)
        ax.plot([t], [v], "o", ms=18, mfc="white", mec=S.EMPH, mew=4, zorder=4)
    ax.text((t_lo + t_hi) / 2, 12, f"{t_lo:.0f} to {t_hi:.0f} °C", ha="center", va="center",
            fontsize=S.TEXT, color=S.EMPH)
    ax.plot([o_lo, o_hi], [2.2, 2.2], color=S.GRAY, lw=10, solid_capstyle="butt", zorder=2)
    ax.text(o_hi + 8, 2.2, f"{o_lo:.0f} to {o_hi:.0f} °C with\ntwo other mechanisms", ha="left", va="center",
            fontsize=S.TEXT, color=S.GRAY, linespacing=1.05)
    S.end_label(ax, 1000, y[-1], "this preheater,\n1200 sccm", color=S.EMPH, dx_px=24, linespacing=1.05)
    S.end_label(ax, 1000, np.sqrt(lo * hi), f"Plata 2009,\nmeasured:\n{lo:,.0f} to\n{hi:,.0f} ppm",
                color=S.DARK, dx_px=24, linespacing=1.05)
    ax.set_yticks([1, 100, 1e4])
    ax.set_yticklabels(["1", "100", "10,000"])
    ax.minorticks_off()
    ax.set_xticks([600, 700, 800, 900, 1000])
    ax.set_xlabel("preheat setting (°C)", labelpad=12)
    ax.set_ylabel("methane leaving the tube (ppm)", labelpad=16)

    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "preheat_methane.csv", "w") as f:
        f.write("preheat_setting_C,methane_ppm_creck_1200sccm\n")
        for a, b in zip(x, y):
            f.write(f"{a:.0f},{b:.4g}\n")

    S.save(fig, "preheat_methane",
           sources=[dict(commit=SIM, path=SWEEP, what="CH4 leaving the tube, CRECK, BYU feed 1200 sccm, 600 to 1000 C"),
                    dict(commit=SIM, path=MATCH, what="settings that match Plata's 860 and 1040 C methane, per mechanism"),
                    dict(commit=SIM, path=PLATA, what="Plata 2009 thesis Ch. 4 Fig. 3, methane at 1.75 and 2.00 A")],
           numbers=dict(plata_methane_ppm={"860 C": lo, "1040 C": hi},
                        creck_window_C=[round(t_lo, 1), round(t_hi, 1)],
                        other_mechanisms_window_C=[round(o_lo, 1), round(o_hi, 1)],
                        windows_C={m: [round(v[860.0], 1), round(v[1040.0], 1)] for m, v in win.items()},
                        creck_methane_ppm={f"{a:.0f} C": round(float(b), 1) for a, b in zip(x, y)}),
           replaces=f"{SIM}:simulation/gas-chemistry/out/figures/dose_vs_preheat.png", scene="9",
           notes="Plata's growth rate rose from 1.7 to 9.1 um/s over the 860 to 1040 C preheat (thesis Ch. 4). "
                 "Other mechanisms: AramcoMech 3.0 785 to 826 C, Norinaga-Deutschmann 791 to 837 C (dose_match.csv). "
                 "Across four species the README's window is 744 to 821 C (CRECK). The narration's '770 to 810 "
                 "degrees' is the hot-wall equivalence (BYU's 750 C furnace, 768 to 809 C), a different comparison.")


if __name__ == "__main__":
    main()
