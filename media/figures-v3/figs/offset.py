"""Substrate against heater thermocouple at the 550, 750 and 950 °C set points (thermal FEA, run 1).

Replots charts.py `offset` (PR 65, scene 9) from run 1's own case files: each steady case holds the heater
element (at the thermocouple's depth) at the set point, and the substrate center is read from the same
JSON. The two lines share one temperature axis, so the gap reads as a distance that grows with the set point.

    python figs/offset.py
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

CASE = "simulation/thermal-fea/out/cell/coarse/h2ar60_{sp}_bare.json"
README = "simulation/thermal-fea/README.md"
DATA = Path(__file__).resolve().parents[1] / "data" / "offset.csv"


def cases():
    rows = []
    for sp in (550, 750, 950):
        d = json.loads(S.git_show(SIM, CASE.format(sp=sp)))
        assert d["inputs"]["gas"] == "h2ar60" and d["inputs"]["T_set_C"] == float(sp), d["inputs"]
        assert d["result"]["ELEMENT"]["max"] == d["result"]["ELEMENT"]["min"] == float(sp)
        rows.append((float(sp), d["result"]["substrate"]["center"]))
    return rows


def main():
    rows = cases()
    sp = [r[0] for r in rows]
    sub = [r[1] for r in rows]
    gap = [a - b for a, b in zip(sp, sub)]
    # The README's T1a row states the same offsets; fail loudly if the two ever disagree.
    t1a = S.git_show(SIM, README).decode()
    for g in gap:
        assert f"{g:.0f} K" in t1a, f"{g:.0f} K not in the README's T1a row"

    title = (f"The substrate runs {gap[0]:.0f} to {gap[-1]:.0f} °C below the heater thermocouple, "
             "more at higher set points")
    fig, ax = S.frame(title, tag="SIMULATED, thermal FEA run 1 in 60/40 H₂/Ar, not validated",
                      rect=(0.20, 0.20, 0.66, 0.57))
    ax.set_xlim(400, 1000)
    ax.set_ylim(-0.75, 2.5)
    ys = [2, 1, 0]  # 550 at the top, 950 at the bottom
    for y, a, b, g in zip(ys, sp, sub, gap):
        ax.plot([b, a], [y, y], color=S.LIGHT, lw=14, solid_capstyle="butt", zorder=1)
        ax.plot([a], [y], "o", color=S.GRAY, ms=30, zorder=3)
        ax.plot([b], [y], "o", color=S.EMPH, ms=30, zorder=3)
        ax.text((a + b) / 2, y + 0.16, f"{g:.0f} °C", ha="center", va="bottom", fontsize=S.TEXT,
                color=S.DARK)
    ax.text(sub[-1], -0.2, "substrate", ha="center", va="top", fontsize=S.TEXT, color=S.EMPH)
    ax.text(sp[-1], -0.2, "thermocouple", ha="center", va="top", fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks(ys, [f"{x:.0f} °C" for x in sp])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([400, 600, 800, 1000])
    ax.set_xlabel("temperature (°C)", labelpad=12)
    ax.set_ylabel("heater set point", labelpad=16)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["heater_set_point_C", "thermocouple_C", "substrate_center_C",
                    "substrate_below_thermocouple_K"])
        for x, b, g in zip(sp, sub, gap):
            w.writerow([f"{x:.0f}", f"{x:.0f}", f"{b:.1f}", f"{g:.1f}"])

    S.save(fig, "offset",
           sources=[dict(commit=SIM, path=CASE.format(sp=s), what="steady case, 60/40 H2/Ar, coarse mesh: "
                         "result.substrate.center; the heater element is held at the set point")
                    for s in (550, 750, 950)]
           + [dict(commit=SIM, path=README, what="row T1a: 171 K at 950 C, 112 K at 750 C, 63 K at 550 C")],
           numbers=dict(substrate_center_C={f"{x:.0f} C set point": b for x, b in zip(sp, sub)},
                        substrate_below_thermocouple_K={f"{x:.0f} C set point": round(g, 1)
                                                        for x, g in zip(sp, gap)}),
           replaces="PR 65 charts.py `offset`", scene="9",
           notes="The model's heater is a layer at the thermocouple's depth held at the set point, so the "
                 "thermocouple line is the set point. Coarse mesh: the fine mesh gives 775.7 C at 950 C "
                 "(README section 4). Data: data/offset.csv.")


if __name__ == "__main__":
    main()
