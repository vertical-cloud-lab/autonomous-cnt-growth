"""Figures of the CNT twin's truth against the literature it was calibrated on, Doumont style (one message per figure
as a full-sentence title, direct labels, one emphasis color, a SIMULATED / REAL tag in the bottom-left corner).

    python -m twin.truth_figures          # -> twin/out/truth/fig_*.png

The literature panels use the calibrated model at each paper's own conditions (its reactor family's offsets and the
stated assumptions in calibrate_truth.build_datasets); the cell panels use the campaign's truth (seed 0, with its
hidden field) and twin/out/truth/oracle.json.
"""
from __future__ import annotations

import json
import math

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from twin import calibrate_truth as C  # noqa: E402
from twin import noise as NZ  # noqa: E402
from twin import truth as T  # noqa: E402
from twin import truth_growth as G  # noqa: E402
from twin import truth_mech as M  # noqa: E402

OUT = C.OUT
EMPH = "#0072B2"                 # Okabe-Ito blue: the truth
DATA = "#D55E00"                 # Okabe-Ito vermillion: published points (the one contrast color)
GRAY, LIGHT = "0.35", "0.78"
TAG_LIT = "SIMULATED (truth model) vs REAL (published data)"
LOG_TICKS = dict(Fe=[0.3, 1, 3, 6], AlOx=[3, 10, 30], x_C2H4=[0.02, 0.1, 0.5], water=[1, 10, 100, 1000],
                 Q=[200, 500, 1000, 2000], t_g=[1, 3, 10, 30])
LABELS = dict(T_s="substrate (°C)", Fe="Fe film (nm)", AlOx="Al₂O₃ film (nm)", x_C2H4="C₂H₄ fraction",
              s_H2="H₂ share of the rest", f_He="He share of the inert", water="water (ppm)", Q="total flow (sccm)",
              T_p="preheater (°C)", t_g="growth time (min)")


def style():
    plt.rcParams.update({"font.size": 13, "axes.titlesize": 14, "axes.labelsize": 14, "xtick.labelsize": 12,
                         "ytick.labelsize": 12, "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.dpi": 150, "font.family": "DejaVu Sans", "axes.titleweight": "normal",
                         "axes.titlelocation": "left", "legend.frameon": False})


def finish(fig, title, tag, name, adjust=None):
    fig.subplots_adjust(**(adjust or dict(left=0.07, right=0.90, bottom=0.17, top=0.86, wspace=0.36)))
    fig.suptitle(title, x=0.01, ha="left", fontsize=17)
    fig.text(0.01, 0.01, tag, color=GRAY, fontsize=10, ha="left", va="bottom")
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return OUT / name


def calibrated():
    d = json.loads(G.PARAMS_FILE.read_text())
    return G.load_params(), d["nuisance"], d["source_offsets"]


def lit_state(cal, n, **kw):
    P, nu, off = cal
    return C.Problem.state(None, dict(cond=C.cond(n, **kw)), P, nu, off)


def spread(ax, items, gap=0.06, log=False):
    """Direct labels at line ends, nudged apart vertically so none overlap. items: (x, y, text, color)."""
    f = np.log10 if log else (lambda v: v)
    finv = (lambda v: 10 ** v) if log else (lambda v: v)
    lo, hi = (f(v) for v in ax.get_ylim())
    its = sorted(items, key=lambda r: f(r[1]))
    ys = [f(r[1]) for r in its]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + gap * (hi - lo))
    for (x, _, text, color), y in zip(its, ys):
        ax.annotate(text, (x, finv(y)), xytext=(4, 0), textcoords="offset points", va="center", color=color,
                    fontsize=12, annotation_clip=False)


def end_label(ax, x, y, text, color, dx=4, **kw):
    ax.annotate(text, (x, y), xytext=(dx, 0), textcoords="offset points", va="center", color=color, fontsize=12, **kw)


