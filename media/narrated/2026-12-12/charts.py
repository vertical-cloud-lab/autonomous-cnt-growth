"""Large-text charts for the narrated status video, drawn from the repo's own numbers.

Each chart is drawn at the video's content-box size (1800 x 854 px) with every label at 48 px or
more, in the Okabe-Ito colorblind-safe palette, with direct labels instead of legends. The numbers
and their sources are in DATA below; change a number there, not in the drawing code.

    python charts.py --out work/charts
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

W_PX, H_PX, DPI = 1800, 854, 100
PX48 = 48 * 72 / DPI  # 48 px in points at this DPI
PX56 = 56 * 72 / DPI
OK = dict(orange="#E69F00", sky="#56B4E9", green="#009E73", yellow="#F0E442", blue="#0072B2",
          vermillion="#D55E00", purple="#CC79A7", black="#000000")
INK, MUTED, LIGHT = "#1A1A1A", "#555555", "#BBBBBB"

DATA = {
    # simulation/integration/README.md on PR 42's branch (cross-check T1); sizing S8 in
    # design/growth/analysis/out/sizing.md; REQ-310's 45 min target.
    "runs_per_day": dict(sizing=41, cross_low=1440 / 71.4, cross_high=1440 / 51.8,
                         target=1440 / 45),
    # PR 57 (issue 48): 112 parts with a cached vendor file, before and after the fixes.
    "fidelity": dict(before=dict(passed=9, explained=0, missed=103),
                     after=dict(passed=31, explained=32, missed=49)),
    # bom/cost.md (2026-12-11), section 1, parts low to high, thousands of dollars.
    "modules": [("Robotics", 133.431, 214.465), ("Growth", 52.962, 68.406),
                ("Safety", 29.742, 44.553), ("Mechanical", 19.787, 28.550),
                ("In-situ", 8.108, 9.129), ("Control", 2.442, 2.522)],
    # bom/cost.md, section 4, request low to high, millions of dollars.
    "request": [("Baseline", 0.723097, 1.029612), ("Science case", 0.735097, 1.074612),
                ("+ in-situ Raman", 0.750097, 1.109612),
                ("+ commercial indenter", 0.935097, 1.564612)],
    # sourcing/2026-12-11-used-market.md, summary; thousands of dollars.
    "used": [("Worth asking about", 16.468, 21.561),
             ("If open questions allow", 22.857, 39.183)],
    # simulation/cfd/README.md (PR 42, run 2): BYU recipe A at 750 C. Heated zone mean and the
    # time within 25 K of the set point over the furnace-profile brackets, at 1200 sccm; 649 sccm
    # is BYU's current recipe, scaled from the heated-zone residence (cross-check, 1.45 to 2.2 s
    # over every BYU recipe since 2013).
    "residence": dict(top_zone=0.90, top_near=(0.49, 0.69), now_zone=1.63, now_range=(1.45, 2.2),
                      target=1.0),
    # simulation/thermal-fea (PR 42, run 1): substrate below the heater thermocouple, 60/40 H2/Ar.
    "offset": [(550, 63), (750, 112), (950, 171)],
    # run 1's cool-down (Ar, heater off, from the 950 C set point), substrate center, and the
    # cross-check's extrapolation (tau 19.9 min) and pick point for a 45 min run (17.2 min, 129 C).
    "cooldown": dict(commit="7820f96",
                     path="simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json",
                     tau_min=19.867637705628407, t_inf_c=22.0, pick45=(17.2, 129.0),
                     pick50_min=43.51344711739277, start_c=950 - 171),
    # PR 42's ORC session, prod1 sizing from J0 (simulation/mlip/orc/README.md), GPU-hours.
    "gpu_hours": [("Slow carbon feed", 117), ("Medium carbon feed", 58), ("Gas on iron", 14),
                  ("Fast carbon feed (gate)", 12), ("Particle melting", 6),
                  ("Cross-checks", 2)],
}


def fig_ax(left=0.30, right=0.95, bottom=0.20, top=0.95):
    fig = plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI)
    ax = fig.add_axes([left, bottom, right - left, top - bottom])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(axis="both", labelsize=PX48, colors=INK, length=0, pad=12)
    ax.tick_params(axis="x", colors=MUTED, length=8)
    return fig, ax


def save(fig, out, name):
    p = Path(out) / f"{name}.png"
    fig.savefig(p, dpi=DPI, facecolor="white")
    plt.close(fig)
    return p


def runs_per_day(out):
    d = DATA["runs_per_day"]
    fig, ax = fig_ax(left=0.24, bottom=0.22, top=0.80)
    ax.barh(1, d["sizing"], color=LIGHT, height=0.55)
    ax.text(d["sizing"] + 0.6, 1, "41", va="center", fontsize=PX56, color=INK)
    ax.barh(0, d["cross_low"], color=OK["vermillion"], height=0.55)
    ax.barh(0, d["cross_high"] - d["cross_low"], left=d["cross_low"], color=OK["vermillion"],
            alpha=0.45, height=0.55)
    ax.text(d["cross_low"] / 2, 0, "20 to 28", ha="center", va="center", fontsize=PX56,
            color="white", weight="bold")
    ax.axvline(d["target"], color=OK["blue"], ls="--", lw=4)
    ax.text(d["target"], 1.62, "45 min a run", ha="center", va="bottom", fontsize=PX48,
            color=OK["blue"])
    ax.set_yticks([0, 1], ["Cross-checked", "Sizing"])
    ax.set_xlim(0, 48)
    ax.set_ylim(-0.5, 1.6)
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.set_xlabel("runs a day", fontsize=PX48, color=MUTED, labelpad=10)
    return save(fig, out, "runs_per_day")


def fidelity(out):
    d = DATA["fidelity"]
    fig, ax = fig_ax(left=0.17, bottom=0.22, top=0.80)
    cols = [("passed", OK["green"], "pass"), ("explained", OK["sky"], "explained"),
            ("missed", OK["vermillion"], "miss")]
    for y, key in ((1, "before"), (0, "after")):
        left = 0
        for k, c, lab in cols:
            v = d[key][k]
            if v:
                ax.barh(y, v, left=left, color=c, height=0.6)
                ax.text(left + v / 2, y, str(v), ha="center", va="center", fontsize=PX56,
                        color="white" if k != "explained" else INK, weight="bold")
                if key == "after":
                    ax.text(left + v / 2, -0.42, lab, ha="center", va="top", fontsize=PX48,
                            color=c if k != "explained" else OK["blue"])
            left += v
    ax.set_yticks([0, 1], ["After", "Before"])
    ax.set_xlim(0, 112)
    ax.set_ylim(-0.95, 1.45)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.text(112, 1.42, "112 parts with a maker's file", ha="right", va="bottom",
            fontsize=PX48, color=MUTED)
    return save(fig, out, "fidelity")


def ranges(out, name, rows, unit_fmt, xmax, xticks, xlabel, line=None, line_label=None,
           left=0.30, color=OK["blue"]):
    fig, ax = fig_ax(left=left, bottom=0.22, top=0.90)
    n = len(rows)
    for i, (lab, lo, hi) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, lo, color=color, height=0.6)
        ax.barh(y, hi - lo, left=lo, color=color, alpha=0.40, height=0.6)
        ax.text(hi + xmax * 0.01, y, unit_fmt(lo, hi), va="center", fontsize=PX48, color=INK)
    ax.set_yticks(range(n - 1, -1, -1), [r[0] for r in rows])
    if line is not None:
        ax.axvline(line, color=OK["vermillion"], ls="--", lw=4)
        ax.text(line, n - 0.45, line_label, ha="center", va="bottom", fontsize=PX48,
                color=OK["vermillion"])
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, n - 0.4 + (0.5 if line is not None else 0))
    ax.set_xticks(xticks)
    ax.set_xlabel(xlabel, fontsize=PX48, color=MUTED, labelpad=10)
    return save(fig, out, name)


def k(lo, hi):
    if hi >= 10:
        return rf"\${lo:,.0f}k to \${hi:,.0f}k"
    return rf"\${lo:,.1f}k to \${hi:,.1f}k"


def gpu_hours(out):
    rows = DATA["gpu_hours"]
    fig, ax = fig_ax(left=0.36, bottom=0.20, top=0.95)
    n = len(rows)
    for i, (lab, v) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, v, color=OK["blue"], height=0.6)
        ax.text(v + 1.5, y, f"{v}", va="center", fontsize=PX48, color=INK)
    ax.set_yticks(range(n - 1, -1, -1), [r[0] for r in rows])
    ax.set_xlim(0, 135)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("GPU-hours (planned)", fontsize=PX48, color=MUTED, labelpad=10)
    return save(fig, out, "gpu_hours")


def residence(out):
    d = DATA["residence"]
    fig, ax = fig_ax(left=0.37, bottom=0.20, top=0.86)
    rows = [("1200 sccm, near set point", sum(d["top_near"]) / 2, d["top_near"], "0.5 to 0.7"),
            ("1200 sccm, heated zone", d["top_zone"], None, "0.9"),
            ("649 sccm, heated zone", d["now_zone"], d["now_range"], "1.6")]
    for i, (lab, v, rng, txt) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, v, color=OK["blue"] if i < 2 else OK["sky"], height=0.6)
        x_txt = v
        if rng:
            ax.errorbar(v, y, xerr=[[v - rng[0]], [rng[1] - v]], color=INK, capsize=12, lw=3,
                        capthick=3)
            x_txt = rng[1]
        ax.text(max(x_txt, d["target"]) + 0.05, y, txt, va="center", fontsize=PX56, color=INK,
                weight="bold")
    ax.axvline(d["target"], color=OK["vermillion"], ls="--", lw=4)
    ax.text(d["target"], len(rows) - 0.45, "1 s target", ha="center", va="bottom",
            fontsize=PX48, color=OK["vermillion"])
    ax.set_yticks(range(len(rows) - 1, -1, -1), [r[0] for r in rows])
    ax.set_xlim(0, 2.6)
    ax.set_ylim(-0.55, len(rows) - 0.45)
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5])
    ax.set_xlabel("seconds in the preheater", fontsize=PX48, color=MUTED, labelpad=10)
    return save(fig, out, "residence")


def offset(out):
    rows = DATA["offset"]
    fig, ax = fig_ax(left=0.30, bottom=0.22, top=0.88)
    for i, (sp, dk) in enumerate(rows):
        y = i
        ax.plot([sp - dk, sp], [y, y], color=LIGHT, lw=10, solid_capstyle="round", zorder=1)
        ax.scatter([sp], [y], s=900, color=MUTED, zorder=2)
        ax.scatter([sp - dk], [y], s=900, color=OK["vermillion"], zorder=3)
        ax.text(sp - dk - 18, y, f"{dk} below", ha="right", va="center", fontsize=PX48,
                color=OK["vermillion"])
    ax.set_yticks(range(len(rows)), [f"{sp} °C set" for sp, _ in rows])
    ax.set_xlim(250, 1000)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xticks([400, 600, 800, 1000])
    ax.set_xlabel("°C: substrate (orange), thermocouple (gray)", fontsize=PX48,
                  color=MUTED, labelpad=10)
    return save(fig, out, "offset")


def cooldown(out):
    import json
    import math
    import subprocess
    d = DATA["cooldown"]
    raw = subprocess.run(["git", "show", f"{d['commit']}:{d['path']}"], capture_output=True,
                         check=True, cwd=Path(__file__).resolve().parent).stdout
    hist = json.loads(raw)["history"]
    t = [0.0] + [h["t_s"] / 60 for h in hist]
    T = [d["start_c"]] + [h["substrate"]["center"] for h in hist]
    t_end, T_end = t[-1], T[-1]
    tx = [t_end + 0.5 * i for i in range(0, 31)]
    Tx = [d["t_inf_c"] + (T_end - d["t_inf_c"]) * math.exp(-(x - t_end) / d["tau_min"])
          for x in tx]
    fig, ax = fig_ax(left=0.14, bottom=0.22, top=0.93, right=0.97)
    ax.spines["left"].set_visible(True)
    ax.spines["left"].set_color(MUTED)
    ax.plot(t, T, color=OK["blue"], lw=6)
    ax.plot(tx, Tx, color=OK["blue"], lw=6, ls=(0, (2, 1.5)))
    pt, pT = d["pick45"]
    ax.scatter([pt], [pT], s=700, color=OK["vermillion"], zorder=3)
    ax.text(pt + 1.2, pT + 60, "pick at 130 °C:\n45 min a run", va="bottom", fontsize=PX48,
            color=OK["vermillion"])
    ax.axhline(50, color=MUTED, ls="--", lw=3)
    ax.scatter([d["pick50_min"]], [50], s=700, color=MUTED, zorder=3)
    ax.text(d["pick50_min"] - 1, 95, "pick at 50 °C", ha="right", va="bottom",
            fontsize=PX48, color=MUTED)
    ax.set_xlim(0, 46)
    ax.set_ylim(0, 820)
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.set_yticks([0, 200, 400, 600, 800])
    ax.tick_params(axis="y", colors=MUTED, length=8)
    ax.set_xlabel("minutes after the heater turns off", fontsize=PX48, color=MUTED, labelpad=10)
    ax.set_ylabel("substrate, °C", fontsize=PX48, color=MUTED, labelpad=10)
    return save(fig, out, "cooldown")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work/charts")
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": PX48})
    made = [
        runs_per_day(a.out),
        fidelity(a.out),
        ranges(a.out, "modules", DATA["modules"], k, 260, [0, 100, 200],
               "parts, thousands of dollars", left=0.22),
        ranges(a.out, "request", DATA["request"], lambda lo, hi: rf"\${lo:.2f}M to \${hi:.2f}M",
               2.45, [0, 1.0, 2.0], "MRI request, millions of dollars", line=1.4,
               line_label=r"\$1.4M", left=0.33),
        ranges(a.out, "used", DATA["used"], k, 48, [0, 10, 20, 30, 40],
               "possible savings, thousands of dollars", left=0.36, color=OK["green"]),
        gpu_hours(a.out),
        residence(a.out),
        offset(a.out),
        cooldown(a.out),
    ]
    for p in made:
        print(p)


if __name__ == "__main__":
    main()
