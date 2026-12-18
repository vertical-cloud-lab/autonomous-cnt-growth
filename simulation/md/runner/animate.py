#!/usr/bin/env python3
"""Render one ReaxFF run (run 8) as an MP4: the Fe particle (gray, semi-transparent so carbon
inside it stays visible), carbon colored by state (gas, on the surface, dissolved), hydrogen small.
The camera turns slowly around the particle; the counts come from analyze.py's classification.

    python animate.py --run /tmp/md_runs/A_T1173_s1 --out out/anim_A_T1173_s1.mp4 [--every 1]
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import R_CC, R_CFE, R_CH, frames  # noqa: E402
from scipy.spatial import ConvexHull, cKDTree  # noqa: E402

C_GAS, C_SURF, C_DISS, FE, H = "#555555", "#257de0", "#f47230", "#9a9a9a", "#c8c8c8"


def classify(L, cols, data):
    box = L[:, 1] - L[:, 0]
    typ = data[:, cols.index("type")].astype(int)
    x = np.mod(data[:, [cols.index(c) for c in "xyz"]] - L[:, 0], box)
    iF = np.where(typ == 3)[0]
    d = x[iF] - x[iF[0]]
    d -= box * np.round(d / box)
    com = (x[iF[0]] + d).mean(axis=0)
    rel = x - com
    rel -= box * np.round(rel / box)  # every atom relative to the particle center
    iC = np.where(typ == 1)[0]
    iH = np.where(typ == 2)[0]
    tC = cKDTree(rel[iC] % box, boxsize=box)
    tH = cKDTree(rel[iH] % box, boxsize=box)
    tF = cKDTree(rel[iF] % box, boxsize=box)
    cc = [set(j for j in s if j != i) for i, s in enumerate(tC.query_ball_tree(tC, R_CC))]
    ch = tC.query_ball_tree(tH, R_CH)
    cf = tC.query_ball_tree(tF, R_CFE)
    lab = -np.ones(len(iC), int)
    k = 0
    for i in range(len(iC)):
        if lab[i] < 0:
            st = [i]
            lab[i] = k
            while st:
                u = st.pop()
                for v in cc[u]:
                    if lab[v] < 0:
                        lab[v] = k
                        st.append(v)
            k += 1
    bound_cl = {lab[i] for i in range(len(iC)) if cf[i]}
    bound = np.array([lab[i] in bound_cl for i in range(len(iC))])
    hull = ConvexHull(rel[iF])
    depth = np.max(hull.equations[:, :3] @ rel[iC].T + hull.equations[:, 3:4], axis=0)
    diss = bound & (depth < -0.5) & np.array([not cc[i] and not ch[i] for i in range(len(iC))])
    state = np.where(diss, 2, np.where(bound, 1, 0))
    nh2 = 0
    hh = tH.query_ball_tree(tH, 0.95)
    hc = tH.query_ball_tree(tC, R_CH)
    hf = tH.query_ball_tree(tF, 2.0)
    for i in range(len(iH)):
        if len(hh[i]) == 2 and not hc[i] and not hf[i]:
            nh2 += 1
    return rel, iF, iC, iH, state, nh2 // 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--dt", type=float, default=0.25)
    ap.add_argument("--T", default="")
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--view", type=float, default=15.0, help="half-width of the view (A)")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tmp = Path(tempfile.mkdtemp(prefix="anim_"))
    n = 0
    for k, (step, L, cols, data) in enumerate(frames(Path(a.run) / "traj.lammpstrj")):
        if k % a.every:
            continue
        rel, iF, iC, iH, state, nh2 = classify(L, cols, data)
        fig = plt.figure(figsize=(7.2, 7.2), dpi=120)
        ax = fig.add_subplot(projection="3d")
        ax.set_proj_type("persp", focal_length=0.4)
        ax.view_init(elev=18, azim=30 + 0.6 * n)
        V = a.view
        inview = lambda p: np.all(np.abs(p) < V, axis=1)  # noqa: E731
        f = rel[iF]
        ax.scatter(*f.T, s=260, c=FE, alpha=0.30, edgecolors="#6f6f6f", linewidths=0.4, depthshade=False)
        for s_, col, size, lab in ((0, C_GAS, 70, "C in gas"), (1, C_SURF, 80, "C on the surface"),
                                   (2, C_DISS, 95, "C dissolved")):
            p = rel[iC][(state == s_)]
            p = p[inview(p)]
            if len(p):
                ax.scatter(*p.T, s=size, c=col, edgecolors="white", linewidths=0.6, depthshade=False, label=lab)
        ph = rel[iH][inview(rel[iH])]
        ax.scatter(*ph.T, s=14, c=H, edgecolors="#8a8a8a", linewidths=0.3, depthshade=False)
        for axis in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
            axis(-V, V)
        ax.set_box_aspect((1, 1, 1))
        ax.set_axis_off()
        t = step * a.dt / 1000.0
        fig.text(0.03, 0.96, f"ReaxFF, Islam et al. 2016 C/H/Fe   Fe65 + 28 C2H4 + 20 H2   {a.T}",
                 fontsize=10, color="#191919")
        fig.text(0.03, 0.925, f"t = {t:6.2f} ps    C on surface {int((state == 1).sum()):2d}    "
                 f"C dissolved {int((state == 2).sum()):2d}    H2 {nh2:2d}", fontsize=10, color="#191919",
                 family="monospace")
        fig.text(0.03, 0.03, "Fe: gray, semi-transparent.  C: gray in gas, blue on the surface, orange dissolved.  "
                 "H: small, light gray.\nSimulation (about 100 bar of C2H4 so that chemistry happens in picoseconds).",
                 fontsize=8, color="#666666")
        fig.subplots_adjust(0, 0, 1, 1)
        fig.savefig(tmp / f"f{n:05d}.png")
        plt.close(fig)
        n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(tmp / "f%05d.png"),
                    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    a.out], check=True)
    # keep one still for the report
    mid = sorted(tmp.glob("f*.png"))[-1]
    Path(a.out).with_suffix(".last.png").write_bytes(mid.read_bytes())
    print(f"wrote {a.out} ({n} frames)")


if __name__ == "__main__":
    main()
