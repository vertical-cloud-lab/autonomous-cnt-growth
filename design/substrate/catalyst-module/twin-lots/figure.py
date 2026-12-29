#!/usr/bin/env python3
"""The study's one figure: the recommended forest's true height against runs, per-coupon films against cleanroom
lots, for qLogNEI and random search (issue 84). Doumont rules (.claude/skills/doumont-figures): a full-sentence
title with the one message, direct labels at the line ends, one emphasis color (per-coupon; lots in gray), medians
with 25th to 75th percentile bands over the paired seeds, the lots' median ceiling dashed, the SIMULATED tag.
Rendered at slide size (3600 x 1550 px for an 1800 x 775 box; text at least 23 pt, 48 px at 1080p, except the tag).
Writes ``out/lots_vs_percoupon.png`` and the plotted numbers, ``out/lots_vs_percoupon.csv``.

    python design/substrate/catalyst-module/twin-lots/figure.py --title "Choosing each coupon's film did not beat \
        ten cleanroom lots: both reach about 70 % of the tallest forest"
"""
from __future__ import annotations

import argparse
import csv
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
EMPH = "#0072B2"     # Okabe-Ito blue, the one emphasis color (as twin/bench_figures.py)
GRAY = "#7f7f7f"
DARK = "#4d4d4d"
ARMS = [("qlognei_percoupon", "qLogNEI, any film", EMPH, "-"),
        ("qlognei_lots", "qLogNEI, 10 lots", DARK, "-"),
        ("random_percoupon", "random, any film", EMPH, (0, (4, 2.5))),
        ("random_lots", "random, 10 lots", DARK, (0, (4, 2.5)))]
FS = 23              # pt: 96 px at 300 dpi, 48 px when the image fills an 1800 x 775 box on a 1080p slide


def curves(rows, arm):
    R = [r for r in rows if r["arm"] == arm]
    ns = sorted({c["n_runs"] for r in R for c in r["curve"]})
    out = []
    for n in ns:
        v = [100 * c["rec_frac"] for r in R for c in r["curve"] if c["n_runs"] == n]
        if R and len(v) == len(R):
            out.append((n, float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), len(v)))
    return out


def spread(ys, gap, top=100.0):
    """Label heights at least ``gap`` apart, in the order of the lines' ends."""
    order = sorted(ys, key=lambda a: ys[a])
    pos = {}
    prev = -1e9
    for a in order:
        pos[a] = max(ys[a], prev + gap)
        prev = pos[a]
    over = max(0.0, prev - top)
    return {a: p - over for a, p in pos.items()}


def main(title=None):
    rows = {}
    for line in (OUT / "rows.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[(r["arm"], r["seed"])] = r
    rows = list(rows.values())
    ceil = json.loads((OUT / "ceiling.json").read_text()) if (OUT / "ceiling.json").exists() else None
    data = {a: curves(rows, a) for a, *_ in ARMS}
    n_seeds = min(len([r for r in rows if r["arm"] == a]) for a, *_ in ARMS)
    end = {a: d[-1][1] for a, d in data.items() if d}
    days = [r["curve"][-1]["cell_min"] / 1440.0 for r in rows if r["n_runs"] == 140]
    if title is None:
        title = (f"After 140 runs, per-coupon films reach {end.get('qlognei_percoupon', float('nan')):.0f} % of the "
                 f"tallest forest and ten lots {end.get('qlognei_lots', float('nan')):.0f} %")
    plt.rcParams.update({"font.size": FS, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.linewidth": 1.5, "xtick.major.width": 1.5, "ytick.major.width": 1.5,
                         "xtick.major.size": 7, "ytick.major.size": 7})
    fig = plt.figure(figsize=(12, 5.1667), dpi=300)
    ax = fig.add_axes([0.088, 0.245, 0.53, 0.465])
    fig.text(0.012, 0.975, "\n".join(textwrap.wrap(title, 60)), fontsize=26, va="top", ha="left")
    fig.text(0.012, 0.735, "recommended forest, % of the tallest possible", fontsize=FS - 2, va="bottom", ha="left")
    with open(OUT / "lots_vs_percoupon.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arm", "n_runs", "rec_pct_median", "rec_pct_q25", "rec_pct_q75", "n_seeds"])
        for a, lab, col, ls in ARMS:
            if not data[a]:
                continue
            d = np.array([x[:4] for x in data[a]])
            for x in data[a]:
                w.writerow([a, x[0], f"{x[1]:.3f}", f"{x[2]:.3f}", f"{x[3]:.3f}", x[4]])
            n = np.concatenate([[0], d[:, 0]])
            m, lo, hi = (np.concatenate([[0], d[:, k]]) for k in (1, 2, 3))
            ax.fill_between(n, lo, hi, color=col, alpha=0.17 if col == EMPH else 0.13, lw=0)
            ax.plot(n, m, color=col, ls=ls, lw=3.4, solid_capstyle="butt")
        if ceil:
            c = 100 * ceil["summary"]["ceiling_median"]
            w.writerow(["lots_ceiling_median_min_max", 140, f"{c:.3f}", f"{100 * ceil['summary']['ceiling_min']:.3f}",
                        f"{100 * ceil['summary']['ceiling_max']:.3f}", ceil["summary"]["n_landscapes"]])
            ax.axhline(c, color=GRAY, ls=(0, (5, 4)), lw=2.2)
            ax.text(2.5, c - 2.5, f"tallest any lot can grow: {c:.0f} %", color=GRAY, fontsize=FS - 2, va="top",
                    ha="left")
    ys = {a: data[a][-1][1] for a, *_ in ARMS if data[a]}
    for a, y in spread(ys, gap=12.5).items():
        lab, col = [(l, c) for k, l, c, _ in ARMS if k == a][0]
        ax.text(143, y, f"{lab}: {ys[a]:.0f} %", color=col, fontsize=FS, va="center", ha="left")
    ax.set_xlim(0, 140)
    ax.set_ylim(0, 100)
    ax.set_xticks([0, 35, 70, 105, 140])
    ax.set_yticks([0, 25, 50, 75, 100])
    if days:
        lo_d, hi_d = round(min(days)), round(max(days))
        span = f"{lo_d} to {hi_d}" if lo_d != hi_d else f"{lo_d}"
        ax.set_xlabel(f"runs (140 runs take {span} days of cell time)")
    else:
        ax.set_xlabel("runs")
    fig.text(0.008, 0.012, f"SIMULATED (twin, child 2's truth, {n_seeds} landscapes)", color=GRAY, fontsize=15,
             ha="left", va="bottom")
    fig.text(0.992, 0.012, "lines: medians; bands: 25th to 75th percentile", color=GRAY, fontsize=15, ha="right",
             va="bottom")
    fig.savefig(OUT / "lots_vs_percoupon.png", dpi=300)
    print(OUT / "lots_vs_percoupon.png", "|", title)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--title", default=None, help="the figure's one-sentence message (default: from the data)")
    ap.add_argument("--out", default=str(OUT), help="folder with rows.jsonl and ceiling.json (default: out/)")
    a = ap.parse_args()
    OUT = Path(a.out)
    main(a.title)
