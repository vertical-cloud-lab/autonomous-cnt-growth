"""Flat-punch indentation of a CNT forest: the run 6 model against Lu et al. 2012's published plateau.

Replots simulation/forest-mechanics/figures/indent_lu2012.png (PR 65, scene 11) from the model's own curves
(out/indentation/lu2012_curves.csv) and summary (lu2012.json) at SIM. The model (class L) was fitted only to
Lu's uniaxial compression; here it indents a 215 um forest with Lu's 100 um flat punch. One curve in the
emphasis color (the calibrated shear coupling, G x1), the six variants (shear coupling 0.3x and 3x, finer
mesh, slower loading, wider domain) in light gray, Lu's 0.50 to 0.60 MPa plateau as a labeled band.

Also writes data/indent_lu2012.csv (the plotted G x1 curve) for the animation that redraws it.

    python figs/indent_lu2012.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

CURVES = "simulation/forest-mechanics/out/indentation/lu2012_curves.csv"
SUMMARY = "simulation/forest-mechanics/out/indentation/lu2012.json"
DATA = Path(__file__).resolve().parents[1] / "data"


def curves():
    """{case: (d/2a, mean pressure MPa)}; case names contain commas, so the header is split by its pattern."""
    text = S.git_show(SIM, CURVES).decode().splitlines()
    names = re.findall(r"(.+?): d/2a,\1: mean pressure MPa,?", text[0])
    a = np.array([[float(v) for v in ln.split(",")] for ln in text[1:]])
    assert a.shape[1] == 2 * len(names), (a.shape, names)
    out = {}
    for i, n in enumerate(names):
        x, y = a[:, 2 * i], a[:, 2 * i + 1]
        keep = ~np.isnan(x)
        out[n] = (x[keep], y[keep])
    return out


def main():
    cv = curves()
    summ = json.loads(S.git_show(SIM, SUMMARY))
    lo, mid, hi = summ["published"]["plateau_MPa"]
    at10 = {c["case"]: c["mean_pressure_at_d_over_2a_0.10_MPa"] for c in summ["cases"]}
    # recount the 0.10 values from the curves themselves and check them against the summary
    for n, (x, y) in cv.items():
        assert abs(np.interp(0.10, x, y) - at10[n]) < 1e-3, n
    x1, y1 = cv["G x1"]
    p10 = at10["G x1"]
    v_lo, v_hi = min(at10.values()), max(at10.values())

    fig, ax = S.frame(f"Fitted only to compression, the model predicts {p10:.2f} MPa under the punch; "
                      f"Lu 2012 measured {lo:.2f} to {hi:.2f}",
                      tag="SIMULATED against published data (run 6, forest model)",
                      rect=(0.15, 0.20, 0.56, 0.55))
    ax.set_xlim(0, 0.30)
    ax.set_ylim(0, 0.8)
    ax.axhspan(lo, hi, color=S.FAINT, lw=0, zorder=0)
    for n, (x, y) in cv.items():
        if n != "G x1":
            ax.plot(x, y, color=S.LIGHT, lw=2.5, zorder=2, solid_capstyle="round")
    ax.plot(x1, y1, color=S.EMPH, lw=S.LW * 0.8, zorder=4, solid_capstyle="round")
    ax.plot([0.10], [p10], "o", ms=22, mfc="white", mec=S.EMPH, mew=4, zorder=5)
    ax.text(0.103, 0.33, f"model at depth 0.10:\n{p10:.2f} MPa", ha="left", va="center", fontsize=S.TEXT,
            color=S.EMPH, linespacing=1.1)
    ax.text(0.103, 0.19, f"variants: {v_lo:.2f} to {v_hi:.2f}", ha="left", va="center", fontsize=S.TEXT,
            color=S.GRAY)
    ax.plot([0.10, 0.10], [0.40, p10 - 0.03], color=S.EMPH, lw=2.5, zorder=3)
    # direct labels in the right margin, at the band and at the end of the longest gray variant (G x3)
    S.end_label(ax, 0.30, 0.53, f"Lu 2012:\n{lo:.2f} to {hi:.2f} MPa", color=S.DARK, dx_px=30,
                linespacing=1.1)
    x3, y3 = cv["G x3"]
    S.end_label(ax, 0.30, y3[-1] + 0.005, "6 variants", color=S.GRAY, dx_px=30)
    ax.set_xticks([0, 0.1, 0.2, 0.3])
    ax.set_xticklabels(["0", "0.1", "0.2", "0.3"])
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8])
    ax.set_yticklabels(["0", "0.2", "0.4", "0.6", "0.8"])
    ax.set_xlabel("punch depth ÷ punch diameter", labelpad=12)
    ax.set_ylabel("pressure under the punch (MPa)", labelpad=16)

    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "indent_lu2012.csv", "w") as f:
        f.write("depth_over_diameter,pressure_MPa\n")
        for x, y in zip(x1, y1):
            f.write(f"{x:.6f},{y:.6f}\n")

    S.save(fig, "indent_lu2012",
           sources=[dict(commit=SIM, path=CURVES, what="pressure against depth for the 7 model cases"),
                    dict(commit=SIM, path=SUMMARY,
                         what="published plateau (Lu 2012) and each case's pressure at depth/diameter 0.10")],
           numbers=dict(model_G_x1_at_0p10_MPa=round(p10, 4),
                        variants_at_0p10_MPa={n: round(v, 4) for n, v in at10.items()},
                        range_at_0p10_MPa=[round(v_lo, 2), round(v_hi, 2)],
                        published_plateau_MPa=[lo, mid, hi],
                        model_G_x1_plateau_0p15_0p30_MPa=round(next(c["plateau_MPa"] for c in summ["cases"]
                                                                     if c["case"] == "G x1"), 3)),
           replaces=f"{SIM}:simulation/forest-mechanics/figures/indent_lu2012.png", scene="11",
           notes="Blind check: class L was fitted to Lu 2012's uniaxial compression only (215 um forest, 0.48 MPa "
                 "peak), then indented with Lu's 100 um flat punch (axisymmetric explicit FE). Variants: shear "
                 "coupling 0.3x and 3x, mesh h/2 (G x1 and x3), 2x loading time, 10a domain; five stop early "
                 "where the forest shears off at the punch rim. The G x1 curve's spikes past depth 0.16 are in "
                 "the model output and are plotted as computed. data/indent_lu2012.csv holds the plotted G x1 "
                 "curve.")


if __name__ == "__main__":
    main()