# ------------------------------------------------------------------ 1. Meshot 2009: rate and terminal height vs preheat
def fig_meshot2009(cal):
    m = C.rd("gas-chemistry__Meshot2009_growth_vs_preheat.csv")
    rate = (m.rate_fig8d_um_s.fillna(m.rate_fig8a_um_s)).values
    Tp = np.linspace(880, 1130, 120)
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    shades = {675: "#9ecae1", 725: "#6baed6", 775: "#3182bd", 825: "#08519c", 875: "#08306b"}
    rows = []
    for Ts, col in shades.items():
        st = lit_state(cal, len(Tp), Ts=Ts, Fe=1.0, Al=10.0, xc=0.197, xh=0.508, xhe=0.295, water=20.0, Q=610.0,
                       Tp=Tp, t_res=0.08, source="sabretube")
        v = st["v0"] * st["g_crowd"] / 60.0
        Ht = G.height(st, st["t_c"]) / 1e3
        sel = m.Ts_C.values == Ts
        for ax, y, yd in ((axs[0], v, rate[sel]), (axs[1], Ht, m.terminal_height_mm.values[sel])):
            ax.plot(Tp, y, color=col, lw=2.2)
            ax.plot(m.Tp_C.values[sel], yd, "o", ms=7, color=col, mec="white", mew=1.0)
        end_label(axs[0], Tp[-1], v[-1], f"{Ts} °C", col)
        rows.append((Ts, float(v.max()), float(Ht.max()), float(Tp[np.argmax(Ht)])))
    axs[0].set_yscale("log")
    axs[0].set_ylabel("initial growth rate (µm/s)")
    axs[1].set_ylabel("terminal height (mm)")
    for ax in axs:
        ax.set_xlabel("preheater temperature (°C)")
        ax.set_xlim(870, 1170)
    axs[0].set_title("rate: lines = truth, dots = Meshot 2009", color=GRAY, fontsize=12)
    axs[1].set_title("height: the hotter the gas, the shorter the catalyst lives", color=GRAY, fontsize=12)
    fig.text(0.99, 0.01, "Meshot 2009: SabreTube, 1 nm Fe, C2H4/H2/He 120/310/180 sccm; 20 ppm water and "
             "0.08 s residence assumed", color=GRAY, fontsize=10, ha="right", va="bottom")
    return rows, finish(fig, "The truth finds Meshot 2009's best preheat near 1000 °C but undershoots the tallest "
                             "forests up to 2x", TAG_LIT, "fig_truth_meshot2009.png")


