"""Growth termination (run 9): how often each stop mechanism is named correctly, height alone against height plus mass.

Replots simulation/mesoscale/out/termination/discrimination.png (PR 65, scene 12). The old figure had two 6 x 6
heatmaps of expected delta-AIC and a noise sweep; at 48 px text those cannot be read. The comparison the
video needs is the Monte Carlo check in the same file: 8 synthetic 40 min runs from each of the six
hypotheses, all six refitted, and the share named correctly, with height alone at REQ-401 (2 um at 1 Hz)
and with height plus areal mass at REQ-404 (10 ug per 10 s on 1 cm2).

    python figs/termination_discrimination.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

SRC = "simulation/mesoscale/out/termination/discrimination.json"
README = "simulation/mesoscale/README.md"
# plain names for the hypotheses (termination/models.py docstring and README section 2 table)
NAMES = {"M1": "every tube slows", "M1s": "tubes slow, then all stop", "M2": "tubes die off, then all stop",
         "M3": "tubes slow and die off", "M4": "tubes die off, forest slows", "M5": "carbon supply runs short"}


def main():
    d = json.loads(S.git_show(SIM, SRC))
    n = d["mc_reps"]
    h = {m: round(d["mc_req_height_only"][m][m] * n) for m in NAMES}
    hm = {m: round(d["mc_req_height_and_mass"][m][m] * n) for m in NAMES}
    for m in NAMES:  # the shares are whole runs out of n
        assert abs(d["mc_req_height_only"][m][m] * n - h[m]) < 1e-9
        assert abs(d["mc_req_height_and_mass"][m][m] * n - hm[m]) < 1e-9
    called_m2 = max(d["mc_req_height_only"]["M2"], key=d["mc_req_height_only"]["M2"].get)
    tot_h, tot_hm, tot = sum(h.values()), sum(hm.values()), n * len(NAMES)
    order = sorted(NAMES, key=lambda m: (h[m], list(NAMES).index(m)))  # hardest for height alone on top

    fig, ax = S.frame(f"Height alone names the right stop mechanism in {tot_h} of {tot} runs; "
                      f"height plus mass, {tot_hm} of {tot}",
                      tag="SIMULATED, synthetic 40 min runs from each model (run 9)",
                      rect=(0.40, 0.21, 0.50, 0.52))
    ax.set_xlim(-0.4, n + 0.4)
    ax.set_ylim(-0.6, len(order) - 0.2)
    for i, m in enumerate(order):
        y = len(order) - 1 - i
        ax.plot([h[m], hm[m]], [y, y], color=S.LIGHT, lw=5, zorder=1, solid_capstyle="round")
        ax.plot([h[m]], [y], "o", ms=26, color=S.GRAY, zorder=2)
        ax.plot([hm[m]], [y], "o", ms=26, color=S.EMPH, zorder=3)
        if h[m] == hm[m]:  # the gray dot is hidden under the blue one: say so
            ax.text(hm[m] + 0.45, y, "both", ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
        ax.text(-0.03, y, NAMES[m], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=S.TEXT, color=S.INK if m == "M2" else S.DARK)
    ytop = len(order) - 1
    ax.text(h[order[0]], ytop + 0.32, "height alone", ha="left", va="bottom", fontsize=S.TEXT, color=S.GRAY)
    ax.text(hm[order[0]], ytop + 0.32, "height + mass", ha="right", va="bottom", fontsize=S.TEXT,
            color=S.EMPH)
    fig.text(0.40, 0.795, "noise: height 2 µm at 1 Hz, mass 10 µg per 10 s", ha="left", va="center",
             fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 2, 4, 6, 8])
    ax.set_xlabel(f"runs named correctly, of {n}", labelpad=12)

    S.save(fig, "termination_discrimination",
           sources=[dict(commit=SIM, path=SRC,
                         what="mc_req_height_only and mc_req_height_and_mass: share of the 8 Monte Carlo runs per "
                              "true hypothesis called as each model"),
                    dict(commit=SIM, path=README, what="section 2.3, noise levels and the reading of the result")],
           numbers=dict(runs_per_hypothesis=n, height_only_correct=h, height_and_mass_correct=hm,
                        height_only_total=f"{tot_h}/{tot}", height_and_mass_total=f"{tot_hm}/{tot}",
                        M2_called_with_height_only=called_m2,
                        height_noise="2 um at 1 Hz (REQ-401)", mass_noise="10 ug per 10 s on 1 cm2 (REQ-404)",
                        synthetic_forest="about 1 mm at 0.03 g/cm3, 40 min"),
           replaces=f"{SIM}:simulation/mesoscale/out/termination/discrimination.png", scene="12",
           notes="M1 every tube slows; M1s slows then all stop at once; M2 tubes die one by one and the forest stops "
                 "when too few are left (collective stop); M3 both; M4 tubes die one by one and stay anchored, the "
                 "front slows; M5 carbon supply limited by diffusion through the forest. With height alone, M2 runs "
                 "were called M1s in 8 of 8. The synthetic forest is denser than BYU's: the integration cross-check "
                 "puts REQ-404's margin at 1.6 to 3.5 on a 300 um BYU forest (docs/overview.md on SIM), so the "
                 "48 of 48 holds for the 1 mm, 0.03 g/cm3 case shown.")


if __name__ == "__main__":
    main()
