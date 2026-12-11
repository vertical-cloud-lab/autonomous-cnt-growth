"""Figures for run 5 (power, heat and utilities), from out/run_model.json and the time-series CSVs.

    python simulation/power-utilities/model/plots.py            # writes figures/*.png
    python simulation/power-utilities/model/plots.py --anim     # also figures/anim_run_fast.mp4

Palette: the dataviz skill's reference categorical order (validated: worst adjacent CVD dE 11.8, normal
vision 20.5; four slots under 3:1 contrast on white, so the large segments carry direct labels and every
figure has its numbers in out/). Every figure is a simulation, not a measurement.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
FIG = HERE.parent / "figures"

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GROUPS = ["Preheat furnace", "Stage heater supply", "Scroll pump", "Controls, gas and safety (24 V)",
          "Optics, computers and test station", "HEPA enclosure", "Chiller", "Robot charger"]
MERGE = {"Optics and computers": "Optics, computers and test station",
         "Mechanical test": "Optics, computers and test station"}
COLOR = dict(zip(GROUPS, SERIES))
HEAT = {"to room": "#257de0", "to cooling water": "#00b894", "to exhaust": "#f47230"}   # slots 1, 3, 2
TAG = "Simulation, not measured"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlecolor": INK, "legend.frameon": False, "figure.dpi": 150, "savefig.dpi": 150,
})


def read_series(path: Path) -> dict:
    rows = list(csv.DictReader(path.open()))
    out = {"t": np.array([float(r["t_min"]) for r in rows]), "phase": [r["phase"] for r in rows]}
    for k in rows[0]:
        if k in ("t_min", "phase"):
            continue
        out[k] = np.array([float(r[k]) for r in rows])
    g = {name: np.zeros(len(rows)) for name in GROUPS}
    for k in rows[0]:
        if k.endswith(" (W)"):
            name = MERGE.get(k[:-4], k[:-4])
            g[name] = g[name] + out[k]
    out["groups"] = g
    return out


def phase_spans(t, phase):
    spans, start = [], 0
    for i in range(1, len(phase) + 1):
        if i == len(phase) or phase[i] != phase[start]:
            spans.append((phase[start], t[start] - (t[1] - t[0]), t[i - 1]))
            start = i
    return spans


def shade_phases(axes, spans, label_ax=None, min_label_min=1.5):
    for k, (name, a, b) in enumerate(spans):
        for ax in axes:
            if k % 2 == 0:
                ax.axvspan(a, b, color="#f4f4f4", lw=0, zorder=0)
        if label_ax is not None and b - a >= min_label_min:
            label_ax.text((a + b) / 2, 1.02, name.replace("+", " + "), transform=label_ax.get_xaxis_transform(),
                          ha="center", va="bottom", fontsize=7.5, color=INK2, rotation=0 if b - a > 12 else 90)


def stack(ax, t, groups, label_min_w=60.0):
    base = np.zeros_like(t)
    handles = []
    for name in GROUPS:
        y = groups[name]
        h = ax.fill_between(t, base, base + y, color=COLOR[name], lw=0.6, edgecolor=SURF, label=name, zorder=2)
        handles.append(h)
        # direct label at the widest point if the segment is thick enough
        if y.max() >= label_min_w:
            i = int(np.argmax(y))
            ax.text(t[i], base[i] + y[i] / 2, name.split(" (")[0], fontsize=7, color=INK, ha="center", va="center",
                    zorder=3, bbox=dict(boxstyle="round,pad=0.15", fc=SURF, ec="none", alpha=0.75))
        base = base + y
    ax.plot(t, base, color=INK, lw=1.0, zorder=3)
    return handles, base


def fig_run(name: str, title: str, fname: str) -> None:
    s = read_series(OUT / f"timeseries_run_{name}.csv")
    t = s["t"]
    fig, axs = plt.subplots(3, 1, figsize=(10, 7.4), sharex=True, gridspec_kw={"height_ratios": [1, 2.4, 1.3]})
    spans = phase_spans(t, s["phase"])
    shade_phases(axs, spans, label_ax=axs[0])
    axs[0].plot(t, s["stage_T_c"], color=SERIES[1], lw=2)
    axs[0].set_ylabel("Substrate, C")
    axs[0].set_ylim(0, max(1000, s["stage_T_c"].max() * 1.1))
    handles, total = stack(axs[1], t, s["groups"])
    axs[1].set_ylabel("Electrical input, W")
    axs[1].set_ylim(0, total.max() * 1.18)
    i = int(np.argmax(total))
    axs[1].annotate(f"peak {total[i]:.0f} W", (t[i], total[i]), xytext=(6, 8), textcoords="offset points", fontsize=8,
                    color=INK)
    lab = {"to_room_w": "to room", "to_water_w": "to cooling water", "to_exhaust_w": "to exhaust"}
    for k, v in lab.items():
        axs[2].plot(t, s[k], color=HEAT[v], lw=2, label=v)
        axs[2].text(t[-1] + 0.5, s[k][-1], v, fontsize=7.5, color=INK, va="center")
    axs[2].set_ylabel("Heat, W")
    axs[2].set_xlabel("Time from load, min")
    axs[2].set_ylim(0, max(s["to_room_w"].max(), 200) * 1.15)
    axs[1].legend(handles=handles[::-1], loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5)
    e = np.sum(total) * (t[1] - t[0]) / 60 / 1e3
    fig.suptitle(title, x=0.02, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.02, 0.935, f"{TAG}. Robot charger shown as the run's average battery draw; {e:.2f} kWh for the run. "
             "Gray bands: recipe steps.", fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.08, right=0.76, top=0.82, bottom=0.07, hspace=0.12)
    fig.savefig(FIG / fname)
    plt.close(fig)


def fig_day() -> None:
    s = read_series(OUT / "timeseries_day1_fast.csv")
    t = s["t"] / 60.0
    fig, axs = plt.subplots(3, 1, figsize=(10, 7.2), sharex=True, gridspec_kw={"height_ratios": [2.6, 1, 1.2]})
    handles, total = stack(axs[0], t, s["groups"], label_min_w=1e9)   # 8 series: legend only, no direct labels
    axs[0].set_ylabel("Electrical input, W")
    axs[0].set_ylim(0, total.max() * 1.15)
    axs[0].legend(handles=handles[::-1], loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5)
    axs[1].plot(t, 100 * s["robot_soc"], color=SERIES[7], lw=1.5)
    axs[1].set_ylabel("Robot battery, %")
    axs[1].set_ylim(0, 100)
    axs[2].plot(t, s["to_room_w"] / 1e3, color=HEAT["to room"], lw=1.2)
    axs[2].set_ylabel("Heat to room, kW")
    axs[2].set_xlabel("Hours from a cold start (preheater heat-up at 10 C/min, then the REQ-310 cycle back to back)")
    axs[2].set_xlim(0, 24)
    axs[2].set_xticks(range(0, 25, 2))
    d = json.loads((OUT / "run_model.json").read_text())["day1_fast"]
    fig.suptitle("Campaign day 1: power by load and heat to the room", x=0.02, ha="left", fontsize=11,
                 fontweight="bold", color=INK)
    fig.text(0.02, 0.935, f"{TAG}. {d['runs']} runs, {d['energy_kwh']:.1f} kWh, mean {d['mean_kw']:.2f} kW, peak "
             f"{d['peak_kw']:.2f} kW (charger bursts while the robot tops up between tasks).", fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.08, right=0.76, top=0.88, bottom=0.08, hspace=0.12)
    fig.savefig(FIG / "fig_day1_fast.png")
    plt.close(fig)


def fig_energy() -> None:
    d = json.loads((OUT / "run_model.json").read_text())
    cases = [("day_fast", "REQ-310 cycle, 34 runs\n(chiller: small, thermoelectric class)"),
             ("day_baseline", "Recipe as written\n(20 C/min ramp), 17 runs"),
             ("day_fast_preheat_1000C", "REQ-310 cycle,\npreheater at 1000 C"),
             ("day_fast_process_water", "REQ-310 cycle,\nbuilding process water"),
             ("day_fast_compressor_chiller", "REQ-310 cycle,\ncompressor chiller (0.5 kW)")]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for j, (k, lab) in enumerate(cases):
        g = d[k]["groups_kwh"]
        merged = {n: 0.0 for n in GROUPS}
        for n, v in g.items():
            merged[MERGE.get(n, n)] += v
        left = 0.0
        for n in GROUPS:
            v = merged[n]
            ax.barh(j, v, left=left, color=COLOR[n], edgecolor=SURF, lw=1.2, height=0.62, label=n if j == 0 else None)
            if v >= 2.5:
                ax.text(left + v / 2, j, f"{v:.1f}", ha="center", va="center", fontsize=7, color=INK)
            left += v
        ax.text(left + 0.4, j, f"{left:.1f} kWh", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(cases)), [c[1] for c in cases], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Electrical energy per 24 h day, kWh (preheater already hot)")
    ax.set_xlim(0, 44)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5)
    fig.suptitle("Where a campaign day's electricity goes", x=0.02, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.02, 0.90, f"{TAG}. Nominal inputs; Monte Carlo P5 to P95 for the first bar: "
             f"{d['monte_carlo']['p5_p50_p95']['day_kwh'][0]:.1f} to {d['monte_carlo']['p5_p50_p95']['day_kwh'][2]:.1f} kWh.",
             fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.22, right=0.76, top=0.82, bottom=0.12)
    fig.savefig(FIG / "fig_energy_by_load.png")
    plt.close(fig)


def fig_circuits() -> None:
    d = json.loads((OUT / "run_model.json").read_text())
    rows = d["circuits"]
    mc = d["monte_carlo"]["p5_p50_p95"]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    y = np.arange(len(rows))
    np_a = [r["nameplate_sum_a"] for r in rows]
    worst = [r["sim_peak_a"] for r in rows]
    p95 = [mc[f"{r['circuit']}_peak_a"][2] for r in rows]
    ax.barh(y - 0.22, np_a, height=0.2, color=SERIES[0], label="sum of nameplates", edgecolor=SURF)
    ax.barh(y, worst, height=0.2, color=SERIES[1], label="simulated peak, every device high, preheater 1000 C",
            edgecolor=SURF)
    ax.barh(y + 0.22, p95, height=0.2, color=SERIES[2], label="simulated peak, Monte Carlo P95 (running campaign)",
            edgecolor=SURF)
    ax.axvline(16.0, color="#dc3c3d", lw=1.5)
    ax.text(16.1, -0.65, "16 A: 80 % of a 20 A breaker\n(NEC 210.19, 210.20, 210.23)", fontsize=7.5, color=INK, va="top")
    short = {"C1": "preheat furnace G1", "C2": "growth module (stage supply, pump, 24 V)", "C3": "control and safety panel",
             "C4": "robot charger R11", "C5": "in-situ optics and computers", "C6": "mechanical test station",
             "C7": "chiller (not in a BOM yet)", "C8": "HEPA enclosure SF28"}
    ax.set_yticks(y, [f"{r['circuit']}  {short[r['circuit']]}" for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Current at 120 V, A")
    ax.set_xlim(0, 21)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=7.5)
    fig.suptitle("Branch circuits: every 120 V 20 A circuit stays under its continuous limit", x=0.02, ha="left",
                 fontsize=11, fontweight="bold", color=INK)
    fig.text(0.02, 0.905, f"{TAG}. Nameplate currents stated by makers where given (furnace, pump, charger, supplies), "
             "else nameplate VA / 120 V.", fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.36, right=0.97, top=0.84, bottom=0.12)
    fig.savefig(FIG / "fig_circuits.png")
    plt.close(fig)


def fig_mc() -> None:
    d = json.loads((OUT / "run_model.json").read_text())
    smp = json.loads((OUT / "run_model_mc_samples.json").read_text())
    panels = [("fast_cycle_min", "REQ-310 cycle, min", 45.0, "REQ-310: 45 min"),
              ("day_kwh", "Energy per campaign day, kWh", None, None),
              ("room_peak15_kw", "Heat to room, 15 min peak, kW", None, None),
              ("water_peak_w", "Heat into cooling water, peak, W", None, None)]
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.2))
    for ax, (k, lab, line, ltxt) in zip(axs, panels):
        x = np.array(smp[k])
        ax.hist(x, bins=30, color=SERIES[0], edgecolor=SURF, lw=0.6)
        p5, p50, p95 = d["monte_carlo"]["p5_p50_p95"][k]
        for v in (p5, p95):
            ax.axvline(v, color=INK2, lw=1, ls=(0, (3, 2)))
        ax.axvline(p50, color=INK, lw=1.2)
        if line is not None:
            ax.axvline(line, color="#dc3c3d", lw=1.5)
            ax.text(line, ax.get_ylim()[1] * 0.95, " " + ltxt, color=INK, fontsize=7.5, va="top")
        ax.set_xlabel(lab)
        ax.set_yticks([])
        ax.grid(False)
        ax.set_title(f"P50 {p50:.3g}  (P5 {p5:.3g}, P95 {p95:.3g})", fontsize=8, fontweight="normal", color=INK2)
    fig.suptitle(f"Monte Carlo, {d['monte_carlo']['n']} Latin hypercube samples", x=0.02, ha="left", fontsize=11,
                 fontweight="bold", color=INK)
    fig.text(0.02, 0.86, f"{TAG}. Inputs: every device's draw inside its range, stage and furnace loss factors, "
             f"supply efficiencies, chiller, charger. {100 * d['monte_carlo']['frac_fast_cycle_over_45min']:.0f} % of "
             "samples miss REQ-310.", fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.03, right=0.99, top=0.74, bottom=0.18, wspace=0.12)
    fig.savefig(FIG / "fig_monte_carlo.png")
    plt.close(fig)


def fig_hvac() -> None:
    import gzip
    import sys
    sys.path.insert(0, str(HERE))
    import run_model as rm
    d = json.loads((OUT / "run_model.json").read_text())
    wx = rm.load_weather()
    h = d["hvac_noaa_mean_shift"]
    shift = h["t_shift_c"]
    t = wx["t"] + shift
    months = np.array([int(x[5:7]) for x in wx["time"]])
    mdot = h["mdot_kg_s_mean"]
    q = d["day_fast"]["heat_room_mean_kw"] * 1e3
    ts = 22.0 - q / (mdot * 1006.0)
    heat = mdot * 1006.0 * np.maximum(0, ts - t) / 1e3
    cool = mdot * 1006.0 * np.maximum(0, t - ts) / 1e3
    heat0 = mdot * 1006.0 * np.maximum(0, 22.0 - t) / 1e3
    years = h["years"]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    x = np.arange(1, 13)
    hm = np.array([heat[months == m].sum() / years for m in x])
    cm = np.array([cool[months == m].sum() / years for m in x])
    h0 = np.array([heat0[months == m].sum() / years for m in x])
    ax.bar(x - 0.2, hm, width=0.38, color=SERIES[7], label="heating the make-up air", edgecolor=SURF)
    ax.bar(x + 0.2, cm, width=0.38, color=SERIES[0], label="cooling the make-up air (sensible)", edgecolor=SURF)
    ax.plot(x - 0.2, h0, ls="none", marker="_", ms=14, mew=2, color=INK, label="heating with no instrument heat")
    ax.set_xticks(x, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.set_ylabel("Thermal energy, kWh per month")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", fontsize=7.5, ncol=3)
    ax.set_ylim(0, max(hm.max(), h0.max()) * 1.25)
    c = h["cost"]["A"]
    fig.suptitle("750 cfm of 100 % outside air in Provo: the HVAC energy the exhaust costs", x=0.02, ha="left",
                 fontsize=11, fontweight="bold", color=INK)
    fig.text(0.02, 0.865, f"{TAG}. ERA5 hourly 2015-2024 shifted {shift:+.1f} C to NOAA's Provo BYU annual normal; room "
             f"22 C; the supply air absorbs the instrument's {q / 1e3:.2f} kW.\nWith fan power (0.6 to 2.0 W/cfm), gas "
             f"and chilled water at Utah prices: about \\${c['usd_yr_low']:,.0f} to \\${c['usd_yr_high']:,.0f} a year.",
             fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.77, bottom=0.1)
    fig.savefig(FIG / "fig_hvac_monthly.png")
    plt.close(fig)


def anim_run(fname: str = "anim_run_fast.mp4", fps: int = 30, seconds: float = 24.0) -> None:
    import imageio_ffmpeg
    from matplotlib import animation
    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    s = read_series(OUT / "timeseries_run_fast.csv")
    t = s["t"]
    n_frames = int(fps * seconds)
    idx = np.linspace(0, len(t) - 1, n_frames).astype(int)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    gs = fig.add_gridspec(3, 2, width_ratios=[2.3, 1], height_ratios=[1, 2.2, 1.2], left=0.06, right=0.97, top=0.86,
                          bottom=0.08, wspace=0.42, hspace=0.18)
    a0 = fig.add_subplot(gs[0, 0])
    a1 = fig.add_subplot(gs[1, 0], sharex=a0)
    a2 = fig.add_subplot(gs[2, 0], sharex=a0)
    b1 = fig.add_subplot(gs[0:2, 1])
    b2 = fig.add_subplot(gs[2, 1])
    spans = phase_spans(t, s["phase"])
    shade_phases([a0, a1, a2], spans, label_ax=a0)
    a0.plot(t, s["stage_T_c"], color=SERIES[1], lw=2)
    a0.set_ylabel("Substrate, C")
    a0.set_ylim(0, 900)
    _, total = stack(a1, t, s["groups"], label_min_w=1e9)
    a1.set_ylabel("Electrical input, W")
    a1.set_ylim(0, total.max() * 1.15)
    lab = {"to_room_w": "to room", "to_water_w": "to cooling water", "to_exhaust_w": "to exhaust"}
    for k, v in lab.items():
        a2.plot(t, s[k], color=HEAT[v], lw=2)
    a2.set_ylabel("Heat, W")
    a2.set_xlabel("Time from load, min")
    cursors = [ax.axvline(0, color=INK, lw=1.2) for ax in (a0, a1, a2)]
    plt.setp(a0.get_xticklabels(), visible=False)
    plt.setp(a1.get_xticklabels(), visible=False)
    gmax = max(s["groups"][g].max() for g in GROUPS)
    bars = b1.barh(range(len(GROUPS)), [0] * len(GROUPS), color=[COLOR[g] for g in GROUPS], edgecolor=SURF)
    b1.set_yticks(range(len(GROUPS)), [g.split(" (")[0] for g in GROUPS], fontsize=8)
    b1.invert_yaxis()
    b1.set_xlim(0, gmax * 1.35)
    b1.set_xlabel("Electrical input now, W")
    b1.xaxis.set_label_position("top")
    b1.xaxis.tick_top()
    b1.grid(axis="y", visible=False)
    vals = [b1.text(0, i, "", va="center", fontsize=8, color=INK) for i in range(len(GROUPS))]
    hb = b2.barh(range(3), [0, 0, 0], color=list(HEAT.values()), edgecolor=SURF)
    b2.set_yticks(range(3), list(HEAT.keys()), fontsize=8)
    b2.invert_yaxis()
    b2.set_xlim(0, max(s["to_room_w"].max(), 1) * 1.35)
    b2.set_xlabel("Heat now, W")
    b2.grid(axis="y", visible=False)
    hvals = [b2.text(0, i, "", va="center", fontsize=8, color=INK) for i in range(3)]
    title = fig.text(0.02, 0.95, "", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.02, 0.915, f"One REQ-310 growth run: load, purge, 150 C/min ramp, reduce, grow, cool to 50 C, unload, "
             f"weigh, indent, store.  {TAG}.", fontsize=9, color=INK2)

    def update(f):
        i = idx[f]
        for c in cursors:
            c.set_xdata([t[i], t[i]])
        for k, g in enumerate(GROUPS):
            v = s["groups"][g][i]
            bars[k].set_width(v)
            vals[k].set_position((v + gmax * 0.02, k))
            vals[k].set_text(f"{v:.0f}")
        for k, key in enumerate(("to_room_w", "to_water_w", "to_exhaust_w")):
            v = s[key][i]
            hb[k].set_width(v)
            hvals[k].set_position((v + 10, k))
            hvals[k].set_text(f"{v:.0f}")
        title.set_text(f"t = {t[i]:5.1f} min   step: {s['phase'][i]:<9s}   substrate {s['stage_T_c'][i]:4.0f} C   "
                       f"total {total[i]:5.0f} W")
        return []

    ani = animation.FuncAnimation(fig, update, frames=n_frames, blit=False)
    ani.save(FIG / fname, writer=animation.FFMpegWriter(fps=fps, bitrate=3000, codec="libx264",
                                                        extra_args=["-pix_fmt", "yuv420p"]))
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", action="store_true")
    a = ap.parse_args()
    FIG.mkdir(exist_ok=True)
    fig_run("fast", "One growth run at the REQ-310 cycle: power by load, substrate temperature and where the heat goes",
            "fig_run_fast.png")
    fig_run("infiltration", "Growth plus infiltration (REQ-312, 60 min at 900 C), recipe as written (20 C/min ramps)",
            "fig_run_infiltration.png")
    fig_day()
    fig_energy()
    fig_circuits()
    fig_mc()
    fig_hvac()
    if a.anim:
        anim_run()


if __name__ == "__main__":
    main()
