"""Carbon infiltration (run 7): the hottest substrate that still fills a forest evenly, against forest height.

Replots simulation/infiltration/out/fig_fill_map.png (PR 65, scene 11). The old figure was four fill-fraction maps
(substrate temperature by forest height, one per reactor option) with 0.5, 0.8 and 0.9 contours. The comparison
the video needs is the 0.9 contour of each reactor option on one axis: the highest substrate temperature at
which the fill is still 0.9 or more when the top seals (1 = a uniform fill), against forest height. Values are
run 7's own (map_tortuosity.json, linear interpolation in temperature on the 25 C grid), at the central
tortuosity 1, with the tortuosity range 0.54 to 4.4 shaded for the preheater-off cell. The fourth map of the
old figure, "isothermal, no precursor", is a model reference rather than a reactor option and is left out.

    python figs/infiltration_limit.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

SRC = "simulation/infiltration/out/map_tortuosity.json"
MAPS = "simulation/infiltration/out/maps.json"
DATA = Path(__file__).resolve().parents[1] / "data"
SCEN = [("cold-wall, preheater off", "preheater off", S.EMPH),
        ("cold-wall, preheater on", "preheater on", S.GRAY),
        ("hot-wall furnace (BYU-like)", "hot-wall furnace", S.DARK)]


def t90(F, T):
    """Highest T with fill >= 0.9 (linear in T between grid points), as map_tortuosity.py does."""
    out = []
    for fr in F:
        fr = np.array([np.nan if v is None else v for v in fr], float)
        ok = np.where(fr >= 0.9)[0]
        if len(ok) == 0:
            out.append(None)
        elif ok[-1] == len(fr) - 1:
            out.append(float(T[-1]))
        else:
            j = ok[-1]
            out.append(float(np.interp(0.9, [fr[j + 1], fr[j]], [T[j + 1], T[j]])))
    return out


def main():
    d = json.loads(S.git_show(SIM, SRC))
    maps = json.loads(S.git_show(SIM, MAPS))
    T, H = np.array(d["T_C"]), np.array(d["H_m"]) * 1e3  # C, mm
    tm = d["T_max_for_fill_0p9_C"]
    # recount: the boundary from the fill values in this file, and the central case from maps.json too
    for key, fill in d["fill_at_seal"].items():
        assert all((a is None and b is None) or abs(a - b) < 1e-6 for a, b in zip(t90(fill, T), tm[key])), key
    for name, _, _ in SCEN:
        assert all(abs(a - b) < 1e-6 for a, b in zip(t90(maps[name]["fill_at_seal"], T), tm[f"{name} | tau 1"])), name

    central = {n: np.array(tm[f"{n} | tau 1"], float) for n, _, _ in SCEN}
    off_lo = np.array(tm["cold-wall, preheater off | tau 4.4"], float)
    off_hi = np.array(tm["cold-wall, preheater off | tau 0.54"], float)
    top = T[-1]
    end = {n: central[n][-1] for n, _, _ in SCEN}

    fig, ax = S.frame(f"With the preheater off, 2\u00a0mm forests fill evenly to {end[SCEN[0][0]]:.0f}\u00a0°C; "
                      f"hot-wall furnaces, to {end[SCEN[2][0]]:.0f}\u00a0°C",
                      tag="SIMULATED, infiltration model calibrated on BYU data (run 7)",
                      rect=(0.15, 0.21, 0.52, 0.53))
    ax.set_xscale("log")
    ax.set_xlim(H[0] * 0.95, H[-1] * 1.05)
    ax.set_ylim(740, 1012)
    ax.fill_between(H, off_lo, off_hi, color=S.EMPH_LIGHT, alpha=0.45, lw=0, zorder=1)
    for name, label, col in SCEN:
        y = central[name]
        sat = y >= top - 1e-9  # fill still 0.9 or more at the map's top temperature
        ax.plot(H[~sat], y[~sat], color=col, lw=S.LW if col == S.EMPH else S.LW * 0.75, zorder=3,
                solid_capstyle="round")
        if sat.any():
            k = np.where(~sat)[0][0]
            ax.plot(np.r_[H[sat], H[k]], np.r_[y[sat], y[k]], color=col, lw=3, ls=(0, (2, 3)), zorder=3)
    S.end_label(ax, H[-1], end[SCEN[0][0]] + 10, f"preheater off: {end[SCEN[0][0]]:.0f} °C", color=S.EMPH,
                dx_px=24, va="bottom")
    S.end_label(ax, H[-1], end[SCEN[0][0]] + 6, f"({off_lo[-1]:.0f} to {off_hi[-1]:.0f} °C, shaded)",
                color=S.EMPH, dx_px=24, va="top")
    S.end_label(ax, H[-1], end[SCEN[1][0]] - 22, f"preheater on: {end[SCEN[1][0]]:.0f} °C", color=S.GRAY,
                dx_px=24)
    S.end_label(ax, H[-1], end[SCEN[2][0]], f"hot-wall furnace: {end[SCEN[2][0]]:.0f} °C", color=S.DARK,
                dx_px=24)
    ax.text(H[0], top + 4, "1000 °C or more (top of the map)", ha="left", va="bottom", fontsize=S.TEXT,
            color=S.GRAY)
    ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2])
    ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1", "2"])
    ax.minorticks_off()
    ax.set_yticks([750, 800, 850, 900, 950, 1000])
    ax.set_xlabel("forest height (mm)", labelpad=12)
    ax.set_ylabel("hottest substrate for 90 % fill (°C)", labelpad=16)

    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "infiltration_limit.csv", "w") as f:
        f.write("forest_height_mm,T_max_90pct_fill_C_preheater_off,T_max_90pct_fill_C_preheater_on,"
                "T_max_90pct_fill_C_hot_wall,T_max_C_preheater_off_tortuosity_4p4,"
                "T_max_C_preheater_off_tortuosity_0p54\n")
        for i, h in enumerate(H):
            f.write(f"{h:.4f}," + ",".join(f"{v[i]:.1f}" for v in (central[SCEN[0][0]], central[SCEN[1][0]],
                                                                       central[SCEN[2][0]], off_lo, off_hi)) + "\n")

    S.save(fig, "infiltration_limit",
           sources=[dict(commit=SIM, path=SRC, what="T_max_for_fill_0p9_C and fill_at_seal, 3 reactor options x "
                                                    "tortuosity 0.54, 1, 4.4; 11 heights x 11 temperatures"),
                    dict(commit=SIM, path=MAPS, what="central fill maps (tortuosity 1), checked to give the same boundary")],
           numbers=dict(height_mm=[round(float(h), 4) for h in H],
                        T_max_C_tau1={lab: [round(float(v), 1) for v in central[n]] for n, lab, _ in SCEN},
                        preheater_off_2mm_C=dict(tau_1=round(end[SCEN[0][0]], 1), tau_4p4=round(off_lo[-1], 1),
                                                 tau_0p54=round(off_hi[-1], 1)),
                        hot_wall_2mm_C=round(end[SCEN[2][0]], 1), preheater_on_2mm_C=round(end[SCEN[1][0]], 1),
                        saturated_note="1000 C means a fill of 0.9 or more still at the map's top, 1000 C"),
           replaces=f"{SIM}:simulation/infiltration/out/fig_fill_map.png", scene="11",
           notes="Fill = fill fraction when the top of the forest seals (1 = uniform), 300 um-class BYU forest "
                 "parameters, 86 kPa, central inputs; 'evenly' means 0.9 or more. Shaded: the forest's gas "
                 "tortuosity from 0.54 to 4.4 (BYU's two measurements disagree; README item 4). The narration's "
                 "'about 880 degrees, give or take 50' matches 882 C (811 to 915 C over that range). Preheater on "
                 "is the MTI tube at 1.5 s hot; hot-wall furnace is BYU-like. data/infiltration_limit.csv holds "
                 "the plotted values.")


if __name__ == "__main__":
    main()
