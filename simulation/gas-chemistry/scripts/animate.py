"""Animation: gas temperature and species along the gas path as the preheat setting sweeps 500 to 1000 C.

Frames are computed with the folder's plug-flow model (CRECK C1-C3 HT, nominal wall bracket from the MTI
chart, Nu 3.66, BYU feed 700/500 sccm C2H4/H2 = 1,200 sccm at 0 C, 1 atm), one run per 10 C, and cached
in out/tracks/tracks_creck_1200.npz (figures.py reuses them). Then the video is rendered with
matplotlib and imageio-ffmpeg's static ffmpeg.

    python simulation/gas-chemistry/scripts/animate.py [--recompute] [--fps 8]
"""
from __future__ import annotations

import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TRK = ROOT / "out" / "tracks"
VID = ROOT / "out" / "animation"
FEED = {"C2H4": 700.0, "H2": 500.0}
SPECIES = ["C2H4", "H2", "C2H6", "CH4", "C2H2", "C4H6", "C3H6", "C4H4", "C6H6", "propyne", "C10H8"]
TPRE = [float(t) for t in range(500, 1001, 10)]


def _one(args):
    import mechanisms as M
    import pfr
    import species as S
    mech, tp, feed = args
    m = pfr.Model(M.yaml_path(mech))
    r = pfr.run_case(m, feed, sum(feed.values()), tp, 750.0, "nominal", nu=3.66, ds_mm=1.0, tau_sub_s=0.2)
    tr = r["track"]
    X = np.array([[S.value(m.gas, mech, x, k) for k in SPECIES] for x in tr["X"]])
    Xcat = np.array([S.value(m.gas, mech, r["X_cat"], k) for k in SPECIES])
    return tp, tr["s_mm"], tr["t_s"], tr["T_K"], tr["Tw_K"], X, Xcat


def compute(mech="creck", feed=FEED, tpres=TPRE, workers=4, tag="creck_1200"):
    TRK.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        res = sorted(ex.map(_one, [(mech, tp, feed) for tp in tpres]), key=lambda r: r[0])
    np.savez_compressed(TRK / f"tracks_{tag}.npz", tpre=np.array([r[0] for r in res]), s_mm=res[0][1],
                        t_s=np.array([r[2] for r in res]), T_K=np.array([r[3] for r in res]),
                        Tw_K=np.array([r[4] for r in res]), X=np.array([r[5] for r in res]),
                        X_cat=np.array([r[6] for r in res]), species=np.array(SPECIES), mech=mech,
                        feed=str(feed))
    print(f"tracks {tag}: {len(res)} runs in {time.time() - t0:.0f} s")


