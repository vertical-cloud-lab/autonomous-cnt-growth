"""Precision on 1 nm of Fe against price, per method (metrology/README.md section 2).

    /tmp/ed312/bin/python metrology/figures/precision_vs_price.py

Numbers: ellipsometer, optical monitor and interferometer error from our model
(metrology/analysis/out/thin_film_optics.md); the rest from makers and listings in metrology/research/*.md.
XRF is left out: its precision figures and its prices come from different instruments.
"""
from __future__ import annotations

import sys
from pathlib import Path

from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "media/figures-v3"))
import style as S  # noqa: E402

S.HERE = ROOT

# method: (price low, price high, nm low, nm high, label, label position (x, y) in data units, ha, emphasized)
M = {
    "se": (25_000, 60_000, 0.003, 0.011, "Ellipsometer, FS-8", (68_000, 0.0058), "left", True),
    "qcm": (1_685, 7_987, 0.0005, 0.0047, "QCM, in situ", (9_000, 0.0016), "left", False),
    "mon": (1_000, 2_000, 0.009, 0.011, "Optical monitor, in situ", (2_300, 0.0115), "left", False),
    "stylus": (75_350, 75_350, 0.4, 0.5, "Stylus", (86_000, 0.45), "left", False),
    "wli": (25_000, 25_000, 0.58, 0.58, "White-light", (21_000, 0.58), "right", False),
    "refl": (12_000, 12_000, 3.0, 3.0, "Reflectometer floor", (10_500, 3.0), "right", False),
    "xrr": (180_000, 350_000, 0.2, 0.2, "XRR", (390_000, 0.2), "left", False),
}
BIAS = (0.275, 0.418)  # nm, wrong iron oxide assumed, 1 nm of Fe, 65 and 70 deg (our model)


def main() -> None:
    fig, ax = S.frame("Ellipsometry reads 1 nm of Fe well inside the 0.05 nm target; profilers and XRR miss it",
                      tag="SIMULATED (our model) and makers' numbers; new prices, USD",
                      rect=(0.17, 0.20, 0.78, 0.56))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(800, 600_000)
    ax.set_ylim(0.0003, 6)
    for k, (p0, p1, y0, y1, text, (lx, ly), ha, emph) in M.items():
        color = S.EMPH if emph else S.GRAY
        if p0 == p1 and y0 == y1:
            ax.plot([p0], [y0], "o", ms=16, color=color, zorder=3)
        elif p0 == p1:
            ax.plot([p0, p0], [y0, y1], color=color, lw=10, solid_capstyle="butt", zorder=3)
        elif y0 == y1:
            ax.plot([p0, p1], [y0, y0], color=color, lw=10, solid_capstyle="butt", zorder=3)
        else:
            ax.add_patch(Rectangle((p0, y0), p1 - p0, y1 - y0, facecolor=color, edgecolor="none",
                                   alpha=1.0 if emph else 0.8, zorder=3))
        ax.text(lx, ly, text, ha=ha, va="center", fontsize=S.TEXT, color=S.EMPH if emph else S.DARK)
    # the ellipsometer's bias before calibration
    ax.plot([38_000, 38_000], list(BIAS), color=S.EMPH, lw=4, zorder=3)
    ax.text(34_000, 0.17, "before RBS calibration", ha="center", va="top", fontsize=S.TEXT, color=S.EMPH)
    S.ref_line(ax, 0.05, "  REQ-251: 0.05 nm", axis="y", label_pos="start")
    ax.set_xticks([1_000, 10_000, 100_000])
    ax.set_xticklabels(["$1k", "$10k", "$100k"])
    ax.set_yticks([0.001, 0.01, 0.1, 1])
    ax.set_yticklabels(["0.001", "0.01", "0.1", "1"])
    ax.set_xlabel("Price, new", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Uncertainty (nm)", fontsize=S.TEXT, color=S.DARK)
    ax.minorticks_off()
    S.save(fig, "precision_vs_price", out=HERE,
           sources=[{"commit": "file", "path": "metrology/analysis/out/thin_film_optics.md",
                     "what": "ellipsometer sigma 0.003 to 0.011 nm (Fe2O3 from 1 nm Fe, Al2O3 fitted too); bias 0.275 to 0.418 nm; WLI error 0.58 nm; monitor 0.01 nm"},
                    {"commit": "file", "path": "metrology/research/nonoptical.md",
                     "what": "stylus 0.4 to 0.5 nm 1 sigma, DektakXT-A $75,350; XRR about 0.2 nm, $180k to $350k; QCM 0.047 and 0.005 A of Fe, $1,685 to $7,987"},
                    {"commit": "file", "path": "metrology/research/optical.md",
                     "what": "F20-UV floor 3 nm, F20 under $12,000 (1998); Profilm3D from $25,000 (2016)"},
                    {"commit": "file", "path": "metrology/bom.csv", "what": "FS-8 price $25,000 to $60,000 (quote placeholder)"}],
           numbers={k: {"price_usd": [v[0], v[1]], "nm": [v[2], v[3]]} for k, v in M.items()} | {"se_bias_nm": list(BIAS)})


if __name__ == "__main__":
    main()
