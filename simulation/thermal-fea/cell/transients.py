"""Heat-up and cool-down summaries from the transient cases (cell/run.py --cases heatup,cooldown), the time-step
check, and the figures.

    python3 simulation/thermal-fea/cell/transients.py            # reads out/cell/coarse/*.json

Writes out/cell/transients.json and out/cell/transients.md, and figures in out/figures/. All numbers are simulation,
not validated. Rates come from the 60 s output frames (central differences), so they are averages over a minute.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
D = HERE.parent / "out" / "cell" / "coarse"
FIG = HERE.parent / "out" / "figures"
# reference categorical palette, fixed order (dataviz skill; validated light mode, labels carry identity)
C1, C2, C3, C4, C5 = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
INK, INK2 = "#191919", "#666666"
LESKER_RAMP = (2.0, 3.0)      # C/min, VPZL-450 product page (literature/ratings.csv)
ACCUGLASS_RAMP = 10.0         # C/min, Accu-Glass 7056 viewports (cross-check maker)


def load(name):
    return json.loads((D / f"{name}.json").read_text())


def series(hist, *keys):
    out = []
    for h in hist:
        v = h
        for k in keys:
            v = v.get(k) if isinstance(v, dict) else None
        out.append(np.nan if v is None else float(v))
    return np.array(out)


def rate_per_min(t, y):
    return np.gradient(y, t) * 60.0


def first_time(t, y, cond):
    idx = np.where(cond(y))[0]
    return float(t[idx[0]]) if idx.size else None


def summarize_heatup(case, steady):
    h = case["history"]
    t = series(h, "t_s")
    sub = series(h, "substrate", "center")
    gl_v = series(h, "glass", "center_vac")
    gl_a = series(h, "glass", "center_air")
    gl_max = series(h, "glass", "max")
    gl_dT = series(h, "glass", "dT_max_min")
    P = series(h, "energy_W", "heater")
    peek = series(h, "seals", "connector_peek")
    fl = series(h, "seals", "feedthrough_flange")
    s_ss = steady["result"]["substrate"]["center"]
    r_gl = rate_per_min(t, gl_v)
    return dict(
        t_end_s=float(t[-1]), dt_s=case["inputs"]["transient"]["dt"],
        heater_power_peak_W=float(np.nanmax(P)), heater_power_peak_t_s=float(t[np.nanargmax(P)]),
        heater_power_end_W=float(P[-1]), steady_heater_W=steady["result"]["energy_W"]["heater"],
        substrate_end_C=float(sub[-1]), substrate_steady_C=s_ss,
        substrate_within_5C_of_steady_t_s=first_time(t, sub, lambda y: np.abs(y - s_ss) <= 5.0),
        substrate_rate_max_C_per_min=float(np.nanmax(rate_per_min(t, sub))),
        glass_center_vac_rate_max_C_per_min=float(np.nanmax(r_gl)), glass_rate_max_t_s=float(t[np.nanargmax(r_gl)]),
        glass_minutes_above_3C_per_min=float(np.sum(r_gl > LESKER_RAMP[1]) * (t[1] - t[0]) / 60.0),
        glass_dT_peak_K=float(np.nanmax(gl_dT)), glass_dT_peak_t_s=float(t[np.nanargmax(gl_dT)]),
        glass_through_thickness_peak_K=float(np.nanmax(gl_v - gl_a)),
        glass_max_end_C=float(gl_max[-1]), glass_max_steady_C=steady["result"]["glass"]["max"],
        peek_end_C=float(peek[-1]), peek_steady_C=steady["result"]["seals"]["connector_peek"],
        flange_end_C=float(fl[-1]), flange_steady_C=steady["result"]["seals"]["feedthrough_flange"],
    )


def summarize_cooldown(case):
    h = case["history"]
    t = series(h, "t_s")
    sub = series(h, "substrate", "center")
    gl_v = series(h, "glass", "center_vac")
    peek = series(h, "seals", "connector_peek")
    r_gl = rate_per_min(t, gl_v)
    out = dict(t_end_s=float(t[-1]), dt_s=case["inputs"]["transient"]["dt"],
               substrate_start_C=float(sub[0]), substrate_end_C=float(sub[-1]),
               glass_center_vac_cooling_rate_max_C_per_min=float(-np.nanmin(r_gl)),
               glass_minutes_cooling_faster_than_3C_per_min=float(np.sum(r_gl < -LESKER_RAMP[1]) * (t[1] - t[0]) / 60.0),
               peek_max_C=float(np.nanmax(peek)), peek_end_C=float(peek[-1]))
    for thr in (600, 400, 300, 200, 150, 100):
        out[f"substrate_below_{thr}C_t_s"] = first_time(t, sub, lambda y, thr=thr: y < thr)
    return out


def dt_check(a, b, keys):
    """Largest difference between two time steps at their common output times."""
    ta, tb = series(a["history"], "t_s"), series(b["history"], "t_s")
    common = np.intersect1d(np.round(ta, 3), np.round(tb, 3))
    res = {}
    for k in keys:
        ya = series(a["history"], *k)
        yb = series(b["history"], *k)
        ia = [int(np.where(np.round(ta, 3) == c)[0][0]) for c in common]
        ib = [int(np.where(np.round(tb, 3) == c)[0][0]) for c in common]
        d = np.abs(ya[ia] - yb[ib])
        res[".".join(k)] = dict(max_abs_diff=round(float(np.nanmax(d)), 2),
                                at_t_s=float(common[int(np.nanargmax(d))]),
                                value_fine_dt=round(float(yb[ib][int(np.nanargmax(d))]), 2))
    return dict(times_compared=len(common), t_max_s=float(common[-1]), diffs=res)


def label_end(ax, t, y, text, color, dy=0.0):
    ax.annotate(text, (t[-1], y[-1]), xytext=(4, dy), textcoords="offset points", va="center", fontsize=8,
                color=INK)
    ax.plot([t[-1]], [y[-1]], "o", ms=3, color=color)


def style(ax):
    ax.grid(True, color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999999")
    ax.tick_params(colors=INK2, labelsize=8)


def fig_heatup(case, path):
    h = case["history"]
    t = series(h, "t_s") / 60.0
    amp = case["inputs"]["amplitude"]
    ta = np.array([a[0] for a in amp]) / 60.0
    Ta = np.array([a[1] for a in amp]) - 273.15
    fig, axs = plt.subplots(3, 1, figsize=(7.5, 8.2), sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1.2, 0.8]))
    ax = axs[0]
    ax.plot(ta, Ta, "--", color=INK2, lw=1.2)
    ax.annotate("heater set point (100 C/min)", (ta[1], Ta[1]), xytext=(6, 6), textcoords="offset points",
                fontsize=8, color=INK2)
    sub = series(h, "substrate", "center")
    ax.plot(t, sub, color=C1, lw=2)
    label_end(ax, t, sub, "substrate center", C1, dy=-8)
    ax.set_ylabel("temperature (C)", color=INK, fontsize=9)
    ax.set_title("Heat-up to 950 C in 60/40 H2/Ar, bare copper coil (simulation, coarse mesh, dt 20 s)",
                 fontsize=9.5, color=INK, loc="left")
    style(ax)
    ax = axs[1]
    for key, lab, col, dy in ((("glass", "center_vac"), "glass, vacuum face", C2, 7),
                              (("glass", "center_air"), "glass, air face", C5, 2),
                              (("seals", "connector_peek"), "PEEK connector", C3, -10),
                              (("seals", "feedthrough_flange"), "feedthrough flange", C4, 0)):
        y = series(h, *key)
        ax.plot(t, y, color=col, lw=2)
        label_end(ax, t, y, lab, col, dy=dy)
    ax.set_ylabel("temperature (C)", color=INK, fontsize=9)
    style(ax)
    ax = axs[2]
    P = series(h, "energy_W", "heater")
    ax.plot(t, P, color=C1, lw=2)
    label_end(ax, t, P, "heater power", C1)
    ax.set_ylabel("heater power (W)", color=INK, fontsize=9)
    ax.set_xlabel("time (min)", color=INK, fontsize=9)
    style(ax)
    for a in axs:
        a.set_xlim(0, t[-1] * 1.32)
    fig.text(0.01, 0.005, "simulation: CalculiX 2.21, ray-traced view factors; not validated by measurement",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_cooldown(case, path):
    h = case["history"]
    t = series(h, "t_s") / 60.0
    fig, axs = plt.subplots(2, 1, figsize=(7.5, 6.2), sharex=True)
    ax = axs[0]
    sub = series(h, "substrate", "center")
    ax.plot(t, sub, color=C1, lw=2)
    label_end(ax, t, sub, "substrate center", C1)
    ax.set_ylabel("temperature (C)", color=INK, fontsize=9)
    ax.set_title("Cool-down from 950 C, heater off, Ar purge (simulation, coarse mesh, dt 30 s)", fontsize=9.5,
                 color=INK, loc="left")
    style(ax)
    ax = axs[1]
    for key, lab, col, dy in ((("glass", "center_vac"), "glass, vacuum face", C2, 0),
                              (("seals", "connector_peek"), "PEEK connector", C3, 4),
                              (("seals", "feedthrough_flange"), "feedthrough flange", C4, -4)):
        y = series(h, *key)
        ax.plot(t, y, color=col, lw=2)
        label_end(ax, t, y, lab, col, dy=dy)
    ax.set_ylabel("temperature (C)", color=INK, fontsize=9)
    ax.set_xlabel("time (min)", color=INK, fontsize=9)
    style(ax)
    for a in axs:
        a.set_xlim(0, t[-1] * 1.3)
    fig.text(0.01, 0.005, "simulation: CalculiX 2.21, ray-traced view factors; not validated by measurement",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_glass_rate(up, down, path):
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    for case, lab, col in ((up, "heat-up", C2), (down, "cool-down", C1)):
        h = case["history"]
        t = series(h, "t_s")
        r = rate_per_min(t, series(h, "glass", "center_vac"))
        ax.plot(t / 60.0, r, color=col, lw=2)
        i = int(np.nanargmax(np.abs(r)))                       # label at the extreme, where the curves are apart
        ax.annotate(f"{lab}: {r[i]:+.1f} C/min at {t[i] / 60:.0f} min", (t[i] / 60.0, r[i]),
                    xytext=(10, 6 if r[i] > 0 else -12), textcoords="offset points", fontsize=8, color=INK)
        ax.plot([t[i] / 60.0], [r[i]], "o", ms=4, color=col)
    ax.axhspan(-LESKER_RAMP[1], LESKER_RAMP[1], color="#efefef", zorder=0)
    ax.annotate("within Lesker's 2-3 C/min (shaded: +/- 3)", (0.3, LESKER_RAMP[1]), xytext=(0, 4),
                textcoords="offset points", fontsize=8, color=INK2)
    ax.set_ylabel("glass center heating rate (C/min)", color=INK, fontsize=9)
    ax.set_xlabel("time (min)", color=INK, fontsize=9)
    ax.set_title("Viewport glass (vacuum face, center): rate of change (simulation)", fontsize=9.5, color=INK,
                 loc="left")
    style(ax)
    ax.set_xlim(0, 33)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    steady = load("h2ar60_950_bare")
    up20, up10 = load("heatup_950_dt20"), load("heatup_950_dt10")
    dn30, dn15 = load("cooldown_950_ar_dt30"), load("cooldown_950_ar_dt15")
    keys = [("substrate", "center"), ("glass", "center_vac"), ("glass", "dT_max_min"),
            ("seals", "connector_peek"), ("energy_W", "heater")]
    res = dict(heatup=summarize_heatup(up20, steady), heatup_dt10=summarize_heatup(up10, steady),
               cooldown=summarize_cooldown(dn30), cooldown_dt15=summarize_cooldown(dn15),
               dt_check_heatup=dt_check(up20, up10, keys), dt_check_cooldown=dt_check(dn30, dn15, keys[:4]),
               ratings=dict(lesker_ramp_C_per_min=LESKER_RAMP, accuglass_ramp_C_per_min=ACCUGLASS_RAMP))
    (D.parent / "transients.json").write_text(json.dumps(res, indent=1) + "\n")
    fig_heatup(up20, FIG / "heatup_950.png")
    fig_cooldown(dn30, FIG / "cooldown_950_ar.png")
    fig_glass_rate(up20, dn30, FIG / "glass_rate.png")
    u, c = res["heatup"], res["cooldown"]
    lines = ["# Transients (simulation, coarse mesh)", "",
             "| Heat-up to 950 C at 100 C/min, H2/Ar 60/40 | dt 20 s | dt 10 s |", "|---|---|---|"]
    for k in ("heater_power_peak_W", "heater_power_peak_t_s", "substrate_within_5C_of_steady_t_s",
              "substrate_rate_max_C_per_min", "glass_center_vac_rate_max_C_per_min", "glass_minutes_above_3C_per_min",
              "glass_dT_peak_K", "glass_through_thickness_peak_K", "glass_max_end_C", "peek_end_C", "flange_end_C"):
        v10 = res["heatup_dt10"].get(k)
        lines.append(f"| {k} | {u[k]:.4g} | {'' if v10 is None else f'{v10:.4g}'} |" if u[k] is not None else f"| {k} | not reached | |")
    lines += ["", "| Cool-down from 950 C, heater off, Ar | dt 30 s | dt 15 s (to 600 s) |", "|---|---|---|"]
    for k in c:
        v15 = res["cooldown_dt15"].get(k)
        fmt = lambda v: "not reached in the run" if v is None else f"{v:.4g}"
        lines.append(f"| {k} | {fmt(c[k])} | {fmt(v15)} |")
    lines += ["", "Time-step check (largest difference at common output times):", ""]
    for name in ("dt_check_heatup", "dt_check_cooldown"):
        for k, v in res[name]["diffs"].items():
            lines.append(f"- {name}, {k}: {v['max_abs_diff']} at t = {v['at_t_s']:.0f} s (fine-step value {v['value_fine_dt']})")
    (D.parent / "transients.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
