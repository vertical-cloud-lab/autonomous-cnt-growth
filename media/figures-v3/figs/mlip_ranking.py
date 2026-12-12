"""Machine-learned potentials (run 11): the best six of 18 against the reference values, and the one picked.

Replots simulation/mlip/results/benchmark_heatmap.png (PR 65, scene 12). The old figure was an 18 x 20 heatmap
of signed error / tolerance; at 48 px text it cannot be read. This is the ranking it summarized: each
potential's score (RMS over the tests it ran of error / tolerance, so 1 means a typical error equal to the
tolerance), with the bootstrap SD over tests, for the best six, with GRACE-2L-OMAT (the pick for the
C2H4 + H2 on iron runs, J2) emphasized.

Scores are from bench/compare.py's table at SIM. Run 11's production round (prod1, simulation/mlip/orc/results/)
ran energy checks and production MD; it did not rescore the benchmark, so these are the newest scores.
Scores are shown to one decimal: the bootstrap SD is 0.2 to 0.3, and the table's three-decimal values
cannot be rounded to two consistently with the README (1.325 and 1.335 both print as 1.33 there).

    python figs/mlip_ranking.py
"""
import io
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

SRC = "simulation/mlip/results/benchmark_table.csv"
README = "simulation/mlip/README.md"
PICK = "grace-2l-omat"
N_SHOW = 6
HYDROCARBON = ["E_ads_c2h2_fe100", "E_ads_c2h4_fe100", "Ea_c2h2_cc_fe100", "dE_c2h2_cc_fe100"]  # scored C2Hx tests


def main():
    d = pd.read_csv(io.BytesIO(S.git_show(SIM, SRC))).sort_values("score_rms").reset_index(drop=True)
    readme = S.git_show(SIM, README).decode()
    assert "| J2 C2H4 + H2 on Fe55 | **GRACE-2L-OMAT**" in readme  # README section 2, the pick
    assert "(1.32 eV, DFT 1.25)" in readme  # the pick's C-C barrier against the DFT reference
    n_models = len(d)
    top = d.head(N_SHOW)
    assert PICK in set(top["model"])
    pick = d[d["model"] == PICK].iloc[0]
    best = d.iloc[0]
    barrier = float(pick["Ea_c2h2_cc_fe100"])
    n_tests = {r.model: int(r.within_tol.split("/")[1]) for r in d.itertuples()}
    no_hc = {r.model for r in d.itertuples() if all(pd.isna(getattr(r, k)) for k in HYDROCARBON)}

    fig, ax = S.frame(f"Of {n_models} machine-learned potentials, the best has a typical error "
                      f"{best.score_rms:.1f} times the tolerance; the pick, {pick.score_rms:.1f}",
                      tag="SIMULATED, benchmark of the potentials (run 11)",
                      rect=(0.31, 0.31, 0.36, 0.43))
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-0.6, N_SHOW - 0.4)
    for i, r in enumerate(top.itertuples()):
        y = N_SHOW - 1 - i
        emph = r.model == PICK
        col = S.EMPH if emph else S.LIGHT
        ax.barh(y, r.score_rms, height=0.62, color=col, zorder=2)
        ax.plot([r.score_rms - r.score_sd, r.score_rms + r.score_sd], [y, y], color=S.DARK if emph else S.GRAY,
                lw=3, zorder=3)
        lab = f"{r.score_rms:.1f}"
        if emph:
            lab += ", picked"
        elif r.model in no_hc:
            lab += ", no hydrocarbon tests"
        ax.text(r.score_rms + r.score_sd + 0.05, y, lab, ha="left", va="center", fontsize=S.TEXT,
                color=S.EMPH if emph else S.DARK, clip_on=False)
        ax.text(-0.03, y, r.model, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=S.TEXT, color=S.INK if emph else S.DARK)
    ax.axvline(1.0, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.text(1.0, N_SHOW - 0.4, "error = tolerance", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK)
    fig.text(S.MARGIN_PX / 1920, 0.135, f"Picked for its C–C breaking barrier on iron: {barrier:.2f} eV; the quantum reference is 1.25 eV",
             ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 1, 2])
    ax.set_xlabel("typical error ÷ tolerance, over up to 20 iron–carbon tests", labelpad=10)

    S.save(fig, "mlip_ranking",
           sources=[dict(commit=SIM, path=SRC, what="score_rms, score_sd, within_tol and per-test values, 18 potentials"),
                    dict(commit=SIM, path=README, what="section 2: the J2 pick (GRACE-2L-OMAT, provisional) and why")],
           numbers=dict(n_potentials=n_models,
                        shown={r.model: dict(score=r.score_rms, sd=r.score_sd, tests=n_tests[r.model],
                                             within_tolerance=r.within_tol) for r in top.itertuples()},
                        pick=PICK, pick_rank=int(d.index[d["model"] == PICK][0]) + 1,
                        pick_cc_barrier_eV=barrier, dft_cc_barrier_eV=1.25,
                        no_hydrocarbon_tests=sorted(no_hc & set(top["model"]))),
           replaces=f"{SIM}:simulation/mlip/results/benchmark_heatmap.png", scene="12",
           notes="Score = RMS over the tests a potential ran of error / max(tolerance, reference uncertainty) "
                 "(compare.py); bars show the bootstrap SD over tests, so the order of the top five is not "
                 "significant. 7net-mf-ompa-omat ran 16 of the 20 scored tests: the four C2H2/C2H4-on-Fe(100) "
                 "tests were not run. DeepCNT-22, the pick for the carbon-supply runs (J1), ranks 17th (4.5) and "
                 "is not shown; it was picked for its training on CNT-growth DFT and its speed (README section 2). "
                 "The reference C-C barrier, 1.25 eV, is the benchmark's DFT value (Fe(100), PW91 + ZPE).")


if __name__ == "__main__":
    main()
