"""Run time (load to unload) of today's cell (A), option B and option C (issue 84, child 1).

A's numbers are the operations model's base case (operations/data/params.yaml: 27.84 min of non-cool steps from the
simulation wave's cross-check, plus run 1's 37.45 min to cool the carrier to REQ-705's 60 C). B is A with a second hot
button 8 mm above the coupon, which slows the cool-down (an assumption here: 10 to 30 % longer, until the coupled
model's transient gives a number). C keeps the growth furnace hot all day (Li 2016's quick insertion): the sample is
purged in the load lock, pushed into the hot zone, heats there in minutes, is pulled back and cools in the load lock.
The cool-downs of C's sled are a lumped radiation and convection estimate (below); every other step time is an
agent-proposed range with its basis in STEPS. Writes cycle-time.md and img/cycle_time.png.

    python design/growth/options/cycle_time.py          (matplotlib)
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OPS = ROOT / "operations" / "data" / "params.yaml"

SIGMA = 5.670e-8


def sled_cool_min(T0_C: float, T1_C: float, h_conv: float, Ta_C: float = 25.0, eps: float = 0.8) -> float:
    """Minutes for C's sled, carrier and coupon to cool from T0 to T1 in the load lock (lumped, explicit steps).
    Heat capacity 45 J/K: quartz sled and carrier about 34 g, alumina post 11 g, both about 1.0 J/g/K averaged over
    25 to 750 C. Surface 0.008 m2 (model_c.py's sled, post and carrier top). Radiation to a 25 C cross (eps 0.8) and
    natural convection h_conv (W/m2/K): about 5 in argon, 25 in helium (thermal conductivity 8 x argon's)."""
    C, A = 45.0, 0.008
    T, Ta, t, dt = T0_C + 273.15, Ta_C + 273.15, 0.0, 0.5
    while T > T1_C + 273.15:
        q = A * (eps * SIGMA * (T ** 4 - Ta ** 4) + h_conv * (T - Ta))
        T -= q / C * dt
        t += dt
    return t / 60.0


def ops_cycle() -> tuple[float, float]:
    import yaml
    c = yaml.safe_load(OPS.read_text())["cycle"]
    total = float(c["scenarios"]["pick_60C"])
    noncool = 27.84                       # operations/model/params.py NONCOOL_MIN (cross-check)
    return noncool, total - noncool


NONCOOL, COOL_A = ops_cycle()
C_COOL_AR = sled_cool_min(750, 60, 5.0)
C_COOL_HE = sled_cool_min(750, 60, 25.0)

# (step, kind, A (lo, hi), B (lo, hi), C (lo, hi), basis); kind sets the color
STEPS = [
    ("robot places the carrier", "move", (2.0, 2.0), (2.0, 2.0), (1.0, 2.0),
     "A, B: share of the cross-checked non-cool time (agent split); C: ping A's place on the shelf"),
    ("into the load lock, door shut", "move", (0, 0), (0, 0), (1.0, 1.5),
     "C: y arm, 457 mm at 10 to 20 mm/s, then the 4 in. gate (agent-proposed)"),
    ("purge", "purge", (3.0, 3.0), (3.0, 3.0), (3.0, 6.0),
     "A, B: S8's pump and backfill (REQ-306); C: one pump to 10 Torr and argon backfill of the 6 L load lock "
     "(0.3 % O2, under REQ-905's 1 %) at about 1 L/s and 2 to 5 slm"),
    ("into the hot zone", "move", (0, 0), (0, 0), (1.0, 2.0), "C: x arm, 856 mm at 10 to 15 mm/s (agent-proposed)"),
    ("heat", "heat", (5.0, 5.0), (5.0, 5.0), (2.0, 5.0),
     "A, B: S8's 5 min ramp; C: lumped radiative time constant about 30 s for 5 mm of quartz in a 750 C tube, "
     "to the recipe's 'within 3 C for 60 s' (POC-301's coupon thermocouple measures it)"),
    ("reduce", "process", (5.0, 5.0), (5.0, 5.0), (5.0, 5.0), "recipe baseline-grow-and-indent: 5 min in H2"),
    ("grow", "process", (10.0, 10.0), (10.0, 10.0), (10.0, 10.0), "REQ-310's 10 min growth"),
    ("out of the hot zone", "move", (0, 0), (0, 0), (1.0, 2.0), "C: x arm back to the load lock, inner gate shut"),
    ("cool to 60 C", "cool", (COOL_A, COOL_A), (COOL_A * 1.1, COOL_A * 1.3), (C_COOL_HE, C_COOL_AR),
     "A: thermal FEA run 1 (operations base case); B: A plus 10 to 30 % for the second hot button (assumption); "
     "C: lumped estimate in the load lock, helium (low) or argon (high) fill"),
    ("unload", "move", (2.84, 2.84), (2.84, 2.84), (1.0, 2.0),
     "A, B: rest of the cross-checked non-cool time; C: present on the shelf, key backs off, robot picks"),
]
KIND_COLOR = {"move": "#9aa5b1", "purge": "#7fa7c9", "heat": "#e8a33d", "process": "#3f7f5f", "cool": "#5b8fd1"}


def totals():
    out = {}
    for j, opt in enumerate("ABC"):
        lo = sum(s[2 + j][0] for s in STEPS)
        hi = sum(s[2 + j][1] for s in STEPS)
        out[opt] = (lo, hi)
    return out


def commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, text=True).strip()
    except Exception:
        return "uncommitted"


def figure(T: dict, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0.24, 0.20, 0.70, 0.54])
    rows = [("C", "Option C\nhot-wall tube"), ("B", "Option B\nheated both sides"), ("A", "Today's cell\n(option A)")]
    for yi, (opt, name) in enumerate(rows):
        j = "ABC".index(opt)
        x = 0.0
        for s in STEPS:
            lo, hi = s[2 + j]
            mid = (lo + hi) / 2
            if mid <= 0:
                continue
            ax.barh(yi, mid, left=x, height=0.62, color=KIND_COLOR[s[1]], edgecolor="white", linewidth=2)
            if s[0] in ("grow", "cool to 60 C") and mid >= 6:
                ax.text(x + mid / 2, yi, s[0].replace(" to 60 C", ""), ha="center", va="center", fontsize=26,
                        color="white", fontweight="bold")
            x += mid
        lo, hi = T[opt]
        if hi - lo > 0.5:                                   # total range, just under the bar, with end caps
            ax.plot([lo, hi], [yi - 0.40, yi - 0.40], color="#333333", lw=3)
            for xx in (lo, hi):
                ax.plot([xx, xx], [yi - 0.47, yi - 0.33], color="#333333", lw=3)
        ax.text(hi + 1.0, yi, f"{lo:.0f} to {hi:.0f} min" if hi - lo > 0.5 else f"{lo:.0f} min", va="center",
                fontsize=30, color="#1a1a1a")
        ax.text(-1.5, yi, name, ha="right", va="center", fontsize=28, color="#1a1a1a")
    ax.axvline(45, color="#d1495b", lw=3, ls="--")
    ax.text(45.6, 2.62, "REQ-310: 45 min", fontsize=26, color="#d1495b", va="bottom")
    ax.set_xlim(0, 92)
    ax.set_ylim(-0.6, 2.9)
    ax.set_yticks([])
    ax.set_xlabel("minutes from the robot's place to its pick (bars: middle of each step's range; line: range of the total)",
                  fontsize=20, color="#333333")
    ax.tick_params(axis="x", labelsize=24, colors="#333333")
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    # direct key for the gray, blue and amber steps, under the axis
    kx = 0.05
    for kind, label, wd in (("move", "moving the sample", 0.235), ("purge", "purge", 0.12), ("heat", "heat-up", 0.14),
                            ("process", "reduce, then grow", 0.235), ("cool", "cool-down to 60 °C", 0.2)):
        fig.patches.append(matplotlib.patches.Rectangle((kx, 0.065), 0.018, 0.032, transform=fig.transFigure,
                                                        color=KIND_COLOR[kind]))
        fig.text(kx + 0.024, 0.08, label, fontsize=24, va="center", color="#333333")
        kx += wd
    fig.text(0.03, 0.92, f"Option C's runs take {T['C'][0]:.0f} to {T['C'][1]:.0f} min; today's take {T['A'][1]:.0f}",
             fontsize=44, fontweight="bold", color="#1a1a1a")
    fig.text(0.03, 0.855, "Its furnace stays hot and the sample cools in the load lock (agent estimate, not measured)",
             fontsize=27, color="#555555")
    fig.text(0.03, 0.012, f"SIMULATED  |  Python, Matplotlib  |  agent estimate from cycle_time.py, not measured  |  commit {commit()}",
             fontsize=20, color="#8a8a8a")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=100)
    plt.close(fig)


