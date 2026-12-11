"""Figures and the animation (all labeled "simulation").

1. figures/indent_lu2012.png: blind check, mean punch pressure against d / 2a with Lu 2012's plateau band.
2. figures/indent_fields.png: plastic compaction and axial stress under the punch at three depths
   (class L, Lu's 100 um punch on a 215 um forest; deformed mesh, mirrored about the axis).
3. figures/pillar_folds.png and build/animation/forest_mechanics.mp4: fold-by-fold collapse of a soft
   pillar (class S, 30 folds) with its stress-strain trace, then the indentation field.
Run from simulation/forest-mechanics: python cases/visuals.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cases"))
import calibrate as CAL  # noqa: E402
from common import class_params, rel_density_fn  # noqa: E402
from forestfe import chain1d as C1  # noqa: E402
from forestfe import explicit as X  # noqa: E402
from forestfe import mesh as M  # noqa: E402

FIG = ROOT / "figures"
ANI = ROOT / "build" / "animation"      # not committed (gitignored); the video is on YouTube
ANI.mkdir(parents=True, exist_ok=True)
H, A = 215e-6, 50e-6


def lu_figure():
    d = json.loads((ROOT / "out" / "indentation" / "lu2012.json").read_text())
    data = np.loadtxt(ROOT / "out" / "indentation" / "lu2012_curves.csv", delimiter=",", skiprows=1)
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.axhspan(0.50, 0.60, color="0.85", label="Lu 2012 indentation plateau 0.50-0.60 MPa (published)")
    ax.axhline(0.48, color="0.4", ls=":", lw=1, label="Lu 2012 uniaxial peak 0.48 MPa (calibration target)")
    styles = {"G x1": ("#C44E52", "-"), "G x0.3": ("#4C72B0", "-"), "G x3": ("#55A868", "-"),
              "G x1, mesh h/2": ("#C44E52", "--"), "G x1, 2x loading time": ("#C44E52", ":"),
              "G x1, wider domain (10a)": ("#C44E52", "-."), "G x3, mesh h/2": ("#55A868", "--")}
    for i in range(0, data.shape[1], 2):
        lab = d["cases"][i // 2]["case"]
        x, y = data[:, i], data[:, i + 1]
        ok = np.isfinite(x)
        col, ls = styles.get(lab, ("k", "-"))
        end = "" if d["cases"][i // 2]["stable_to_full_depth"] else " (stops: rim shear)"
        ax.plot(x[ok], y[ok], color=col, ls=ls, lw=1.4, label=f"model, {lab}{end}")
    ax.set_xlabel("punch depth / punch diameter, d / 2a")
    ax.set_ylabel("mean pressure under the punch (MPa)")
    ax.set_xlim(0, 0.31)
    ax.set_ylim(0, 0.8)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=6.5, loc="lower right")
    ax.set_title("Blind check: class L (fitted to Lu 2012 compression only) indented with Lu's 100 um flat punch\n"
                 "(simulation, axisymmetric explicit FE, 215 um forest)", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "indent_lu2012.png", dpi=150)
    plt.close(fig)


def run_indent_snaps(n_snaps=90):
    p, ratio = class_params("L")
    m = M.forest_mesh(6 * A, H, A, 5e-6, growth=1.2)
    rel = rel_density_fn(H, ratio)
    c = np.sqrt((p.EA_z + p.EB_z) / p.rho_ref)
    dmax = 0.3 * 2 * A
    T = 400 * H / c
    import dataclasses
    p = dataclasses.replace(p, eta=0.02 * p.g_s[0] / (dmax / H / T))
    res = X.run(m, p, lambda s: dmax * s, X.Indenter("flat", a=A), rho_of_z=lambda z: p.rho_ref * rel(z),
                n_out=300, T_total=T, snap_every=n_snaps)
    return m, res


def polys(m, u, scale=1.0, mirror=False):
    x = m.x + scale * u.reshape(-1, 2)
    P = x[m.conn] * 1e6
    if mirror:
        P = P.copy()
        P[:, :, 0] *= -1
    return P


def draw_indent(ax, m, snap, field="ev", vmax=None, show_punch=True):
    vals = snap[field] if field != "szz" else -snap["szz"] / 1e6
    for mir in (False, True):
        pc = PolyCollection(polys(m, snap["u"], mirror=mir), array=vals, cmap="viridis" if field == "ev" else "magma",
                            edgecolors="none", clim=(0, vmax))
        ax.add_collection(pc)
    if show_punch:
        top = H * 1e6 - snap["delta"] * 1e6
        ax.fill_between([-A * 1e6, A * 1e6], top, top + 25, color="0.6", alpha=0.45, lw=0)   # punch, translucent
        ax.plot([-A * 1e6, A * 1e6], [top, top], color="0.3", lw=1)
    ax.set_xlim(-160, 160)
    ax.set_ylim(0, 245)
    ax.set_aspect("equal")
    return pc


def fields_figure(m, res):
    snaps = res.snaps
    pick = [snaps[int(len(snaps) * f) - 1] for f in (0.25, 0.6, 1.0)]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.2))
    for j, s in enumerate(pick):
        pc = draw_indent(axes[0, j], m, s, "ev", vmax=0.6)
        axes[0, j].set_title(f"d / 2a = {s['delta'] / (2 * A):.2f}: plastic compaction", fontsize=8.5)
        pc2 = draw_indent(axes[1, j], m, s, "szz", vmax=1.0)
        axes[1, j].set_title("axial compressive stress (MPa)", fontsize=8.5)
    for ax in axes.ravel():
        ax.set_xlabel("r (um)", fontsize=8)
        ax.set_ylabel("z (um)", fontsize=8)
        ax.tick_params(labelsize=7)
    fig.colorbar(pc, ax=axes[0, :], shrink=0.8, label="compaction (log strain)")
    fig.colorbar(pc2, ax=axes[1, :], shrink=0.8, label="MPa")
    fig.suptitle("Class L forest under Lu's 100 um flat punch: collapse starts under the punch face and spreads down "
                 "(simulation; punch drawn translucent)", fontsize=9)
    fig.savefig(FIG / "indent_fields.png", dpi=150)
    plt.close(fig)


def pillar_run(n_snaps=240):
    p, ratio = class_params("S")
    c = CAL.CLASSES["S"]
    return C1.run(p, 1e-3, 30, CAL.cycle_path(c["eps_max"]), ratio=ratio, transits=4000, n_snaps=n_snaps)


def pillar_frame(ax_p, ax_c, r, k, H_draw=60.0):
    """Pillar of 30 folds (height scaled to a 60 um Hutchens pillar) and the stress-strain trace."""
    ax_p.clear()
    e = r["snap_strain"][k]          # log strain per fold (negative in compression)
    em = r["snap_emax"][k]
    h0 = H_draw / len(e)
    hs = h0 * np.exp(e)
    z = np.concatenate([[0], np.cumsum(hs)])
    w0 = 25.0
    cmap = plt.get_cmap("viridis")
    for i in range(len(e)):
        bulge = 1.0 + 0.6 * min(max(em[i], 0) / 0.6, 1.0)      # drawn bulge of a collapsed fold (illustration)
        ax_p.add_patch(plt.Rectangle((-w0 * bulge / 2, z[i]), w0 * bulge, hs[i], color=cmap(min(max(em[i], 0) / 1.0, 1.0)),
                                     ec="white", lw=0.3))
    top = z[-1]
    ax_p.fill_between([-30, 30], top, top + 6, color="0.6", alpha=0.45, lw=0)
    ax_p.set_xlim(-35, 35)
    ax_p.set_ylim(-2, H_draw + 10)
    ax_p.set_aspect("equal")
    ax_p.set_xlabel("um (folds drawn wider once collapsed)", fontsize=7)
    ax_p.set_title("class S pillar: 30 folds, density lowest at the base", fontsize=8)
    ax_c.clear()
    d, F = r["snap_t"][:k + 1, 0], r["snap_t"][:k + 1, 1]
    ax_c.plot(r["strain"], r["stress"] / 1e6, color="0.8", lw=1)
    ax_c.plot(d / 1e-3, F / 1e6, color="#4C72B0", lw=1.6)
    ax_c.plot([d[-1] / 1e-3], [F[-1] / 1e6], "o", color="#C44E52")
    ax_c.set_xlabel("nominal strain")
    ax_c.set_ylabel("nominal stress (MPa)")
    ax_c.set_xlim(0, 0.9)
    ax_c.set_ylim(0, 2.4)
    ax_c.grid(alpha=0.3)
    ax_c.set_title("published: peak 0.2 MPa, plateau 0.1-0.4 MPa, 5 % recovery (Hutchens 2011)", fontsize=8)


def pillar_figure(r):
    fig, axes = plt.subplots(1, 6, figsize=(14, 3.6))
    eps = r["snap_t"][:, 0] / 1e-3
    kmax = int(np.argmax(eps))
    ks = [int(np.argmin(np.abs(eps[:kmax + 1] - e))) for e in (0.1, 0.25, 0.4, 0.55, 0.84)] + [len(eps) - 1]
    for ax, k in zip(axes, ks):
        dummy = plt.figure()
        ax_c = dummy.add_subplot(111)
        pillar_frame(ax, ax_c, r, k)
        plt.close(dummy)
        ax.set_title(f"strain {r['snap_t'][k, 0] / 1e-3:.2f}", fontsize=8)
    fig.suptitle("Class S pillar: a front of collapsed folds moves up from the low-density base, then the whole pillar densifies; "
                 "5 % recovery after unloading (simulation; color = plastic compaction)", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "pillar_folds.png", dpi=150)
    plt.close(fig)


def animation(r, m, res):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    writer = FFMpegWriter(fps=24, metadata={"title": "Forest mechanics (simulation)"}, codec="libx264",
                          extra_args=["-pix_fmt", "yuv420p"])
    out = ANI / "forest_mechanics.mp4"
    with writer.saving(fig, str(out), dpi=100):
        # title card
        for _ in range(48):
            fig.clf()
            fig.text(0.5, 0.6, "CNT forest mechanics: homogenized FE model (simulation)", ha="center", fontsize=20)
            fig.text(0.5, 0.48, "1. A soft forest pillar (class S, fitted to Hutchens 2011) compressed to 84 % and unloaded\n"
                     "2. Blind check: class L under Lu 2012's 100 um flat punch",
                     ha="center", fontsize=13, color="0.3")
            fig.text(0.5, 0.3, "Autonomous CNT growth instrument, simulation wave run 6", ha="center", fontsize=11, color="0.5")
            writer.grab_frame()
        n = len(r["snap_t"])
        for k in range(n):
            fig.clf()
            ax_p = fig.add_axes([0.05, 0.1, 0.35, 0.8])
            ax_c = fig.add_axes([0.5, 0.15, 0.45, 0.7])
            pillar_frame(ax_p, ax_c, r, k)
            fig.text(0.5, 0.95, "Collapsed folds spread from the low-density base upward (simulation)", ha="center", fontsize=13)
            writer.grab_frame()
        for k in range(len(res.snaps)):
            s = res.snaps[k]
            fig.clf()
            ax = fig.add_axes([0.04, 0.1, 0.5, 0.8])
            pc = draw_indent(ax, m, s, "ev", vmax=0.6)
            ax.set_xlabel("r (um)")
            ax.set_ylabel("z (um)")
            cb = fig.colorbar(pc, ax=ax, shrink=0.7)
            cb.set_label("plastic compaction")
            ax2 = fig.add_axes([0.62, 0.15, 0.34, 0.7])
            dd = np.array([q["delta"] for q in res.snaps[:k + 1]]) / (2 * A)
            pp = np.array([q["F"] for q in res.snaps[:k + 1]]) / (np.pi * A ** 2) / 1e6
            ax2.axhspan(0.50, 0.60, color="0.85", label="Lu 2012 plateau (published)")
            ax2.plot(dd, pp, color="#C44E52", lw=1.8, label="model (blind)")
            ax2.set_xlim(0, 0.31)
            ax2.set_ylim(0, 0.8)
            ax2.set_xlabel("d / 2a")
            ax2.set_ylabel("mean pressure (MPa)")
            ax2.grid(alpha=0.3)
            ax2.legend(fontsize=9, loc="lower right")
            fig.text(0.5, 0.95, "Blind check: 100 um flat punch on a 215 um forest (axisymmetric; simulation)", ha="center",
                     fontsize=13)
            writer.grab_frame()
        for _ in range(36):
            writer.grab_frame()
    plt.close(fig)
    return out


def main():
    lu_figure()
    m, res = run_indent_snaps()
    fields_figure(m, res)
    r = pillar_run()
    pillar_figure(r)
    out = animation(r, m, res)
    print("wrote", out, out.stat().st_size)


if __name__ == "__main__":
    main()
