#!/usr/bin/env python3
"""Animation of carbon infiltration (labeled "Simulation" on every frame).

Part 1: the instrument's cold-wall cell at 900 C, 300 um BYU forest, REQ-312 Ar + C2H4 recipe,
three cases (BYU-like hot-wall furnace, cold-wall with the preheater on, cold-wall with it off):
the forest's local density as it fills, and the mass the in-situ balance would record.
Part 2: BYU's 200 um carbon-infiltrated beams (calibrate_byu.py) at 850, 900 and 950 C: the
beam cross-section as it fills and caps, with the measured mean densities (Sypherd 2019 /
Snow 2020).
Part 3: how the forest's gas diffusivity changes the fill (diffusivity_check.py): tortuosity 0.54
(straight parallel fibers; what Song 2011's Si profile needs), 1 (central) and 4.4 (Kane 2018's TMA
diffusivity), cold-wall cell at 900 C with the preheater off and on.

    python animate.py [--out out] [--fps 12]

Writes out/infiltration_animation.mp4 (1920 x 1080, H.264). Needs imageio-ffmpeg (static ffmpeg).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

import calibrate_byu as cb
import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
CASES = ["hot-wall furnace (BYU-like)", "cold-wall, preheater on", "cold-wall, preheater off"]
PAL = {"hot-wall furnace (BYU-like)": "#257de0", "cold-wall, preheater on": "#f47230", "cold-wall, preheater off": "#00b894"}
STY = {"hot-wall furnace (BYU-like)": "-", "cold-wall, preheater on": "--", "cold-wall, preheater off": "-."}
RHO_MAX = 1800.0


def part1_data(T_C=900.0, H=300e-6, t_end=30 * 60.0):
    f = P.forest(H=H)
    out = {}
    for name in CASES:
        p = rc.scenario_process(name, T_C)
        res = cm.simulate(f, p, rc.numerics(t_end=t_end, N=100, n_out=181))
        sm = cm.summarize(f, p, res)
        out[name] = (res, sm)
    return f, out


TAUS = (0.54, 1.0, 4.4)
TAU_PAL = {0.54: "#257de0", 1.0: "#f47230", 4.4: "#00b894"}


def part3_data(T_C=900.0, H=300e-6, t_end=30 * 60.0):
    out = {}
    for tau in TAUS:
        f = P.forest(H=H, tau=tau)
        for name in ("cold-wall, preheater off", "cold-wall, preheater on"):
            p = rc.scenario_process(name, T_C)
            res = cm.simulate(f, p, rc.numerics(t_end=t_end, N=100, n_out=181))
            out[(tau, name)] = (res, cm.summarize(f, p, res))
    return P.forest(H=H), out


def part2_data(cal: dict, temps=(850.0, 900.0, 950.0), t_end_min=70):
    fit = cal["fit"]
    out = {}
    for T in temps:
        _, (m, t, R, rho_mean) = cb.beam_density(T, [t_end_min], fit["k900_m_s"], fit["Ea_kJ_mol"] * 1e3, fit["eps_p_fixed"],
                                                 Nx=24, Nz=36, xM900=fit["xM900"], EM=fit["EM_kJ_mol"] * 1e3,
                                                 gamma=fit["gamma_M_fixed"], return_model=True)
        rho = np.array([m.density(Rk) for Rk in R])                   # (nt, Nz, Nx)
        out[T] = {"t": t, "rho": rho, "rho_mean": rho_mean, "xf": m.xf, "zf": m.zf}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--fps", type=int, default=10)
    a = ap.parse_args()
    import imageio_ffmpeg
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FFMpegWriter
    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    plt.rcParams.update({"font.size": 15, "axes.spines.top": False, "axes.spines.right": False})

    f, d1 = part1_data()
    cal = json.loads((HERE / "out" / "calibrate_byu.json").read_text())
    d2 = part2_data(cal)
    f3, d3 = part3_data()
    meas = {}
    for r in cal["fit_table"]:
        meas.setdefault(r["T_C"], []).append((r["t_min"], r["rho_measured"]))

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    writer = FFMpegWriter(fps=a.fps, codec="libx264", bitrate=-1,
                          extra_args=["-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium"])
    path = a.out / "infiltration_animation.mp4"
    cmap = plt.get_cmap("Blues")

    def title_card(lines, n):
        for _ in range(n):
            fig.clf()
            fig.text(0.5, 0.62, lines[0], ha="center", va="center", fontsize=34, weight="bold")
            for i, ln in enumerate(lines[1:]):
                fig.text(0.5, 0.50 - 0.06 * i, ln, ha="center", va="center", fontsize=21)
            fig.text(0.98, 0.03, "Simulation", ha="right", fontsize=16, color="0.35")
            writer.grab_frame()

    with writer.saving(fig, str(path), dpi=100):
        title_card(["Carbon infiltration of a CNT forest (simulation)",
                    "Part 1: the instrument's cold-wall cell, 900 C, 300 um BYU forest, C2H4 in Ar (REQ-312)",
                    "BYU-like hot-wall furnace vs cold-wall cell with the gas preheater on and off",
                    "Color: local density. Right: the mass the in-situ balance records (1 cm2 chip)"], 3 * a.fps)
        # ---------------- part 1 ----------------
        res0 = d1[CASES[0]][0]
        nt = len(res0.t)
        for k in range(nt):
            fig.clf()
            gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 0.12, 0.55, 3.2], left=0.05, right=0.97, top=0.82, bottom=0.12, wspace=0.35)
            for i, name in enumerate(CASES):
                res, sm = d1[name]
                ax = fig.add_subplot(gs[0, i])
                zf = np.concatenate([[0.0], np.cumsum(res.w)]) * 1e6
                img = np.tile(res.rho[k][:, None], (1, 2))
                ax.pcolormesh([0, 0.5, 1], zf, img, cmap=cmap, vmin=0, vmax=RHO_MAX, shading="flat")
                ax.set_xticks([])
                ax.set_ylim(0, f.H * 1e6)
                if i == 0:
                    ax.set_ylabel("height above substrate (um)")
                else:
                    ax.set_yticklabels([])
                ax.set_title(name.replace(", ", ",\n").replace(" (", "\n("), fontsize=14)
                sealed = np.isfinite(res.t_seal) and res.t[k] >= res.t_seal
                txt = f"mean {np.sum(res.rho[k] * res.w) / f.H:.0f} kg/m3"
                if sealed:
                    txt += f"\ntop sealed at {res.t_seal / 60:.1f} min\nfill {sm['fill_fraction_at_seal']:.2f}"
                ax.text(0.5, -0.04, txt, transform=ax.transAxes, ha="center", va="top", fontsize=13)
            cax = fig.add_subplot(gs[0, 3])
            fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, RHO_MAX)), cax=cax, label="local density (kg/m3)")
            ax = fig.add_subplot(gs[0, 5])
            for name in CASES:
                res, sm = d1[name]
                mg = res.m_area * 1e-4 * 1e6
                ax.plot(res.t[: k + 1] / 60, mg[: k + 1], color=PAL[name], ls=STY[name], lw=3, label=name)
                ax.plot(res.t[k] / 60, mg[k], "o", color=PAL[name], ms=9)
                if np.isfinite(res.t_seal) and res.t[k] >= res.t_seal:
                    ax.axvline(res.t_seal / 60, color=PAL[name], lw=1.2, ls=":")
            ax.set_xlim(0, res0.t[-1] / 60)
            ax.set_ylim(0, 1.08 * max(d1[n][0].m_area.max() for n in CASES) * 1e-4 * 1e6)
            ax.set_xlabel("time (min)")
            ax.set_ylabel("deposited mass on a 1 cm2 chip (mg)")
            ax.grid(color="0.9")
            ax.legend(loc="lower right", frameon=False, fontsize=14)
            ax.set_title("What the balance records (dotted line: top sealed)", fontsize=15)
            fig.suptitle(f"Simulation. Part 1: cold-wall cell vs hot-wall furnace, 900 C, 300 um forest     t = {res0.t[k] / 60:4.1f} min",
                         fontsize=19, x=0.05, ha="left")
            writer.grab_frame()
        for _ in range(2 * a.fps):
            writer.grab_frame()
        title_card(["Part 2: BYU's 200 um carbon-infiltrated beams (calibration)",
                    "Beam cross-section at 850, 900 and 950 C, H2 + C2H4 in BYU's hot-wall tube furnace",
                    "A precursor made in the hot zone caps the beam; hotter runs cap sooner at lower density",
                    "Points: measured mean density (Sypherd 2019, Snow 2020)"], 3 * a.fps)
        # ---------------- part 2 ----------------
        temps = list(d2)
        t2 = d2[temps[0]]["t"]
        for k in range(len(t2)):
            fig.clf()
            gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 0.1, 0.5, 2.6], left=0.05, right=0.97, top=0.82, bottom=0.1, wspace=0.3)
            for i, T in enumerate(temps):
                dd = d2[T]
                ax = fig.add_subplot(gs[0, i])
                xf = dd["xf"] * 1e6
                X = np.concatenate([-xf[::-1], xf[1:]])
                Z = dd["zf"] * 1e6
                field = dd["rho"][k]
                full = np.concatenate([field[:, ::-1], field], axis=1)
                ax.pcolormesh(X, Z, full, cmap=cmap, vmin=0, vmax=RHO_MAX, shading="flat")
                ax.set_aspect("equal")
                ax.set_xlabel("across the beam (um)")
                if i == 0:
                    ax.set_ylabel("height (um)")
                else:
                    ax.set_yticklabels([])
                ax.set_title(f"{T:.0f} C", fontsize=16)
                ax.text(0.5, -0.24, f"mean {dd['rho_mean'][k]:.0f} kg/m3", transform=ax.transAxes, ha="center", fontsize=13)
            cax = fig.add_subplot(gs[0, 3])
            fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, RHO_MAX)), cax=cax, label="local density (kg/m3)")
            ax = fig.add_subplot(gs[0, 5])
            cols = {850.0: "#257de0", 900.0: "#f47230", 950.0: "#00b894"}
            for T in temps:
                dd = d2[T]
                ax.plot(dd["t"][: k + 1] / 60, dd["rho_mean"][: k + 1], color=cols[T], lw=3, label=f"{T:.0f} C, model")
                pts = np.array([p for p in meas.get(T, []) if p[0] <= 70])
                if len(pts):
                    ax.plot(pts[:, 0], pts[:, 1], "o", color=cols[T], ms=10, mfc="white", mew=2, label=f"{T:.0f} C, measured")
            ax.set_xlim(0, 72)
            ax.set_ylim(0, 1500)
            ax.set_xlabel("infiltration time (min)")
            ax.set_ylabel("mean beam density (kg/m3)")
            ax.grid(color="0.9")
            ax.legend(loc="lower right", frameon=False, fontsize=13, ncol=2)
            ax.set_title("Mean density: model (line) and BYU measurements (points)", fontsize=14)
            fig.suptitle(f"Simulation. Part 2: BYU 200 um beams, calibrated model     t = {t2[k] / 60:4.0f} min", fontsize=19, x=0.05, ha="left")
            writer.grab_frame()
            writer.grab_frame()          # part 2 at half speed
        for _ in range(2 * a.fps):
            writer.grab_frame()
        title_card(["Part 3: how fast gas moves through the forest matters",
                    "BYU's own measurements disagree: Song 2011's Si profile needs tortuosity 0.1 to 0.9,",
                    "Kane 2018's TMA diffusivity implies 4.4 (2.5 to 18). Cold-wall cell, 900 C, 300 um forest",
                    "Tortuosity 0.54, 1 and 4.4, each with the gas preheater off and on"], 3 * a.fps)
        # ---------------- part 3 ----------------
        r3 = d3[(TAUS[0], "cold-wall, preheater off")][0]
        for k in range(len(r3.t)):
            fig.clf()
            gs = fig.add_gridspec(1, 11, width_ratios=[1, 1, 0.35, 1, 1, 0.35, 1, 1, 0.22, 1.6, 7.0], left=0.05, right=0.97,
                                  top=0.78, bottom=0.16, wspace=0.12)
            slots = [0, 1, 3, 4, 6, 7]
            i = 0
            for tau in TAUS:
                for name in ("cold-wall, preheater off", "cold-wall, preheater on"):
                    res, sm = d3[(tau, name)]
                    ax = fig.add_subplot(gs[0, slots[i]])
                    zf = np.concatenate([[0.0], np.cumsum(res.w)]) * 1e6
                    img = np.tile(res.rho[k][:, None], (1, 2))
                    ax.pcolormesh([0, 0.5, 1], zf, img, cmap=cmap, vmin=0, vmax=RHO_MAX, shading="flat")
                    ax.set_xticks([])
                    ax.set_ylim(0, f3.H * 1e6)
                    if i == 0:
                        ax.set_ylabel("height above substrate (um)")
                    else:
                        ax.set_yticklabels([])
                    ax.set_title("off" if "off" in name else "on", fontsize=13)
                    if "off" in name:
                        ax.text(1.0, 1.09, f"tortuosity {tau:g}", transform=ax.transAxes, ha="center", fontsize=14,
                                color=TAU_PAL[tau], weight="bold")
                    if np.isfinite(res.t_seal) and res.t[k] >= res.t_seal:
                        ax.text(0.5, -0.03, f"sealed\n{res.t_seal / 60:.1f} min\nfill {sm['fill_fraction_at_seal']:.2f}",
                                transform=ax.transAxes, ha="center", va="top", fontsize=11)
                    i += 1
            cax = fig.add_subplot(gs[0, 8])
            fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, RHO_MAX)), cax=cax, label="local density (kg/m3)")
            ax = fig.add_subplot(gs[0, 10])
            for tau in TAUS:
                for name, ls in (("cold-wall, preheater off", "-"), ("cold-wall, preheater on", "--")):
                    res, sm = d3[(tau, name)]
                    mg = res.m_area * 1e-4 * 1e6
                    ax.plot(res.t[: k + 1] / 60, mg[: k + 1], color=TAU_PAL[tau], ls=ls, lw=3,
                            label=f"tortuosity {tau:g}, preheater {'off' if 'off' in name else 'on'}")
                    ax.plot(res.t[k] / 60, mg[k], "o", color=TAU_PAL[tau], ms=8)
            ax.set_xlim(0, r3.t[-1] / 60)
            ax.set_ylim(0, 1.08 * max(v[0].m_area.max() for v in d3.values()) * 1e-4 * 1e6)
            ax.set_xlabel("time (min)")
            ax.set_ylabel("deposited mass on a 1 cm2 chip (mg)")
            ax.grid(color="0.9")
            ax.legend(loc="lower right", frameon=False, fontsize=12)
            ax.set_title("What the balance records (the record pins the tortuosity: balance_inference.py)", fontsize=13)
            fig.suptitle(f"Simulation. Part 3: forest diffusivity, cold-wall cell at 900 C, 300 um forest"
                         f"     t = {r3.t[k] / 60:4.1f} min", fontsize=17, x=0.05, ha="left")
            writer.grab_frame()
        for _ in range(3 * a.fps):
            writer.grab_frame()
    plt.close(fig)
    print(path, path.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