def render(tag="creck_1200", fps=8):
    import imageio_ffmpeg
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FFMpegWriter

    import geometry as G
    import style
    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    d = np.load(TRK / f"tracks_{tag}.npz")
    s, tpre, T, Tw, X = d["s_mm"], d["tpre"], d["T_K"] - 273.15, d["Tw_K"] - 273.15, d["X"]
    sp = list(d["species"])
    show = ["C2H6", "CH4", "C2H2", "C4H6", "C4H4", "C6H6", "C10H8"]
    style.apply()
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12.8, 7.2), dpi=100, sharex=True,
                                 gridspec_kw={"height_ratios": [1, 1.35], "hspace": 0.08})
    fig.subplots_adjust(left=0.08, right=0.86, top=0.88, bottom=0.09)
    zones = [(G.S_CAP_IN, G.S_CAP_OUT, "furnace (end caps)", style.GRID), (G.S_HEAT0, G.S_HEAT1, "heated zone 200 mm", "#dbe9fb")]
    for ax in (a1, a2):
        for z0, z1, _, col in zones:
            ax.axvspan(z0, z1, color=col, lw=0, zorder=0)
        ax.axvline(G.S_SEAL, color=style.AXIS, lw=1, ls=":", zorder=1)
    a1.text(0.5 * (G.S_HEAT0 + G.S_HEAT1), 1040, "heated zone", ha="center", va="bottom", color=style.INK2, fontsize=10)
    a1.text(G.S_CAP_IN + 4, 1040, "furnace", ha="left", va="bottom", color=style.INK2, fontsize=10)
    a1.text(G.S_SEAL + 4, 1040, "O-ring seal", ha="left", va="bottom", color=style.INK2, fontsize=10)
    a1.text(G.S_OUT - 4, 1040, "cell", ha="right", va="bottom", color=style.INK2, fontsize=10)
    (lw,) = a1.plot([], [], color=style.INK2, lw=1.5, ls="--")
    (lg,) = a1.plot([], [], color=style.C[0], lw=2)
    a1.text(1.01, 0.62, "wall", transform=a1.transAxes, color=style.INK2, fontsize=10, va="center")
    a1.text(1.01, 0.45, "gas (mixing cup)", transform=a1.transAxes, color=style.INK, fontsize=10, va="center")
    a1.set_ylim(0, 1100)
    a1.set_ylabel("temperature (C)")
    lines = {}
    for i, k in enumerate(show):
        (lines[k],) = a2.plot([], [], color=style.C[i], lw=2)
    lab = {k: a2.text(1.01, 0.5, style.LABEL.get(k, k), transform=a2.get_yaxis_transform(), color=style.INK, fontsize=10, va="center")
           for k in show}
    a2.set_yscale("log")
    a2.set_ylim(1e-7, 1)
    a2.set_xlim(0, G.S_OUT)
    a2.set_xlabel("distance along the gas path from the tube inlet (mm)")
    a2.set_ylabel("mole fraction")
    title = fig.suptitle("", x=0.08, ha="left", fontsize=14, color=style.INK)
    fig.text(0.08, 0.905, "Simulation (not validated on this instrument): CRECK C1-C3 HT plug flow, BYU feed 700/500 sccm C2H4/H2, 1 atm, "
             "MTI chart wall profile (nominal)", fontsize=10, color=style.INK2, ha="left")
    style.stamp(fig)
    holds = {600.0: 6, 700.0: 6, 750.0: 12, 800.0: 8, 900.0: 8, 1000.0: 12}
    order = []
    for i, tp in enumerate(tpre):
        order += [i] * (1 + holds.get(float(tp), 0))
    writer = FFMpegWriter(fps=fps, bitrate=2400, codec="libx264", extra_args=["-pix_fmt", "yuv420p"])
    VID.mkdir(parents=True, exist_ok=True)
    out = VID / f"preheat_sweep_{tag}.mp4"
    with writer.saving(fig, str(out), dpi=100):
        for i in order:
            lw.set_data(s, Tw[i])
            lg.set_data(s, T[i])
            for k in show:
                y = np.clip(X[i][:, sp.index(k)], 1e-12, None)
                lines[k].set_data(s, y)
                lab[k].set_y(max(min(y[-1], 0.7), 1.3e-7))
            _declutter(lab, show)
            title.set_text(f"Preheat setting {tpre[i]:.0f} C: what the feed becomes on its way to the substrate")
            writer.grab_frame()
    # poster frame at 750 C
    i = int(np.argmin(np.abs(tpre - 750.0)))
    lw.set_data(s, Tw[i]); lg.set_data(s, T[i])
    for k in show:
        y = np.clip(X[i][:, sp.index(k)], 1e-12, None)
        lines[k].set_data(s, y)
        lab[k].set_y(max(min(y[-1], 0.7), 1.3e-7))
    _declutter(lab, show)
    title.set_text(f"Preheat setting {tpre[i]:.0f} C: what the feed becomes on its way to the substrate")
    fig.savefig(VID / f"preheat_sweep_{tag}_poster.png", dpi=100)
    print("wrote", out, out.stat().st_size, "bytes,", len(order), "frames")


def _declutter(lab, keys, min_gap=0.34):
    """Keep the right-edge labels at least min_gap decades apart (log axis)."""
    ys = sorted(((np.log10(lab[k].get_position()[1]), k) for k in keys))
    placed = []
    for y, k in ys:
        if placed and y - placed[-1] < min_gap:
            y = placed[-1] + min_gap
        placed.append(y)
        lab[k].set_y(10 ** y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recompute", action="store_true")
    ap.add_argument("--fps", type=int, default=8)
    a = ap.parse_args()
    if a.recompute or not (TRK / "tracks_creck_1200.npz").exists():
        compute()
    if a.recompute or not (TRK / "tracks_aramco3_1200.npz").exists():
        compute(mech="aramco3", tpres=[600.0, 700.0, 750.0, 800.0, 850.0, 900.0, 1000.0], tag="aramco3_1200")
    render()


if __name__ == "__main__":
    main()
