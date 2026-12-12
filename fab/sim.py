"""Voxel gouge check: cut every posted mill program on a voxel model of its stock (PR 70, ping E).

Adapted from digital-alloy-lab's desktop-lpbf/fast-track/fab/sim.py and analysis/machining/camotics_sim.py (MIT,
Vertical Cloud Lab). Each setup's tool axis is one of the piece's axes, so a setup's cut is a height field over the
setup's XY: the lowest point the tool reaches over each column, for a flat end mill swept exactly along each linear
move and drills and the spot drill with their cones. Everything above that field is removed (tool and holder come
from above). The setups run in order on one voxel grid in the part frame.

Inputs: /tmp/cnt-fab/pieces/<pid>.stl (the finished piece, oriented by cam.py), <pid>_start.stl (a turned blank) or the
stock box in fab/out/cam/<pid>.json, and fab/gcode/<pid>_<setup>.ngc.

Reported per piece: the volume removed against stock minus piece, gouges (piece voxels removed, and how deep),
material left (stock voxels that are not the piece, and how thick), and rapid moves that pass through the piece.
Gouges and leftovers thinner than 1.5 voxels are surface noise and are not counted.

    /tmp/cadvenv/bin/python fab/sim.py [pid ...]  -> fab/out/sim.json, fab/img/sim-check.png
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import sys
import time

import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcodeutil as G  # noqa: E402

SCR = pathlib.Path(os.environ.get("CNT_FAB_SCRATCH", "/tmp/cnt-fab"))
OUT = HERE / "out"
ROT = {"+Z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "-Z": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
       "+X": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "-X": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
       "+Y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "-Y": ((-1, 0, 0), (0, 0, -1), (0, -1, 0))}
MAX_VOX = 12e6


class Grid:
    def __init__(self, lo, hi, res):
        self.lo = np.array(lo, float)
        self.h = res
        self.n = np.maximum(1, np.round((np.array(hi, float) - self.lo) / res).astype(int))
        self.hi = self.lo + self.n * res
        self.c = [self.lo[a] + (np.arange(self.n[a]) + 0.5) * res for a in range(3)]


def read_stl(path):
    """triangles (n, 3, 3) float64 from a binary or ASCII STL"""
    with open(path, "rb") as f:
        head = f.read(84)
        n = int.from_bytes(head[80:84], "little")
        if os.path.getsize(path) == 84 + 50 * n:
            dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.fromfile(f, dtype=dt, count=n)["v"].astype(np.float64)
    txt = open(path).read()
    v = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", txt), float)
    return v.reshape(-1, 3, 3)


def voxelize(tris, grid):
    """Scan-line voxelization along z with a winding count (DAL camotics_sim.voxelize): a voxel center is inside when
    the signed crossings below it sum to more than zero. Tolerates small mesh defects."""
    eps = 1.234567e-6
    cx, cy = grid.c[0] + eps, grid.c[1] + 2 * eps
    h = grid.h
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    area2 = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    keep = np.abs(area2) > 1e-12
    a, b, c, area2 = a[keep], b[keep], c[keep], area2[keep]
    sign = np.where(area2 > 0, -1, 1).astype(np.int16)
    xmin = np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0])
    xmax = np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0])
    ymin = np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1])
    ymax = np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1])
    i0 = np.clip(np.ceil((xmin - grid.lo[0] - eps) / h - 0.5).astype(np.int64), 0, grid.n[0])
    i1 = np.clip(np.floor((xmax - grid.lo[0] - eps) / h - 0.5).astype(np.int64), -1, grid.n[0] - 1)
    j0 = np.clip(np.ceil((ymin - grid.lo[1] - 2 * eps) / h - 0.5).astype(np.int64), 0, grid.n[1])
    j1 = np.clip(np.floor((ymax - grid.lo[1] - 2 * eps) / h - 0.5).astype(np.int64), -1, grid.n[1] - 1)
    ni, nj = np.maximum(i1 - i0 + 1, 0), np.maximum(j1 - j0 + 1, 0)
    cnt = ni * nj
    nz1 = grid.n[2] + 1
    acc = np.zeros(grid.n[0] * grid.n[1] * nz1, np.int16)
    start = 0
    while start < len(cnt):
        csum = np.cumsum(cnt[start:])
        stop = min(len(cnt), start + int(np.searchsorted(csum, 4_000_000, side="right")) + 1)
        cc = cnt[start:stop]
        tri = np.repeat(np.arange(start, stop), cc)
        if len(tri):
            offs = np.arange(len(tri)) - np.repeat(np.cumsum(cc) - cc, cc)
            ii = i0[tri] + offs // np.maximum(nj[tri], 1)
            jj = j0[tri] + offs % np.maximum(nj[tri], 1)
            px, py = cx[ii], cy[jj]
            A, B, C = a[tri], b[tri], c[tri]
            ar = area2[tri]
            w0 = ((B[:, 0] - px) * (C[:, 1] - py) - (B[:, 1] - py) * (C[:, 0] - px)) / ar
            w1 = ((C[:, 0] - px) * (A[:, 1] - py) - (C[:, 1] - py) * (A[:, 0] - px)) / ar
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * A[:, 2] + w1 * B[:, 2] + w2 * C[:, 2]
            k = np.clip(np.ceil((z - grid.lo[2]) / h - 0.5).astype(np.int64), 0, grid.n[2])
            np.add.at(acc, ((ii * grid.n[1] + jj) * nz1 + k)[ins], sign[tri][ins])
        start = stop
    acc = acc.reshape(grid.n[0], grid.n[1], nz1)
    return np.cumsum(acc, axis=2, dtype=np.int16)[:, :, :grid.n[2]] > 0


def perm_sign(rot):
    perm = [int(np.argmax(np.abs(rot[i]))) for i in range(3)]
    return perm, [int(np.sign(rot[i][perm[i]])) for i in range(3)]


def setup_view(arr, rot):
    """a part-frame voxel array seen in the setup frame (a view: writing to it writes the part array)"""
    perm, sign = perm_sign(rot)
    v = np.transpose(arr, perm)
    return v[tuple(slice(None, None, -1) if sg < 0 else slice(None) for sg in sign)]


def setup_coords(grid, rot):
    perm, sign = perm_sign(rot)
    return [grid.c[perm[i]] if sign[i] > 0 else -grid.c[perm[i]][::-1] for i in range(3)]


def segments(mv, chord=0.05):
    p0, p1 = np.array(mv["p0"]), np.array(mv["p1"])
    if mv["arc"] is None:
        return np.stack([p0, p1])
    cx, cy, cw = mv["arc"]
    r = math.hypot(p0[0] - cx, p0[1] - cy)
    a0 = math.atan2(p0[1] - cy, p0[0] - cx)
    a1 = math.atan2(p1[1] - cy, p1[0] - cx)
    sweep = ((a0 - a1) if cw else (a1 - a0)) % (2 * math.pi)
    if sweep < 1e-9:
        sweep = 2 * math.pi
    n = max(2, int(math.ceil(sweep / (2 * math.acos(max(-1.0, 1 - chord / max(r, 1e-6))) + 1e-12))))
    t = np.linspace(0, 1, n + 1)
    a = a0 - t * sweep if cw else a0 + t * sweep
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a), p0[2] + t * (p1[2] - p0[2])], -1)


def tool_k(tool):
    if tool["shape"] == "drill":
        return 1.0 / math.tan(math.radians(tool.get("angle", 118.0) / 2))
    if tool["shape"] == "chamfer":
        return 1.0 / math.tan(math.radians(45.0))
    return 0.0


def stamp_segment(H, cx, cy, a, b, r, k):
    """lower envelope of a tool of radius r (cone slope k: z = tip + k * rho) moving linearly from a to b"""
    xlo, xhi = min(a[0], b[0]) - r, max(a[0], b[0]) + r
    ylo, yhi = min(a[1], b[1]) - r, max(a[1], b[1]) + r
    i0, i1 = np.searchsorted(cx, xlo), np.searchsorted(cx, xhi, side="right")
    j0, j1 = np.searchsorted(cy, ylo), np.searchsorted(cy, yhi, side="right")
    if i0 >= i1 or j0 >= j1:
        return
    X = cx[i0:i1][:, None]
    Y = cy[j0:j1][None, :]
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    L2 = dx * dx + dy * dy
    if k > 0 or L2 < 1e-12:
        if L2 > 1e-12:
            n = int(math.ceil(math.sqrt(L2) / 0.1)) + 1
            for s in np.linspace(0, 1, n):
                p = (a[0] + s * dx, a[1] + s * dy, a[2] + s * dz)
                stamp_segment(H, cx, cy, p, p, r, k)
            return
        rho = np.sqrt((X - a[0]) ** 2 + (Y - a[1]) ** 2)
        z = np.where(rho <= r, min(a[2], b[2]) + k * rho, np.inf)
    else:
        px, py = X - a[0], Y - a[1]
        tc = (px * dx + py * dy) / L2
        d2 = px * px + py * py - tc * tc * L2
        inside = d2 <= r * r
        half = np.sqrt(np.maximum(r * r - d2, 0.0) / L2)
        t1 = np.clip(tc - half, 0.0, 1.0)
        t2 = np.clip(tc + half, 0.0, 1.0)
        ok = inside & (t1 <= t2) & (tc + half >= 0.0) & (tc - half <= 1.0)
        z = np.where(ok, np.minimum(a[2] + t1 * dz, a[2] + t2 * dz), np.inf)
    sub = H[i0:i1, j0:j1]
    np.minimum(sub, z, out=sub)


def box_tris(x0, x1, y0, y1, z0, z1):
    """12 outward-facing triangles of a box"""
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
         (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return v[np.array(f)]


def run_piece(d):
    pid = d["pid"]
    tg = read_stl(str(SCR / "pieces" / (pid + ".stl")))
    sp = SCR / "pieces" / (pid + "_start.stl")
    st = read_stl(str(sp)) if sp.exists() else box_tris(*d["stock_part"])
    lo = np.minimum(st.reshape(-1, 3).min(0), tg.reshape(-1, 3).min(0)) - 1.5
    hi = np.maximum(st.reshape(-1, 3).max(0), tg.reshape(-1, 3).max(0)) + 1.5
    res = float(np.clip((float(np.prod(hi - lo)) / MAX_VOX) ** (1 / 3), 0.1, 1.0))
    g = Grid(lo, hi, res)
    occ = voxelize(st, g)
    prof = SCR / "pieces" / (pid + "_profile.json")
    if d.get("lathe_first") and prof.exists():
        # a turned piece: the mill starts from what the lathe leaves (lathe.py), the turned envelope less its bores
        pr = json.loads(prof.read_text())
        zc = np.asarray(pr["z"], float)
        X, Y = np.meshgrid(g.c[0], g.c[1], indexing="ij")
        R = np.hypot(X, Y)
        for k, zz in enumerate(g.c[2]):
            if zz < pr["zmin"] or zz > pr["zmax"]:
                occ[:, :, k] = False
                continue
            i = int(np.clip(np.round(np.interp(zz, zc, np.arange(len(zc)))), 0, len(zc) - 1))
            occ[:, :, k] = (R <= pr["r_out"][i] + 1e-6) & (R >= pr["r_in"][i] - 1e-6)
    target = voxelize(tg, g)
    start = occ.copy()
    target_core = ndimage.binary_erosion(target, iterations=2)
    vox = g.h ** 3 / 1000.0
    tools = {int(k[1:]): v for k, v in d["tools"].items()}
    out = dict(pid=pid, res_mm=round(g.h, 3), grid=[int(v) for v in g.n], setups=[])
    rapid_hits = []
    for su in d["setups"]:
        if not su.get("gcode"):
            continue
        rot = np.array(ROT[su["up"]], float)
        view = setup_view(occ, rot)
        cx, cy, cz = setup_coords(g, rot)
        H = np.full((len(cx), len(cy)), np.inf)
        Hop = {}
        moves = G.expand((HERE / su["gcode"]).read_text())
        t0 = time.time()
        n_seg = 0
        rapids = []
        for mv in moves:
            if mv["tool"] is None or mv["tool"] not in tools:
                continue
            r = tools[mv["tool"]]["d"] / 2
            k = tool_k(tools[mv["tool"]])
            pts = segments(mv)
            if mv["rapid"]:
                rapids.append((pts, r, k, mv))
                continue
            Ho = Hop.setdefault(mv["op"], np.full((len(cx), len(cy)), np.inf))
            for a, b in zip(pts[:-1], pts[1:]):
                stamp_segment(Ho, cx, cy, a, b, r, k)
                n_seg += 1
        for Ho in Hop.values():
            np.minimum(H, Ho, out=H)
        before = int(view.sum())
        view[cz[None, None, :] > H[:, :, None]] = False
        removed = before - int(view.sum())
        tview = setup_view(target_core, rot)
        # which operations cut into the piece (deeper than 2 voxels): cm3 per op
        op_gouge = {}
        for name, Ho in Hop.items():
            gv = int((tview & (cz[None, None, :] > Ho[:, :, None])).sum())
            if gv:
                op_gouge[name] = round(gv * vox, 3)
        hits, ops_hit = 0, {}
        for pts, r, k, mv in rapids:
            Hr = np.full((len(cx), len(cy)), np.inf)
            for a, b in zip(pts[:-1], pts[1:]):
                stamp_segment(Hr, cx, cy, a, b, r, k)
            if np.isfinite(Hr).any() and ((cz[None, None, :] > Hr[:, :, None] + g.h) & tview).any():
                hits += 1
                ops_hit[mv["op"]] = ops_hit.get(mv["op"], 0) + 1
        if hits:
            rapid_hits.append(dict(setup=su["setup"], rapids_through_piece=hits, ops=ops_hit))
        out["setups"].append(dict(setup=su["setup"], up=su["up"], segments=n_seg, removed_cm3=round(removed * vox, 2),
                                  minutes=su["total_min"], stamp_s=round(time.time() - t0, 1),
                                  rapids_through_piece=hits, ops_cutting_piece=op_gouge))
    # slugs cut loose by a through profile drop out: keep only the material still joined to the piece
    lab, _ = ndimage.label(occ)
    keep = np.unique(lab[target & occ])
    slugs = occ & ~np.isin(lab, keep[keep > 0])
    slug_cm3 = float(slugs.sum()) * vox
    occ &= ~slugs
    removed = start & ~occ
    expect = start & ~target
    gouge = removed & target
    left = occ & ~target
    dt_in = ndimage.distance_transform_edt(target) * g.h if gouge.any() else None
    dt_left = ndimage.distance_transform_edt(left) * g.h if left.any() else None
    real_g = gouge & (dt_in > 1.5 * g.h) if gouge.any() else gouge
    real_l = left & (dt_left > 1.5 * g.h) if left.any() else left
    out.update(start_cm3=round(start.sum() * vox, 2), piece_cm3=round(target.sum() * vox, 2),
               expected_removal_cm3=round(expect.sum() * vox, 2), removed_cm3=round(removed.sum() * vox, 2),
               removed_pct_of_expected=round(100.0 * removed.sum() / max(1, expect.sum()), 1),
               gouge_cm3=round(gouge.sum() * vox, 3), gouge_deep_cm3=round(real_g.sum() * vox, 3),
               gouge_max_depth_mm=round(float(dt_in[gouge].max()) if gouge.any() else 0.0, 2),
               left_cm3=round(left.sum() * vox, 3), left_thick_cm3=round(real_l.sum() * vox, 3),
               left_max_thickness_mm=round(float(dt_left[left].max()) * 2 if left.any() else 0.0, 2),
               rapid_hits=rapid_hits, slugs_dropped_cm3=round(slug_cm3, 2))
    (SCR / "simmask").mkdir(exist_ok=True)
    np.savez_compressed(SCR / "simmask" / (pid + ".npz"), target=target, left=real_l, gouge=real_g, lo=g.lo, h=g.h)
    out["_arrays"] = (g, target.any(2), real_g.any(2), real_l.any(2))
    return out


def render(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(results)
    cols = 6
    rows = int(math.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(cols * 2.7, rows * 2.9))
    for ax in np.ravel(axs):
        ax.axis("off")
    for ax, r in zip(np.ravel(axs), results):
        g, t2, gg2, ll2 = r["_arrays"]
        img = np.ones(t2.shape + (3,))
        img[t2] = (0.78, 0.80, 0.83)
        img[ll2] = (0.85, 0.33, 0.10)
        img[gg2] = (0.13, 0.35, 0.80)
        ax.imshow(np.transpose(img, (1, 0, 2)), origin="lower", extent=(g.lo[0], g.hi[0], g.lo[1], g.hi[1]))
        ax.set_title("%s: %.0f%% of the stock to remove\ngouge %.2f cm³, left %.2f cm³" % (
            r["pid"], r["removed_pct_of_expected"], r["gouge_deep_cm3"], r["left_thick_cm3"]), fontsize=7)
    fig.suptitle("Every posted mill program cut on a voxel model of its stock (top views). Gray: the piece. Orange: "
                 "stock left over 1.5 voxels thick. Blue: gouge over 1.5 voxels deep", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    only = sys.argv[1:]
    res = []
    for f in sorted((OUT / "cam").glob("FP-*.json")):
        d = json.loads(f.read_text())
        if not d.get("setups") or (only and d["pid"] not in only):
            continue
        d["lathe_first"] = (OUT / "lathe" / f.name).exists()
        t0 = time.time()
        r = run_piece(d)
        r["seconds"] = round(time.time() - t0, 1)
        print("%-6s res %.2f  removed %7.1f of %7.1f cm3 (%5.1f%%)  gouge %.3f cm3 (max %.2f mm)  left %.3f cm3 "
              "(max %.2f mm)  rapids through piece %d  %.0f s" % (
                  r["pid"], r["res_mm"], r["removed_cm3"], r["expected_removal_cm3"], r["removed_pct_of_expected"],
                  r["gouge_deep_cm3"], r["gouge_max_depth_mm"], r["left_thick_cm3"], r["left_max_thickness_mm"],
                  sum(h["rapids_through_piece"] for h in r["rapid_hits"]), r["seconds"]), flush=True)
        res.append(r)
    keep = [{k: v for k, v in r.items() if k != "_arrays"} for r in res]
    old = {}
    if (OUT / "sim.json").exists():
        old = {r["pid"]: r for r in json.loads((OUT / "sim.json").read_text())["pieces"]}
    for r in keep:
        old[r["pid"]] = r
    (OUT / "sim.json").write_text(json.dumps(dict(method=__doc__.split("\n\n")[1],
                                                  pieces=[old[k] for k in sorted(old)]), indent=1))
    if res:
        (HERE / "img").mkdir(exist_ok=True)
        render(res, (HERE / "img" / "sim-check.png") if not only else (SCR / ("sim-%s.png" % "_".join(only))))


if __name__ == "__main__":
    main()
