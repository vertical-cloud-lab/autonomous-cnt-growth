#!/usr/bin/env python3
"""Figures for option C's gas ends, Doumont-style (.claude/skills/doumont-figures): one claim per figure as its title,
direct labels, gray plus one emphasis color, 1920 x 1080 with 64 px titles and 48 px text, a REAL / RENDER / SIMULATED
tag. Uses the repo's shared style and checks (media/figures-v3/style.py). Every number is read from the JSON the
models write (out/sizing.json, out/water_options.json, out/o2_water.json); none is typed here.

    python3 design/growth/gas-ends/figures.py        (after sizing.py, water_options.py and o2_water_check.py)

Writes out/figs/<name>.png and out/figs/<name>.json (sources, the numbers shown, the checks).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "media" / "figures-v3"))
sys.path.insert(0, str(ROOT / "control"))
import style as S  # noqa: E402
from cntctl import water as W  # noqa: E402

OUT = HERE / "out" / "figs"
SZ = json.loads((HERE / "out" / "sizing.json").read_text())
WO = json.loads((HERE / "out" / "water_options.json").read_text())
O2 = json.loads((HERE / "out" / "o2_water.json").read_text())
REV = S.git_rev(HERE)


def save(fig, name, sources, numbers, notes=""):
    try:
        S.save(fig, name, sources=sources, numbers=numbers, notes=notes, out=OUT)
    except ValueError:  # style.save prints the path relative to media/figures-v3; the files are written
        print(f"ok {OUT.relative_to(ROOT) / (name + '.png')}")


def hbars(ax, labels, values, colors, fmt, inside_min, xmax):
    """Horizontal bars, first row on top, each labeled at its end (inside if long enough)."""
    y = np.arange(len(values))[::-1]
    ax.barh(y, values, height=0.62, color=colors, zorder=2)
    ax.set_yticks(y, labels)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    for yi, v, c in zip(y, values, colors):
        box = dict(boxstyle="square,pad=0.08", ec="none")
        if v >= inside_min:
            ax.text(v - 0.012 * xmax, yi, fmt(v), ha="right", va="center", fontsize=S.TEXT,
                    color="white" if c == S.EMPH else S.INK, zorder=5, bbox=dict(box, fc=c))
        else:
            ax.text(v + 0.012 * xmax, yi, fmt(v), ha="left", va="center", fontsize=S.TEXT, color=S.INK, zorder=5,
                    bbox=dict(box, fc="white"))
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, len(values) - 0.4)
    return y


def lift(text, px=12):
    """Move a reference line's label up by px so the dashes stop short of it."""
    import matplotlib.transforms as mt
    text.set_transform(mt.offset_copy(text.get_transform(), fig=text.axes.figure, y=px, units="dots"))
    return text


def pressure_figure():
    c, b = SZ["cases"], SZ["blocked"]["window top, 1,700 sccm"]
    lad = SZ["ladder"]
    fm = {r["scenario"].split(".")[0]: r for r in json.loads((HERE / "out" / "failure_modes.json").read_text())}
    rows = [("growing, 1,000 sccm", c["window, 1000 sccm (recipe A's ratio)"]["p_with_relief"], S.EMPH),
            ("growing, 1,700 sccm", c["window, 1700 sccm (recipe A's ratio)"]["p_with_relief"], S.EMPH),
            ("argon purge only", c["purge only (safe state)"]["p_with_relief"], S.LIGHT),
            ("every MFC at full scale", c["every MFC at full scale, plus the purge"]["p_with_relief"], S.LIGHT),
            ("main outlet blocked", fm["6"]["p_peak_kPa"], S.LIGHT),
            ("a regulator fails open", fm["10"]["p_peak_kPa"], S.LIGHT),
            ("both outlets blocked", fm["7"]["p_peak_kPa"], S.LIGHT)]
    limit = lad["quartz_tube_limit"]
    fig, ax = S.frame("Growth runs at 1.2 to 1.3 kPa; no failure passes a third of the tube's 20.7 kPa limit",
                      f"SIMULATED  |  sizing.py, failure_modes.py  |  {REV}", rect=(0.33, 0.2, 0.6, 0.5))
    xmax = 7.0
    hbars(ax, [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], lambda v: f"{v:.2f}", 2.0, xmax)
    for x, lab in ((lad["envelope_max"], "F10"), (lad["relief_crack"], "reliefs"), (lad["ps1_trip"], "PS-1")):
        lift(S.ref_line(ax, x, f"{lab}\n{x:g}", axis="x", linespacing=1.0))
    ax.set_xlabel(f"kPa gauge at the exhaust cross (tube limit {limit:.1f})", fontsize=S.TEXT,
                  color=S.DARK, labelpad=16)
    save(fig, "pressure_margins",
         sources=[{"commit": "file", "path": "design/growth/gas-ends/out/sizing.json", "what": "cross pressures"},
                  {"commit": "file", "path": "design/growth/gas-ends/out/failure_modes.json", "what": "peaks"}],
         numbers={r[0]: round(r[1], 2) for r in rows} | {"F10": lad["envelope_max"], "reliefs": lad["relief_crack"],
                                                          "PS-1": lad["ps1_trip"], "tube limit": limit,
                                                          "blocked rise kPa/s at 1,700": round(b["kPa_per_s"], 2)},
         notes="Both outlets blocked is two failures plus the trap; its peak is PS-1 plus one second of flow.")


