"""Reactive MD (run 8): apparent activation energies of the surface steps, against forest growth's.

Replots simulation/md/runner/out/fig_arrhenius.png (PR 65, scene 12). The old figure had three Arrhenius
panels; the message the video needs is the comparison of their slopes with the activation energy measured
for forest growth, so this draws the three activation energies with their 68 % and 95 % bootstrap
intervals on one energy axis, with the published forest-growth range as a band.

The activation energies are recomputed here from the eight runs' time series (the rates and the bootstrap
of simulation/md/runner/summarize.py, same window, seed and resample count) and checked against the
committed arrhenius.json before plotting.

    python figs/md_activation.py
"""
import csv
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

RUNS = "simulation/md/runner/out"
ARR = "simulation/md/runner/out/arrhenius.json"
README = "simulation/md/README.md"
KB = 8.617333e-5  # eV/K, as in summarize.py
TWIN, AVG = 60.0, 5.0
BASE_SETS = ("A", "P1")
GROWTH_EV = (1.0, 2.8)  # thermal-CVD forests, README section 3 item 6 (survey section D; Chen, Davis et al. 2015)


def run_dirs():
    out = subprocess.run(["git", "ls-tree", "--full-tree", "--name-only", f"{SIM}:{RUNS}"], cwd=S.HERE, capture_output=True,
                         text=True, check=True).stdout.split()
    return sorted(d for d in out if not d.endswith((".json", ".png", ".csv", ".md")))


def around(t, y, t0, t1):
    m = (t >= t0 - 1e-6) & (t <= t1 + 1e-6)
    return float(np.mean(y[m])) if m.any() else float("nan")


def load():
    runs = []
    for d in run_dirs():
        try:
            c = json.loads(S.git_show(SIM, f"{RUNS}/{d}/done.json"))
            S.git_show(SIM, f"{RUNS}/{d}/metrics.json")
        except subprocess.CalledProcessError:
            continue
        if c.get("placeholder") or c.get("skipped") or c.get("set") not in BASE_SETS:
            continue
        ts = list(csv.DictReader(io.StringIO(S.git_show(SIM, f"{RUNS}/{d}/timeseries.csv").decode())))
        t = np.array([float(r["t_ps"]) for r in ts])
        if t[-1] < TWIN - 0.01:
            continue
        get = lambda k: np.array([float(r.get(k, 0) or 0) for r in ts])  # noqa: E731
        tm = TWIN - AVG / 2
        rates = {"uptake_10ps": around(t, get("C_bound"), 9.0, 11.0) / 10.0,
                 "ch_scission": (get("n_CH_bonds")[0] - around(t, get("n_CH_bonds"), TWIN - AVG, TWIN)) / tm,
                 "full_dehydrogenation": around(t, get("C_bound_bare"), TWIN - AVG, TWIN) / tm}
        runs.append({"tag": d, "T": c["T"], "rates": rates})
    return runs


def arrhenius(runs, key, nboot=4000, seed=0):
    """Same procedure as summarize.py: least-squares slope of ln(rate) on 1/kT, bootstrap over seeds per T."""
    by_t = {}
    for r in runs:
        if r["rates"][key] > 0:
            by_t.setdefault(r["T"], []).append(r["rates"][key])
    Ts = sorted(by_t)
    x = np.concatenate([[1 / (KB * T)] * len(by_t[T]) for T in Ts])
    y = np.log(np.concatenate([by_t[T] for T in Ts]))
    slope = np.polyfit(x, y, 1)[0]
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(nboot):
        xx, yy = [], []
        for T in Ts:
            s = rng.choice(np.array(by_t[T]), size=len(by_t[T]), replace=True)
            xx += [1 / (KB * T)] * len(s)
            yy += list(np.log(s))
        if len(set(xx)) > 1:
            bs.append(np.polyfit(xx, yy, 1)[0])
    bs = -np.array(bs)
    return {"Ea_eV": float(-slope), "Ea_p16_eV": float(np.percentile(bs, 16)),
            "Ea_p84_eV": float(np.percentile(bs, 84)), "Ea_p2.5_eV": float(np.percentile(bs, 2.5)),
            "Ea_p97.5_eV": float(np.percentile(bs, 97.5)), "n_per_T": {int(T): len(by_t[T]) for T in Ts}}