def main() -> int:
    T = totals()
    lines = ["# Run time of today's cell (A), option B and option C", "",
             "Generated by `cycle_time.py`. Minutes from the robot placing the carrier to the robot picking it, at "
             "REQ-705's 60 C pick limit. A's total is the operations model's base case; B's and C's are agent "
             "estimates (ranges) until POC-301 and a transfer mock-up measure them.", "",
             "| Step | A | B | C | Basis |", "|---|---|---|---|---|"]

    def f(r):
        lo, hi = r
        return "" if hi == 0 else (f"{lo:.1f}" if abs(hi - lo) < 0.05 else f"{lo:.1f} to {hi:.1f}")
    for s in STEPS:
        lines.append(f"| {s[0]} | {f(s[2])} | {f(s[3])} | {f(s[4])} | {s[5]} |")
    lines.append("| **total** | " + " | ".join(f"**{f(T[o])}**" for o in "ABC") + " | |")
    rpd = {o: (24 * 60 / T[o][1], 24 * 60 / T[o][0]) for o in "ABC"}
    lines += ["", "| | A | B | C |", "|---|---|---|---|",
              "| runs a day, back to back (24 h) | " + " | ".join(f"{rpd[o][0]:.0f} to {rpd[o][1]:.0f}" if rpd[o][1] - rpd[o][0] > 0.5
                                                         else f"{rpd[o][0]:.0f}" for o in "ABC") + " |",
              "| REQ-310 (45 min) | " + " | ".join("meets" if T[o][1] <= 45 else ("meets at the low end" if T[o][0] <= 45 else "misses")
                                             for o in "ABC") + " |", "",
              f"C's cool-down, lumped estimate: {C_COOL_AR:.1f} min in argon, {C_COOL_HE:.1f} min with a helium fill "
              "(REQ-303 meters helium). A cold block under the sled in the load lock would shorten it further; "
              "neither is in the BOM yet. In C the furnace is free for the next sample only once this one is out of "
              "the load lock (one sled path): a second sled and a parking shelf in the load lock would overlap them.", ""]
    (HERE / "cycle-time.md").write_text("\n".join(lines) + "\n")
    (HERE / "cycle-time.json").write_text(json.dumps(dict(totals_min=T, runs_per_day=rpd, c_cool_argon_min=C_COOL_AR,
                                                          c_cool_helium_min=C_COOL_HE), indent=1))
    figure(T, HERE / "img" / "cycle_time.png")
    print("\n".join(lines[-8:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