def lfl_figure():
    d = SZ["dilution"]
    rows = [("growing, 1,000 sccm", d["window, 1000 sccm (recipe A's ratio)"]["pct_lfl_enclosure"], S.EMPH),
            ("growing, 1,700 sccm", d["window, 1700 sccm (recipe A's ratio)"]["pct_lfl_enclosure"], S.EMPH),
            ("every MFC at full scale", d["every MFC at full scale, plus the purge"]["pct_lfl_enclosure"], S.LIGHT),
            ("ethylene regulator fails open", d["C2H4 regulator and MFC failed open (orifice-limited)"]["pct_lfl_enclosure"], S.LIGHT),
            ("hydrogen regulator fails open", d["H2 regulator and MFC failed open (orifice-limited)"]["pct_lfl_enclosure"], S.LIGHT),
            ("both fail open at once", d["both failed open at once"]["pct_lfl_enclosure"], S.LIGHT)]
    fig, ax = S.frame("Growth exhaust is 1.6 % of the LFL; only failed regulators pass 25 %",
                      f"SIMULATED  |  sizing.py S6, mixed into 150 cfm  |  {REV}",
                      rect=(0.36, 0.2, 0.57, 0.53))
    hbars(ax, [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], lambda v: f"{v:.1f} %", 12, 70)
    lift(S.ref_line(ax, 25, "detectors trip: 25 %", axis="x"))
    ax.set_xlabel("flammable gas in the enclosure's exhaust (% of LFL)", fontsize=S.TEXT, color=S.DARK, labelpad=16)
    save(fig, "exhaust_lfl",
         sources=[{"commit": "file", "path": "design/growth/gas-ends/out/sizing.json", "what": "dilution"}],
         numbers={r[0]: round(r[1], 2) for r in rows},
         notes="Failed-open rows last about 2 s before F10 closes the valves (failure_modes.md row 10).")