# ------------------------------------------------------------------ 2. in-situ curves: Li 2016 water series, Meshot 2008
def fig_kinetics(cal):
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    lf = C.rd("growth__li2016_fig8.csv")
    waters = sorted(lf.moisture_ppm.unique())
    shades = ["#9ecae1", "#4292c6", "#2171b5", "#08306b"][-len(waters):]
    labs0, labs1 = [], []
    for w, col in zip(waters, shades):
        g = lf[lf.moisture_ppm == w]
        t = np.linspace(0.05, max(g.time_min.max() * 1.15, 1), 100)
        st = lit_state(cal, 1, Ts=775.0, Fe=1.0, Al=10.0, xc=100 / 600, xh=100 / 600, xhe=400 / 600, water=w, Q=600.0,
                       Tp=775.0, source="hotwall_mit", hot_wall=True)
        H = np.array([G.height(st, np.array([tt]))[0] for tt in t])
        axs[0].plot(t, H / 1e3, color=col, lw=2.2)
        axs[0].plot(g.time_min, g.height_um / 1e3, "o", ms=7, color=col, mec="white")
        labs0.append((t[-1], H[-1] / 1e3, f"{w:g} ppm", col))
    axs[0].set_xlabel("growth time (min)")
    axs[0].set_ylabel("forest height (mm)")
    axs[0].set_title("Li 2016: hot-wall furnace, 775 °C, four water levels", color=GRAY, fontsize=12)
    m8 = C.rd("growth__meshot2008_fig2_insitu_height.csv")
    tps = sorted(m8.preheat_T_C.unique())
    shades = ["#9ecae1", "#4292c6", "#2171b5", "#08306b"][-len(tps):]
    for Tp, col in zip(tps, shades):
        g = m8[m8.preheat_T_C == Tp]
        t = np.linspace(0.05, g.time_s.max() / 60 * 1.1, 100)
        st = lit_state(cal, 1, Ts=825.0, Fe=1.0, Al=10.0, xc=0.197, xh=0.508, xhe=0.295, water=20.0, Q=610.0, Tp=Tp,
                       t_res=0.08, source="sabretube")
        H = np.array([G.height(st, np.array([tt]))[0] for tt in t])
        gg = g.iloc[::max(1, len(g) // 25)]
        axs[1].plot(t, H / 1e3, color=col, lw=2.2)
        axs[1].plot(gg.time_s / 60, gg.height_mm, "o", ms=5, color=col, mec="white")
        labs1.append((t[-1], H[-1] / 1e3, f"{Tp:g} °C", col))
    axs[1].set_xlabel("growth time (min)")
    axs[1].set_title("Meshot 2008: SabreTube, 825 °C substrate, four preheats", color=GRAY, fontsize=12)
    for ax, labs in ((axs[0], labs0), (axs[1], labs1)):
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        spread(ax, labs)
    rm = per_dataset_rmse()
    fig.text(0.99, 0.01, f"log RMSE: Li 2016 heights {rm.get(('li2016_fig8', 'H'), float('nan')):.2f}, "
             f"Meshot 2008 curves {rm.get('meshot2008', float('nan')):.2f}", color=GRAY, fontsize=10, ha="right",
             va="bottom")
    return finish(fig, "One set of constants follows in-situ growth curves from two reactors to about 25 %",
                  TAG_LIT, "fig_truth_kinetics.png")


def per_dataset_rmse():
    import pandas as pd
    d = pd.read_csv(OUT / "calibration_per_dataset.csv")
    out = {(r.dataset, r.observable): r.rmse for r in d.itertuples()}
    m8 = d[d.dataset.str.startswith("meshot2008_fig2")]
    if len(m8):
        out["meshot2008"] = float(np.sqrt(np.sum(m8.rmse ** 2 * m8.n) / m8.n.sum()))
    return out


# ------------------------------------------------------------------ 3. density and alignment
def fig_density_alignment(cal):
    P = cal[0]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    lf = C.rd("growth__li2016_fig8.csv")
    drop = []
    for w in sorted(lf.moisture_ppm.unique()):
        g = lf[lf.moisture_ppm == w]
        t = np.linspace(0.3, 46.0, 80)
        st = lit_state(cal, 1, Ts=775.0, Fe=1.0, Al=10.0, xc=100 / 600, xh=100 / 600, xhe=400 / 600, water=w, Q=600.0,
                       Tp=775.0, source="hotwall_mit", hot_wall=True)
        rho = np.array([G.mean_density(st, np.array([tt]))[0] for tt in t])
        axs[0].plot(t, rho * 1e3, color=EMPH, lw=1.8)
        axs[0].plot(g.time_min, g.density_g_per_cm3 * 1e3, "o", ms=7, color=DATA, mec="white")
        i3, i20 = np.argmin(abs(t - 3)), np.argmin(abs(t - 20))
        drop.append(rho[i3] / rho[i20])
        g3 = g.density_g_per_cm3.values[np.argmin(abs(g.time_min.values - 3))]
        g20 = g.density_g_per_cm3.values[np.argmin(abs(g.time_min.values - 20))]
        drop.append(-float(g3 / g20))
    dm = [v for v in drop if v > 0]
    dd = [-v for v in drop if v < 0]
    axs[0].text(0.97, 0.75, f"from 3 to 20 min: truth {min(dm):.1f}x lighter\nLi 2016 {min(dd):.1f}x to {max(dd):.1f}x "
                f"(15 to 450 ppm water)", transform=axs[0].transAxes, ha="right", color=GRAY, fontsize=11)
    axs[0].set_xlabel("growth time (min)")
    axs[0].set_ylabel("mean forest density (mg/cm³)")
    axs[0].set_title("density: Li 2016 (dots) against the truth (lines)", color=GRAY, fontsize=12)
    axs[0].set_xlim(left=0)
    axs[0].set_ylim(bottom=0)
    # alignment against depth: Bedewy 2009 Fig. 2c (self-terminated) and Meshot 2008 Fig. 5
    hz = C.rd("growth__bedewy2009_fig2c_hermans_vs_depth.csv")
    g = hz[hz.curve == "self-termination"]
    st = lit_state(cal, 1, Ts=825.0, Fe=1.0, Al=10.0, xc=120 / 610, xh=310 / 610, xhe=180 / 610, water=20.0, Q=610.0,
                   Tp=1040.0, t_res=0.08, source="sabretube")
    s1 = {k: (v[0] if np.ndim(v) else v) for k, v in st.items()}
    pf = G.profile(P, s1, s1["t_c"], n=200)
    Htot = pf["depth_um"][0]
    axs[1].plot(pf["depth_um"] / Htot, pf["hermans"], color=EMPH, lw=2.4)
    axs[1].plot(g.z_mm * 1e3 / Htot, g.hermans_H, "o", ms=7, color=DATA, mec="white")
    h5 = C.rd("growth__meshot2008_fig5_hermans_vs_height.csv")
    st5 = lit_state(cal, 1, Ts=825.0, Fe=1.0, Al=10.0, xc=0.197, xh=0.508, xhe=0.295, water=20.0, Q=610.0, Tp=1010.0,
                    t_res=0.08, source="sabretube")
    s5 = {k: (v[0] if np.ndim(v) else v) for k, v in st5.items()}
    pf5 = G.profile(P, s5, s5["t_c"], n=200)
    H5 = pf5["depth_um"][0]
    axs[1].plot(pf5["depth_um"] / H5, pf5["hermans"], color=EMPH, lw=1.6, ls="--")
    axs[1].plot(1 - h5.distance_above_substrate_mm * 1e3 / H5, h5.hermans_orientation, "s", ms=6, color=DATA,
                mec="white", alpha=0.8)
    axs[1].text(0.97, 0.80, "Bedewy 2009 (dots, solid line)\nMeshot 2008 (squares, dashed)", ha="right",
                transform=axs[1].transAxes, color=GRAY, fontsize=11)
    axs[1].set_xlabel("depth below the forest top / forest height")
    axs[1].set_ylabel("Hermans orientation parameter")
    axs[1].set_title("alignment: crust on top, best in the middle, fading below", color=GRAY, fontsize=12)
    axs[1].set_xlim(0, 1)
    axs[1].set_ylim(0, 0.9)
    return finish(fig, f"As tubes stop, the truth's forests lighten {min(dm):.1f}x from 3 to 20 min; Li 2016's "
                       f"lightened {min(dd):.1f}x to {max(dd):.1f}x", TAG_LIT, "fig_truth_density_alignment.png")


# ------------------------------------------------------------------ 4. mechanics: axial modulus against density
def fig_mechanics():
    import pandas as pd
    Pm = M.load_params()
    pts = pd.read_csv(OUT / "calibration_mech_points.csv")
    e = pts[pts.observable == "E_z"]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    rho = np.logspace(-2.3, -0.4, 100)
    labs = []
    for S, ls, lab in ((0.3, ":", "S 0.3"), (0.45, "-", "S 0.45"), (0.75, "--", "S 0.75")):
        E = M.axial_modulus(Pm, rho, np.full_like(rho, S), np.full_like(rho, 9.0))
        axs[0].plot(rho, E, color=EMPH, lw=2.2, ls=ls)
        labs.append((rho[-1], E[-1], f"Hermans {S}", EMPH))
    axs[0].plot(e.rho, e.value, "o", ms=8, color=DATA, mec="white")
    axs[0].set_xscale("log")
    axs[0].set_yscale("log")
    axs[0].set_xlabel("forest density (g/cm³)")
    axs[0].set_ylabel("axial modulus (MPa)")
    axs[0].set_title(f"modulus ∝ density^{Pm['n_E']:.2f}, softened by waviness", color=GRAY, fontsize=12)
    axs[0].set_xlim(4e-3, 0.8)
    axs[0].set_ylim(0.5, 2e3)
    spread(axs[0], labs, gap=0.07, log=True)
    ratio = e.model / e.value
    fac = max(1 / ratio.min(), ratio.max())
    axs[0].text(0.03, 0.92, f"{len(e)} published points at diameter 8 to 90 nm", transform=axs[0].transAxes,
                color=GRAY, fontsize=11)
    r = pts[pts.observable == "recovery"]
    axs[1].plot([0, 1], [0, 1], color=LIGHT, lw=1.2)
    axs[1].plot(r.value, r.model, "o", ms=9, color=DATA, mec="white")
    axs[1].text(0.97, 0.05, "run 6's classes S, L, M, D and Abadi 2012\n(7 to 60 nm tubes, 13 to 84 % strain)",
                transform=axs[1].transAxes, ha="right", color=GRAY, fontsize=10)
    axs[1].set_xlabel("measured recovery")
    axs[1].set_ylabel("truth's recovery")
    axs[1].set_xlim(0, 1)
    axs[1].set_ylim(0, 1)
    axs[1].set_aspect("equal")
    axs[1].set_title("recovery at each point's diameter and strain", color=GRAY, fontsize=12)
    axs[1].text(0.03, 0.62, "Abadi 2012: 0.13 and 0.55 at\nthe same diameter and strain", color=GRAY, fontsize=10,
                transform=axs[1].transAxes)
    return finish(fig, f"The property truth matches published moduli from {e.value.min():.1f} to {e.value.max():.0f} MPa "
                       f"within a factor of {fac:.1f}", TAG_LIT, "fig_truth_mechanics.png",
                  adjust=dict(left=0.07, right=0.97, bottom=0.17, top=0.86, wspace=0.42))


# ------------------------------------------------------------------ 5. the cell: slices through the true optimum
def fig_cell_slices():
    from twin import oracle as O
    d = O.load()
    xs = np.array([d["seeds"]["0"]["H"]["x_star"][n] for n in G.NAMES])
    fig, axs = plt.subplots(2, 5, figsize=(16, 6.6), sharey=True)
    seeds = [s for s in sorted(d["seeds"], key=int)][:16]
    truths = {s: T.Truth(int(s)) for s in seeds}
    for i, ax in enumerate(axs.flat):
        name, lab, unit, lo, hi, sc = G.DIMS[i]
        u = np.linspace(0, 1, 60)
        X = np.repeat(xs[None, :], len(u), 0)
        X[:, i] = G.from_unit(np.c_[[np.full(len(u), 0.5)] * i + [u] + [np.full(len(u), 0.5)] * (G.D - i - 1)].T)[:, i]
        for s in seeds[1:]:
            ax.plot(X[:, i], truths[s].expected_batch(X)["H"] / 1e3, color=LIGHT, lw=0.8)
        H0 = truths["0"].expected_batch(X)["H"] / 1e3
        ax.plot(X[:, i], H0, color=EMPH, lw=2.2)
        ax.plot([xs[i]], [d["seeds"]["0"]["H"]["max"] / 1e3], "*", ms=13, color=DATA, mec="white")
        if sc == "log":
            ax.set_xscale("log")
            ticks = LOG_TICKS[name]
            ax.set_xticks(ticks)
            ax.set_xticklabels([f"{t:g}" for t in ticks])
            ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel(LABELS.get(name, name), fontsize=12)
        ax.tick_params(labelsize=10)
    for ax in axs[:, 0]:
        ax.set_ylabel("height (mm)")
    Hm = d["seeds"]["0"]["H"]["max"] / 1e3
    return finish(fig, f"Through the true optimum ({Hm:.1f} mm), height climbs with temperature, ethylene and flow "
                       "to the box edge", "SIMULATED (the twin's truth in the cell; star = oracle optimum of seed 0; "
                       "gray = seeds 1 to 15 through the same recipe)", "fig_truth_cell_slices.png",
                  adjust=dict(left=0.06, right=0.98, bottom=0.12, top=0.88, wspace=0.12, hspace=0.45))


# ------------------------------------------------------------------ 6. noise: per output and fidelity
def fig_noise():
    n = dict(NZ.NOISE, **T.calibrated_noise())
    H = np.logspace(0.5, 4, 200)
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    s_cam = NZ.camera_sigma(H, n) + n["cam_edge"] * H
    s_opt = np.sqrt(n["opt_um"] ** 2 + (n["opt_rel"] * H) ** 2)
    run = math.sqrt(n["run_lv"] ** 2 + n["run_lt"] ** 2)
    axs[0].plot(H, s_cam / H * 100, color=EMPH, lw=2.4)
    end_label(axs[0], H[-1], s_cam[-1] / H[-1] * 100, "in-situ camera", EMPH)
    axs[0].plot(H, s_opt / H * 100, color=GRAY, lw=2.0)
    end_label(axs[0], H[-1], s_opt[-1] / H[-1] * 100, "final optical", GRAY)
    axs[0].axhline(15.0, color=DATA, lw=1.2, ls="--")
    axs[0].text(4, 16.0, "run-to-run scatter of the forest itself, 15 % (Oliver 2013)", color=DATA, fontsize=11)
    axs[0].set_xscale("log")
    axs[0].set_xlabel("forest height (µm)")
    axs[0].set_ylabel("1 sigma of one reading (% of height)")
    axs[0].set_ylim(0, 40)
    axs[0].set_xlim(3, 4e4)
    axs[0].set_title("height: the camera is cheap and noisier", color=GRAY, fontsize=12)
    E_col = 10.0
    labs = []
    for a_mm, ls in ((0.25, "-"), (1.0, "--")):
        Pm = M.load_params()
        Ecol, phi = M.punch_modulus(Pm, np.full_like(H, E_col), H, a_mm, shear_fraction=True)
        sE = NZ.modulus_rel_sigma(Ecol, H, a_mm, phi, n)
        Hm = H >= T.MIN_INDENT_UM
        axs[1].plot(H[Hm], sE[Hm] * 100, color=EMPH, lw=2.2, ls=ls)
        labs.append((H[Hm][-1], sE[Hm][-1] * 100, f"punch {2 * a_mm:g} mm", EMPH))
    axs[1].axvline(T.MIN_INDENT_UM, color=GRAY, lw=1.0, ls=":")
    axs[1].text(T.MIN_INDENT_UM * 1.1, 52, "20 µm: shortest\nforest tested", color=GRAY, fontsize=10)
    axs[1].set_xscale("log")
    axs[1].set_xlabel("forest height (µm)")
    axs[1].set_ylabel("1 sigma of the modulus (%)")
    axs[1].set_ylim(0, 60)
    axs[1].set_xlim(3, 4e4)
    spread(axs[1], labs, gap=0.07)
    axs[1].set_title(f"modulus (10 MPa forest): short or tall forests read worse", color=GRAY, fontsize=12)
    cv = T.calibrated_noise and json.loads(T.NOISE_FILE.read_text())["achieved"]["cv_H"]
    return finish(fig, f"Readings are noisiest on short forests; growth itself scatters {cv * 100:.0f} % run to run",
                  "SIMULATED (the twin's noise model; sources in twin/noise.py)", "fig_truth_noise.png")


def main():
    style()
    OUT.mkdir(parents=True, exist_ok=True)
    cal = calibrated()
    rows, p1 = fig_meshot2009(cal)
    print(p1, [(a, round(b, 2), round(c, 2), round(dd)) for a, b, c, dd in rows])
    print(fig_kinetics(cal))
    print(fig_density_alignment(cal))
    print(fig_mechanics())
    print(fig_noise())
    print(fig_cell_slices())


if __name__ == "__main__":
    main()