def main():
    runs = load()
    committed = json.loads(S.git_show(SIM, ARR))
    keys = ["uptake_10ps", "ch_scission", "full_dehydrogenation"]
    fit = {k: arrhenius(runs, k) for k in keys}
    for k in keys:
        for q in ("Ea_eV", "Ea_p16_eV", "Ea_p84_eV", "Ea_p2.5_eV", "Ea_p97.5_eV"):
            assert abs(fit[k][q] - committed[k][q]) < 1e-6, (k, q, fit[k][q], committed[k][q])
    # the published range is stated in the README's comparison with experiment
    assert "For thermal-CVD forests they are 1.0 to 2.8 eV" in S.git_show(SIM, README).decode()

    rows = [("uptake_10ps", "C binds to the iron", S.GRAY),
            ("ch_scission", "C–H bonds break", S.GRAY),
            ("full_dehydrogenation", "C loses its last H", S.EMPH)]
    top = fit["full_dehydrogenation"]
    fig, ax = S.frame(f"The hardest step in the atom-scale simulation needs {top['Ea_eV']:.2f} eV; forest growth needs "
                      f"{GROWTH_EV[0]:.1f} to {GROWTH_EV[1]:.1f} eV",
                      tag="SIMULATED, reactive MD on an Fe65 particle (run 8), trends only",
                      rect=(0.36, 0.22, 0.60, 0.46))
    ax.set_xlim(-0.3, 3.0)
    ax.set_ylim(0.4, 3.6)
    ax.axvspan(*GROWTH_EV, color=S.FAINT, lw=0, zorder=0)
    ax.text(sum(GROWTH_EV) / 2, 3.6, f"forest growth, measured:\n{GROWTH_EV[0]:.1f} to {GROWTH_EV[1]:.1f} eV",
            ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK, linespacing=1.1, clip_on=False)
    for i, (k, label, col) in enumerate(rows):
        y = 3 - i
        a = fit[k]
        ax.plot([a["Ea_p2.5_eV"], a["Ea_p97.5_eV"]], [y, y], color=col, lw=3, solid_capstyle="butt", zorder=3)
        ax.plot([a["Ea_p16_eV"], a["Ea_p84_eV"]], [y, y], color=col, lw=16, solid_capstyle="butt", zorder=3)
        ax.plot([a["Ea_eV"]], [y], "o", ms=11, mfc="white", mec="white", mew=0, zorder=4)
        ax.text(a["Ea_eV"], y + 0.2, f"{a['Ea_eV']:.2f} eV".replace("-", "−"), ha="center", va="bottom",
                fontsize=S.TEXT, color=col if col == S.EMPH else S.DARK)
        ax.text(-0.03, y, label, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=S.TEXT,
                color=S.INK if col == S.EMPH else S.DARK)
    # interval key, once, in the label column under the emphasized row
    ax.text(-0.03, 0.55, "bars: 68 % and 95 %", transform=ax.get_yaxis_transform(), ha="right",
            va="center", fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 1, 2, 3])
    ax.set_xlabel("apparent activation energy (eV)", labelpad=12)

    S.save(fig, "md_activation",
           sources=[dict(commit=SIM, path=f"{RUNS}/<run>/timeseries.csv and done.json",
                         what="the eight base runs (973 K: 3, 1073 K: 2, 1173 K: 3); rates and bootstrap "
                              "recomputed as in summarize.py"),
                    dict(commit=SIM, path=ARR, what="committed activation energies; matched to 1e-6 eV"),
                    dict(commit=SIM, path=README,
                         what="section 3 item 6: thermal-CVD forests 1.0 to 2.8 eV (literature/survey.md, section D)")],
           numbers={k: {q: round(v, 3) for q, v in fit[k].items() if q.startswith("Ea")} | {"n_per_T": fit[k]["n_per_T"]}
                    for k in keys} | {"forest_growth_eV": list(GROWTH_EV)},
           replaces=f"{SIM}:simulation/md/runner/out/fig_arrhenius.png", scene="12",
           notes="Rates over the common 0 to 60 ps window (uptake: C bound at 9 to 11 ps / 10 ps; C-H scission and "
                 "bare C: 55 to 60 ps means / 57.5 ps). The gas is about 100 bar of C2H4, so only slopes compare "
                 "with experiment. Net H2 release (biased) and dissolution (undefined) are left out, as in the old "
                 "figure.")


if __name__ == "__main__":
    main()