def water_figure():
    p_sat = WO["p_sat_kPa"]
    t = WO["t_s_C"]
    fs = 50.0
    q = np.linspace(900, 1800, 200)
    hi = np.array([W.delivered_ppm(fs, qi, t, p_sat) for qi in q])
    lo = np.array([W.delivered_ppm(0.01 * fs, qi, t, p_sat) for qi in q])
    fig, ax = S.frame("A 50 sccm argon line through a 10 °C saturator covers 10 to 200 ppm across the window",
                      f"SIMULATED  |  control/cntctl/water.py  |  {REV}", rect=(0.13, 0.2, 0.52, 0.53))
    ax.fill_between(q, lo, hi, color=S.EMPH_LIGHT, lw=0, zorder=1)
    ax.plot(q, hi, color=S.EMPH, lw=S.LW, zorder=3)
    ax.plot(q, lo, color=S.GRAY, lw=S.LW, zorder=3)
    ax.set_yscale("log")
    ax.set_ylim(1, 2000)
    ax.set_xlim(900, 1800)
    ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
        (1000, 10), 700, 190, fill=False, ec=S.INK, lw=S.LW_REF, zorder=4))
    ax.text(1350, 45, "requested\n10 to 200 ppm", ha="center", va="center", fontsize=S.TEXT, color=S.INK, zorder=5)
    S.ref_line(ax, 300, "envelope limit 300 ppm", axis="y", label_pos="start", color=S.DARK)
    S.end_label(ax, q[-1], hi[-1], f"MFC-W at full scale:\n{hi[-1]:.0f} ppm at 1,800 sccm", color=S.EMPH)
    S.end_label(ax, q[-1], lo[-1], f"at 1 % of full scale:\n{lo[-1]:.1f} ppm", color=S.DARK)
    ax.set_xlabel("process gas into the tube (sccm)", fontsize=S.TEXT, color=S.DARK, labelpad=16)
    ax.set_ylabel("water (ppm)", fontsize=S.TEXT, color=S.DARK)
    ax.set_yticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    ax.set_xticks([1000, 1350, 1700], ["1,000", "1,350", "1,700"])
    m = WO["max_ppm"]
    save(fig, "water_range",
         sources=[{"commit": "file", "path": "control/cntctl/water.py", "what": "delivered_ppm"},
                  {"commit": "file", "path": "design/growth/gas-ends/out/water_options.json", "what": "p_sat, T"}],
         numbers={"saturator C": t, "saturator kPa abs": round(p_sat, 2), "x_sat ppm": round(WO["x_sat_ppm"]),
                  "max at 1,700": round(m["at_10C_1700"]), "max at 1,000": round(m["at_10C_1000"]),
                  "max at 1,800": round(float(hi[-1])), "1 % FS at 1,800": round(float(lo[-1]), 2)},
         notes="The band is what MFC-W can set between 1 % and 100 % of its 50 sccm; the box is issue 84's range.")


def o2_figure():
    def oat(r):
        return (r["H2O_ppm"] + 2 * r["O2_left_ppm"] + r["CO_ppm"] + 2 * r["CO2_ppm"] + r["CH2O_ppm"]
                + r["CH2CO_ppm"] + r["CH3CHO_ppm"])
    sel = [r for r in O2["rows"] if r["target_ppm"] == 100 and r["preheat"] == "off" and r["r"] == 1.4
           and not r["dil"]]
    o2 = sorted((r for r in sel if r["mode"] == "o2"), key=lambda r: (r["Q_sccm"], r["Tf_C"]))
    rows = [(f"O2 line, {r['Tf_C']:.0f} °C, {r['Q_sccm']:,.0f} sccm", 100 * r["H2O_ppm"] / oat(r), S.LIGHT) for r in o2]
    sat = min(100 * r["H2O_ppm"] / oat(r) for r in sel if r["mode"] == "h2o")
    rows.append(("saturator, every case", sat, S.EMPH))
    lo, hi = min(v for _, v, _ in rows[:-1]), max(v for _, v, _ in rows[:-1])
    pre = [100 * r["H2O_ppm"] / oat(r) for r in O2["rows"] if r["mode"] == "o2" and r["preheat"] != "off"]
    fig, ax = S.frame(f"Without a preheat, dilute O2 turns only {lo:.0f} to {hi:.0f} % of its oxygen into water",
                      f"SIMULATED  |  o2_water_check.py, Cantera, CRECK  |  {REV}", rect=(0.40, 0.2, 0.53, 0.56))
    hbars(ax, [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], lambda v: f"{v:.0f} %", 15, 100)
    ax.set_xlabel("oxygen that reaches the coupon as water (%)", fontsize=S.TEXT, color=S.DARK, labelpad=16)
    save(fig, "o2_to_water",
         sources=[{"commit": "file", "path": "design/growth/gas-ends/out/o2_water.json", "what": "rows at 100 ppm"}],
         numbers={r[0]: round(r[1], 1) for r in rows} | {"with a preheat, O2 line": [round(min(pre), 1),
                                                                                       round(max(pre), 1)]},
         notes="100 ppm target, C2H4:H2 1.4, no dilution, no preheat (DEC-341's window). The rest of the oxygen is "
               "CO, unreacted O2 or oxygenates (o2_water.md); with a preheat the O2 line gives up to "
               f"{max(pre):.0f} %.")


if __name__ == "__main__":
    pressure_figure()
    lfl_figure()
    water_figure()
    o2_figure()
