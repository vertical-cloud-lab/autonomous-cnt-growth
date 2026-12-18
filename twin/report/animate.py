"""A side-by-side campaign animation: the autonomous lab's model of forest height filling in against the conventional
lab's, on one slice of the recipe space, from the stand-in campaigns' snapshots.

    python twin/report/animate.py [--seed auto] [--fps 24] [--hold 3]   # -> out/anim/campaign_side_by_side.mp4

The slice is substrate temperature against Fe thickness, with the other eight inputs at the tallest recipe a hot-wall
tube furnace can run on this truth (a region both labs can reach). Each panel shows the lab's model of the height a
recipe grows (darker is taller, as the forests are), the true growth window as a dashed outline, and each run the lab
has grown projected onto the slice (the last four weeks' runs larger). The numbers in each panel are the lab's
counters and its model's typical error on the slice against the hidden truth. Everything is simulated; the two
insets are renders of the concept CAD.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
import compare as CMP  # noqa: E402
import figures as F  # noqa: E402
import virtual_lab as V  # noqa: E402

OUT = HERE / "out" / "anim"
BLUE, GRAY, INK, INK2 = "#257de0", "#6b6b6b", "#191919", "#555555"
WINDOW = "#f47230"
YEAR = 365.25
PX_W, PX_H, DPI = 1920, 1080, 100
INSET = {"auto": (ROOT / "design/robotics/out/cell_overview.png", (0, 34, 1280, 690),
                  "UR12e on a MiR250 serving the growth cell"),
         "conv": (ROOT / "design/in-situ/cad/out/tube_overview.png", (560, 60, 1600, 940),
                  "hot-wall tube furnace, loaded by hand")}


def pick_seed(rows_dir: Path, arms=("auto", "conv")) -> int:
    """Of the seeds with snapshots in both arms, the one whose year-1 error on furnace recipes is closest to the
    median (byu-vcl shows a median seed in its videos)."""
    A = CMP.load_rows(rows_dir)
    cands = [s for s in A.get("auto", {}) if A["auto"][s].get("anim_file") and s in A.get("conv", {})
             and A["conv"][s].get("anim_file")]
    if not cands:
        raise SystemExit("no seed has snapshots in both arms")
    v = {s: CMP.quality_at(A["auto"][s], 365, "rmse_logH_furnace") or 0.0 for s in cands}
    med = float(np.median(list(v.values())))
    return min(cands, key=lambda s: (abs(v[s] - med), s))


def load(rows_dir: Path, arm: str, seed: int):
    A = CMP.load_rows(rows_dir)
    r = A[arm][seed]
    z = np.load(rows_dir / r["anim_file"])
    return r, {k: z[k] for k in z.files}


def main(rows_dir=CMP.ROWS, seed=None, fps=24, hold=3, out=OUT, max_years=None, prelim=True):
    import imageio_ffmpeg
    rows_dir = Path(rows_dir)
    seed = pick_seed(rows_dir) if seed is None else seed
    ra, za = load(rows_dir, "auto", seed)
    rc, zc = load(rows_dir, "conv", seed)
    Us = za["slice_U"].astype(float)
    n = int(round(math.sqrt(len(Us))))
    i_T, i_Fe = V.NAMES.index("T_s"), V.NAMES.index("Fe")
    X = V.from_unit(Us)
    T_ax = X[:, i_T].reshape(n, n)[0, :]
    Fe_ax = X[:, i_Fe].reshape(n, n)[:, 0]
    truth = V.Truth().targets(X)
    H_true = truth["H"].reshape(n, n)
    lnH_true = np.log(H_true + 1.0)
    vmax = float(np.nanmax(H_true)) * 1.05
    days = np.array(za["snap_days"], float)
    dc = np.array(zc["snap_days"], float)
    common = sorted(set(days.tolist()) & set(dc.tolist()))
    if max_years:
        common = [d for d in common if d <= max_years * YEAR]
    ia = {d: k for k, d in enumerate(days.tolist())}
    ic = {d: k for k, d in enumerate(dc.tolist())}

    def H_of(z, k):
        mu = z["snaps"][k, 0].astype(float)
        if not np.isfinite(mu).any():
            return None, None
        Hm = np.exp(mu) - 1.0
        err = 100.0 * (math.exp(float(np.sqrt(np.mean((mu - lnH_true.ravel()) ** 2)))) - 1.0)
        return np.clip(Hm, 0, None).reshape(n, n), err

    def cum(r, key, day):
        cw = r["cum_week"]
        d = np.asarray(cw["day"], float)
        j = int(np.searchsorted(d, day, side="right")) - 1
        return int(cw[key][j]) if j >= 0 else 0

    proj = {}
    for arm, z in (("auto", za), ("conv", zc)):
        U = z["runs_U"].astype(float)
        Xr = V.from_unit(U)
        proj[arm] = (Xr[:, i_T], Xr[:, i_Fe], np.asarray(z["run_days"], float))

    fig = plt.figure(figsize=(PX_W / DPI, PX_H / DPI), dpi=DPI)
    fig.patch.set_facecolor("white")
    # message: when each lab's slice error first falls under 50 %
    def first_under(z, idx, thr=50.0):
        for d in common:
            Hm, e = H_of(z, idx[d])
            if e is not None and e < thr:
                return d
        return None
    fa, fc = first_under(za, ia), first_under(zc, ic)

    # the message: each lab's median error over year one (the slice error is not monotone, so a first-crossing day
    # would mislead; the hand-run lab comes close on this slice, around its own best recipe, in years 3 to 7)
    def median_err(z, idx, lo, hi):
        v = [H_of(z, idx[d])[1] for d in common if lo < d <= hi]
        v = [x for x in v if x is not None]
        return float(np.median(v)) if v else None
    a1, c1 = median_err(za, ia, 0, YEAR), median_err(zc, ic, 0, YEAR)
    if a1 is not None and c1 is not None:
        msg = (f"In year one the autonomous lab's map of the furnace's window misses by {a1:.0f} %; "
               f"by hand, {c1:.0f} %")
    else:
        msg = "Each lab's model of forest height on one slice of the recipe space, as the runs land"
    assert len(msg.split()) <= 19, msg
    tt = fig.text(0.02, 0.985, F._wrap(fig, msg, 28, "bold", frac=0.96), fontsize=28, fontweight="bold", color=INK,
                  ha="left", va="top", linespacing=1.12)
    fig.canvas.draw()
    y_sub = fig.transFigure.inverted().transform(tt.get_window_extent())[0][1] - 0.018
    fm = json.loads((HERE / "out" / "standin" / "furnace_max.json").read_text())["x_star"] \
        if (HERE / "out" / "standin" / "furnace_max.json").exists() else None
    sub = ("Substrate temperature against Fe thickness; the other eight inputs at the tallest recipe a hot-wall furnace "
           "can run")
    fig.text(0.02, y_sub, sub, fontsize=18, color=INK2, ha="left", va="top")
    axes, ims, scats, recents, texts = {}, {}, {}, {}, {}
    for k, (arm, col, name, kind) in enumerate((("auto", BLUE, "Autonomous lab", "the proposed cell, day and night"),
                                                ("conv", GRAY, "Conventional lab", "hot-wall furnace by hand, no water control"))):
        x0 = 0.04 + k * 0.44
        ax = fig.add_axes([x0 + 0.12, 0.155, 0.29, 0.505])
        im = ax.imshow(np.zeros((n, n)), origin="lower", extent=[T_ax[0], T_ax[-1], 0, n - 1], aspect="auto",
                       cmap="Greys", vmin=0, vmax=vmax, interpolation="bilinear")
        ax.contour(T_ax, np.arange(n), H_true, levels=[0.5 * np.nanmax(H_true)], colors=[WINDOW],
                   linewidths=2.2, linestyles="--")
        ticks = [0.3, 0.5, 1, 2, 3, 6]
        ax.set_yticks([np.interp(math.log(t), np.log(Fe_ax), np.arange(n)) for t in ticks])
        ax.set_yticklabels([f"{t:g}" for t in ticks], fontsize=16)
        ax.tick_params(axis="x", labelsize=16)
        ax.set_xlabel("Substrate temperature (°C)", fontsize=18)
        if k == 0:
            ax.set_ylabel("Fe thickness (nm)", fontsize=18)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        sc = ax.scatter([], [], s=9, c="#9ec5f0" if arm == "auto" else "#c9c9c9", edgecolors="none", alpha=0.8)
        rc_ = ax.scatter([], [], s=46, facecolors=col, edgecolors="white", linewidths=1.0)
        ax.set_xlim(T_ax[0], T_ax[-1])
        ax.set_ylim(0, n - 1)
        # inset render
        p, box, cap = INSET[arm]
        if p.exists():
            from PIL import Image
            img = Image.open(p).convert("RGB").crop(box)
            axi = fig.add_axes([x0 - 0.025, 0.705, 0.13, 0.13])
            axi.imshow(np.asarray(img))
            axi.set_axis_off()
            fig.text(x0 - 0.025, 0.70, F._wrap(fig, "RENDER: " + cap, 12, frac=0.135), fontsize=12, color="#8a8a8a",
                     ha="left", va="top")
        fig.text(x0 + 0.13, 0.818, name, fontsize=27, color=col, fontweight="bold", ha="left", va="center")
        fig.text(x0 + 0.13, 0.774, kind, fontsize=16, color=INK2, ha="left", va="center")
        texts[arm] = fig.text(x0 + 0.13, 0.716, "", fontsize=19, color=INK, ha="left", va="center")
        axes[arm], ims[arm], scats[arm], recents[arm] = ax, im, sc, rc_
    # the true window's key
    key = fig.text(0.985, 0.028, "true growth window: half the tallest forest on this slice", color=INK2,
                   fontsize=16, va="center", ha="right")
    fig.canvas.draw()
    kx = fig.transFigure.inverted().transform(key.get_window_extent())[0][0]
    fig.text(kx - 0.004, 0.028, "- - -", color=WINDOW, fontsize=20, fontweight="bold", ha="right", va="center")
    clock = fig.text(0.02, 0.058, "", fontsize=24, color=INK, ha="left", va="center", fontweight="bold")
    tag = "SIMULATED" + (" · PRELIMINARY: stand-in campaigns, not the ORC grid" if prelim else "")
    fig.text(0.02, 0.022, tag + f" · seed {seed}", fontsize=13, color="#8a8a8a", ha="left", va="center")
    # colorbar
    cax = fig.add_axes([0.915, 0.155, 0.012, 0.505])
    cb = fig.colorbar(ims["auto"], cax=cax)
    cb.set_label("Model's height (µm)", fontsize=16)
    cb.ax.tick_params(labelsize=14)
    cb.outline.set_visible(False)

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    mp4 = out / "campaign_side_by_side.mp4"
    w = imageio_ffmpeg.write_frames(str(mp4), (PX_W, PX_H), fps=fps, codec="libx264", pix_fmt_out="yuv420p",
                                     output_params=["-crf", "20", "-preset", "medium"], macro_block_size=8)
    w.send(None)
    stats = []
    reps = max(1, int(round(fps / 8)))          # 8 snapshots a second
    for fi, d in enumerate(common):
        row = {}
        for arm, z, idx, r in (("auto", za, ia, ra), ("conv", zc, ic, rc)):
            Hm, err = H_of(z, idx[d])
            ims[arm].set_data(Hm if Hm is not None else np.zeros((n, n)))
            T, Fe, rd = proj[arm]
            m = rd <= d
            Fi = np.interp(np.log(Fe[m]), np.log(Fe_ax), np.arange(n))
            if m.sum() > 4000:                  # thin the old points so the panel stays readable
                keep = np.linspace(0, m.sum() - 1, 4000).astype(int)
                scats[arm].set_offsets(np.c_[T[m][keep], Fi[keep]])
            else:
                scats[arm].set_offsets(np.c_[T[m], Fi] if m.any() else np.empty((0, 2)))
            mr = m & (rd > d - 28)
            Fr = np.interp(np.log(Fe[mr]), np.log(Fe_ax), np.arange(n))
            recents[arm].set_offsets(np.c_[T[mr], Fr] if mr.any() else np.empty((0, 2)))
            g, t = cum(r, "runs", d), cum(r, "tested", d)   # a coupon counts as tested when any stripe is indented
            if Hm is None:
                txt = "not running yet" if arm == "auto" else "no runs yet"
                if arm == "auto":
                    txt = f"cell being commissioned (ready day {r['ready_day']:.0f})"
            else:
                txt = f"{g:,} growths, {t:,} tested\nmodel's typical error here: {err:,.0f} %"
            texts[arm].set_text(txt)
            row[arm] = dict(err=err, growths=g, tested=t)
        clock.set_text(f"Day {d:,.0f}  ·  year {d / YEAR:.1f}")
        stats.append(dict(day=d, **{f"{a}_{k}": v for a in row for k, v in row[a].items()}))
        if fi == 0 or fi == len(common) - 1:
            for b in F.check_layout(fig):
                print("LAYOUT frame", fi, b)
        fig.canvas.draw()
        frame = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        n_rep = reps * (hold * 8 if fi == len(common) - 1 else 1) + (reps * 16 if fi == 0 else 0)
        for _ in range(n_rep):
            w.send(frame)
        if fi in (0, len(common) // 3, len(common) - 1):
            plt.imsave(out / f"frame_{fi:03d}.png", frame)
    w.close()
    plt.close(fig)
    meta = dict(file=os.path.relpath(mp4, ROOT), seed=seed, frames=len(common), fps=fps,
                seconds=round(sum(1 for _ in common) * reps / fps + reps * (hold * 8 + 16) / fps, 1),
                days=[common[0], common[-1]], message=msg, first_under_50pct=dict(auto=fa, conv=fc),
                median_err_year1=dict(auto=a1, conv=c1),
                rows=dict(auto=ra["anim_file"], conv=rc["anim_file"]), stats=stats)
    (out / "animation.json").write_text(json.dumps(meta, indent=1))
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(CMP.ROWS))
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--hold", type=int, default=3)
    ap.add_argument("--years", type=float, default=None)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    m = main(Path(a.rows), a.seed, a.fps, a.hold, Path(a.out), a.years)
    print(json.dumps({k: v for k, v in m.items() if k != "stats"}, indent=1))
