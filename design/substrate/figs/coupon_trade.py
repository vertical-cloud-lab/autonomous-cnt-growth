#!/usr/bin/env python3
"""Coupon-size figures for ping I (Doumont style, through media/figures-v3/style.py).

Reads design/substrate/coupon/out/trade.json (written by coupon/trade.py from the thermal FE runs) and writes
design/substrate/figs/out/<name>.png and .json:

- coupon_spread: temperature spread across the catalyst square against coupon side, one line per carrier
  material, with REQ-301's 10 K (+/-5 K) line;
- coupon_count: coupons per 100 mm wafer and indentation sites per coupon against coupon side.

    /tmp/cadvenv/bin/python design/substrate/figs/coupon_trade.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "media" / "figures-v3"))
import style as S  # noqa: E402

TRADE = HERE.parent / "coupon" / "out" / "trade.json"
OUT = HERE / "out"
PROPOSED = 15.0  # mm, the IF-01 proposal (README section 6)
NAMES = {"quartz": "fused quartz carrier (today's)", "sic": "SiC carrier", "moly": "polished Mo carrier"}


def commit() -> str:
    return subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def save(fig, name, sources, numbers, notes=""):
    try:
        S.save(fig, name, sources=sources, numbers=numbers, notes=notes, out=OUT)
    except ValueError:  # style.save prints the path relative to media/figures-v3; the files are written
        print(f"ok {OUT / (name + '.png')}")


def spread_labels(ax, ends, min_px=60, avoid_y=None, avoid_px=34):
    """Place end labels (x, y, text, color) at the right of their lines, pushed apart vertically, and off a
    horizontal reference line at avoid_y (data units) if one runs past them."""
    ends = sorted(ends, key=lambda e: e[1])
    to_px = ax.transData.transform
    from_px = ax.transData.inverted().transform
    ys = [to_px((e[0], e[1]))[1] for e in ends]
    if avoid_y is not None:
        yl = to_px((0, avoid_y))[1]
        ys = [min(y, yl - avoid_px) if abs(y - yl) < avoid_px and y <= yl + 6 else
              (max(y, yl + avoid_px) if abs(y - yl) < avoid_px else y) for y in ys]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + min_px)
    for (x, _, text, color), yp in zip(ends, ys):
        S.end_label(ax, x, from_px((to_px((x, 0))[0], yp))[1], text, color=color)


def spread_figure(trade):
    rows = [m for m in trade["matched"] if m["tset_C"] == 950 and m["forest_mm"] == m["side_mm"] - 2]
    fig, ax = S.frame("On today's quartz carrier, a 15 mm coupon keeps its catalyst within REQ-301's 10 K; "
                      "18 mm does not", tag="SIMULATED, thermal FE model: heater at 950 °C, coupon about 775 °C",
                      rect=(0.13, 0.22, 0.52, 0.52))
    numbers = {}
    ends = []
    ymax = 0
    for carrier in ("quartz", "sic", "moly"):
        pts = sorted((m["side_mm"], m["catalyst_K"]) for m in rows if m["carrier"] == carrier)
        if not pts:
            continue
        x, y = zip(*pts)
        ymax = max(ymax, max(y))
        emph = carrier == "quartz"
        ax.plot(x, y, color=S.EMPH if emph else S.GRAY, lw=S.LW, marker="o", ms=14, zorder=3 if emph else 2)
        ends.append((x[-1], y[-1], NAMES[carrier], S.EMPH if emph else S.GRAY))
        numbers[carrier] = {f"{a:g} mm": b for a, b in pts}
    ax.set_xlim(9, 21)
    ax.set_ylim(0, max(45, ymax * 1.08))
    ax.set_xticks([10, 12, 15, 18, 20])
    ax.set_xlabel("coupon side (mm); catalyst square 2 mm smaller", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("spread across\ncatalyst (K)", fontsize=S.TEXT, color=S.DARK)
    S.ref_line(ax, 10.0, "REQ-301: 10 K", axis="y", label_pos="start", ha="left")
    fig.canvas.draw()
    spread_labels(ax, ends, avoid_y=10.0)
    ax.axvline(PROPOSED, color=S.LIGHT, lw=40, zorder=0)
    ax.text(PROPOSED, ax.get_ylim()[1], "proposed", ha="center", va="bottom", fontsize=S.TEXT, color=S.GRAY)
    srcs = [dict(commit=commit(), path="design/substrate/coupon/out/trade.json",
                 what="matched FE runs: each coupon size on its own mesh (coupon/trade.py)"),
            dict(commit="f041611", path="simulation/thermal-fea", what="the simulation wave's thermal FE model")]
    save(fig, "coupon_spread", srcs, numbers,
         notes="Coarse mesh, 2000 rays a face; 1 mm catalyst border; H2/Ar 60 % gas. Medium mesh (trade.json "
               "mesh_check): 15 mm quartz 7.06 K, 20 mm quartz 39.6 K, so the coarse mesh errs high by under 8 %.")


def count_figure(trade):
    rows = [r for r in trade["rows"] if 10 <= r["side_mm"] <= 20]
    x = [r["side_mm"] for r in rows]
    fig, ax = S.frame("Smaller coupons give more per wafer but fewer indent sites; 15 mm gives 21 and 9",
                      tag="SIMULATED, geometry: 100 mm wafer, 1 mm punch", rect=(0.13, 0.22, 0.56, 0.52))
    pw = [r["per_wafer"] for r in rows]
    s1 = [r["sites_1mm"] for r in rows]
    ax.plot(x, pw, color=S.GRAY, lw=S.LW, drawstyle="steps-mid")
    ax.plot(x, s1, color=S.EMPH, lw=S.LW, drawstyle="steps-mid")
    S.end_label(ax, x[-1], pw[-1], "coupons per 100 mm wafer", color=S.GRAY)
    S.end_label(ax, x[-1], s1[-1] + 2, "indent sites, 1 mm punch", color=S.EMPH)
    ax.axvline(PROPOSED, color=S.LIGHT, lw=40, zorder=0)
    ax.set_xlim(9.5, 20.5)
    ax.set_xticks([10, 12, 15, 18, 20])
    ax.set_ylim(0, max(pw) * 1.1)
    ax.set_xlabel("coupon side (mm)", fontsize=S.TEXT, color=S.DARK)
    k = x.index(PROPOSED)
    srcs = [dict(commit=commit(), path="design/substrate/coupon/out/trade.json",
                 what="per_wafer and sites_1mm by coupon side (coupon/trade.py)")]
    save(fig, "coupon_count", srcs, dict(per_wafer_15mm=pw[k], sites_1mm_15mm=s1[k],
                                         per_wafer_20mm=pw[x.index(20.0)], sites_1mm_20mm=s1[x.index(20.0)]),
         notes="Spots 3 punch diameters apart and from the forest edge (RISK-512); 0.1 mm kerf, 3 mm edge exclusion.")


def main():
    trade = json.loads(TRADE.read_text())
    spread_figure(trade)
    count_figure(trade)


if __name__ == "__main__":
    main()
