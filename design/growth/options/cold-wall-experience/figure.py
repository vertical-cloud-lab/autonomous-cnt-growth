#!/usr/bin/env python3
"""Figure: tested forests a year and cost per tested forest against extra downtime of the cold-wall cell.

Reads out/availability.json (written by availability.py) and writes out/availability.png. One message, stated in
the title; direct labels, no legend; SIMULATED tag bottom-left (doumont-figures skill).

    /tmp/opsvenv/bin/python design/growth/options/cold-wall-experience/figure.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
GRAY, DARK, ACCENT = "#9a9a9a", "#333333", "#c0504d"


def main():
    d = json.loads((OUT / "availability.json").read_text())
    rows = [r for r in d["rows"] if r["heater_every_hot_h"] == 5000.0]   # the F20 sweep, heater as modeled
    combo = [r for r in d["rows"] if r["heater_every_hot_h"] != 5000.0]
    x = [r["extra_down_h"] for r in rows]
    f = [r["forests"]["mean"] for r in rows]
    p5 = [r["forests"]["p5"] for r in rows]
    p95 = [r["forests"]["p95"] for r in rows]
    lo = [r["cost_per_forest"][0] for r in rows]
    hi = [r["cost_per_forest"][1] for r in rows]
    base = rows[0]
    k125 = next(r for r in rows if r["f20_every_hot_h"] == 125.0)
    lost_pct = k125["forests_lost_pct"]

    plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=150, sharex=True)
    title = (f"Cleaning carbon off the cold-wall cell's wiring every 125 hot hours would cost "
             f"{lost_pct:.0f} % of its forests")
    fig.suptitle(title, fontsize=19, x=0.02, ha="left", y=0.985)

    # left: forests a year, mean with P5 to P95 of 200 simulated years
    a1.fill_between(x, p5, p95, color=GRAY, alpha=0.25, lw=0)
    a1.plot(x, f, color=ACCENT, lw=2.5, marker="o", ms=6)
    for r in rows:
        if r["f20_every_hot_h"] in (None, 500.0, 125.0, 60.0):
            lab = "as modeled" if r["f20_every_hot_h"] is None else f"every {int(r['f20_every_hot_h']):,} h"
            a1.annotate(lab, (r["extra_down_h"], r["forests"]["mean"]), textcoords="offset points",
                        xytext=(8, 10), fontsize=13, color=DARK)
    for r in combo:
        a1.plot(r["extra_down_h"], r["forests"]["mean"], "s", color=DARK, ms=7, mfc="white")
    c1 = combo[-1]
    a1.annotate("squares: heater also\nfails every 2,000 h", (c1["extra_down_h"], c1["forests"]["mean"]),
                textcoords="offset points", xytext=(-40, -58), fontsize=12, color=DARK)
    a1.text(x[-1], p5[-1] - 60, "P5 to P95 of\n200 simulated years", fontsize=12, color=GRAY, ha="right", va="top")
    a1.set_ylabel("Tested forests a year")
    a1.set_ylim(3800, 6200)

    # right: operating cost per tested forest, low and high ends of the operations model's range
    a2.fill_between(x, lo, hi, color=GRAY, alpha=0.25, lw=0)
    a2.plot(x, lo, color=DARK, lw=1.5)
    a2.plot(x, hi, color=DARK, lw=1.5)
    a2.text(x[-1], hi[-1] + 0.6, f"high end, ${hi[-1]:.0f}", ha="right", fontsize=13, color=DARK)
    a2.text(x[-1], lo[-1] - 1.0, f"low end, ${lo[-1]:.0f}", ha="right", va="top", fontsize=13, color=DARK)
    a2.text(0, hi[0] + 0.6, f"${hi[0]:.1f}", fontsize=13, color=DARK)
    a2.text(0, lo[0] - 1.0, f"${lo[0]:.1f}", va="top", fontsize=13, color=DARK)
    a2.set_ylabel("Operating cost per tested forest, USD")
    a2.set_ylim(0, 38)

    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
        a.set_xlabel("Extra cell downtime, hours a year (of 8,784)")
        a.tick_params(colors=DARK)
    fig.text(0.01, 0.01, "SIMULATED: operations model, 72-pocket hotel, unattended nights; added fault F20 "
             "(carbon on in-gas wiring: 2 to 6 h repair + 90 min pump-down)", fontsize=11, color=GRAY)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(OUT / "availability.png")
    print("wrote", OUT / "availability.png")


if __name__ == "__main__":
    main()
