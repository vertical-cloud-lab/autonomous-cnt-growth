"""Score the 18 KF/ISO reconstructions against Lesker's CAD (reconstruction 12, stage S4). Check-only.

Lesker's product pages serve each part's 3D viewer model at https://www.lesker.com/inline3d/<pn>.iv3d. Those meshes
are the maker's CAD and stay in /tmp: this script reads them through the same uncommitted decoder as
measure_meshes.py (--decoder) and writes only numbers.

For each part:
  1. our reconstruction is tessellated (0.02 mm chord) in the state Lesker models it: rings, the ISO63 ring and the
     quick-connect with a free (uninstalled) O-ring, the claw as its three Lesker pieces, everything else as built;
  2. it is registered onto Lesker's mesh (clamps and claw: built in Lesker's frame, scored there, see KNOWN; the rest):
     the 24 axis-aligned turns, each centered on the bounding box and refined by
     trimmed point-to-point ICP (rigid, no scale) against 300k points on Lesker's surface; the turn with the lowest
     trimmed rms wins (rotations about a part's own symmetry axes tie, which is harmless);
  3. silhouettes in 14 orthographic views (the six axis views and the eight corner views), through-holes kept, are
     compared with _viewfit.compare: IoU and outline distance both ways, mean and 95th percentile, in mm;
  4. surface distance both ways from 20k area-weighted points to the other mesh (exact closest point): median, 95th
     percentile, max, and the share within 0.1 and 0.5 mm.
The mesh's own facet sag (Lesker's viewer meshes are coarse on small radii) sets a floor of about 0.05 mm under all of
these numbers.

    python score_vs_cad.py --iv3d /tmp/lesker/iv3d --decoder /tmp/kfwork/iv3d.py --out /tmp/kf_scores.json [PN ...]

A part number with ":metal" (the four KF rings) scores the aluminum ring alone against Lesker's ring body; a clamp with
":nut<deg>" scores it with the wing nut turned to that angle on its bolt (QF25-100-C:nut90 is Lesker's pose); QF50XQF40:cad scores the CAD-true length and bore.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # cad/library
sys.path.insert(0, str(HERE.parent))              # cad/library/kurt-j-lesker
import cadquery as cq  # noqa: E402
import libcad  # noqa: E402
import _viewfit as vf  # noqa: E402

SCALE = {"mh-qf-b24": 1000.0, "qf25-100-c": 25.4}        # file units: meters and inches; the rest mm
PARTS = ["QF16-075-C", "QF25-100-C", "QF40-150-C", "QF50-200-C",
         "QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV", "QF50-200-SRV", "QF63-SAVR",
         "QF25XQF16", "QF40XQF25", "QF50XQF40", "QF40-150-6X", "QF50-200-T", "QF40-150-SB",
         "MH-QF-B24", "QF-SSC-ALM", "QF40XVC100",
         "QF16-075-SRV:metal", "QF25-100-SRV:metal", "QF40-150-SRV:metal", "QF50-200-SRV:metal", "QF25-100-C:nut90", "QF50XQF40:cad"]
# Parts built in Lesker's own frame (up to these turns, applied in order), scored there without registration:
# ICP drifts on them because our models carry surfaces Lesker's open shells lack (bolt shanks inside clearance holes).
KNOWN = {"QF-SSC-ALM": [], "QF16-075-C": [((0, 0, 1), 90)], "QF50-200-C": [((0, 0, 1), 90)],
         "QF25-100-C": [((0, 0, 1), 90), ((1, 0, 0), 90)], "QF40-150-C": [((0, 0, 1), 90), ((0, 1, 0), 180)]}
FREE = {"QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV", "QF50-200-SRV", "QF63-SAVR", "QF40XVC100"}


def ours(pn: str) -> cq.Workplane:
    pn, _, opt = pn.partition(":")
    m = libcad.load_module(f"kurt-j-lesker/{pn}")
    if opt == "metal":                                  # centering ring without its O-ring
        return m.own_parts(installed=False)[0]
    if opt == "cad":                                    # QF50XQF40 as Lesker's 3D model has it (CAD_TRUE)
        return m.reconstruction(**m.CAD_TRUE)
    if opt.startswith("nut"):                           # the wing nut turned on its bolt (a free pose) to Lesker's
        nut = m.kf.CLAMP[m.SIZE]["nut"]
        old, nut["twist"] = nut["twist"], float(opt[3:])
        try:
            return m.reconstruction()
        finally:
            nut["twist"] = old
    if pn in FREE:
        return m.reconstruction(installed=False)
    if pn == "QF-SSC-ALM":
        return cq.Workplane().add([v for w in m._lesker_parts().values() for v in w.vals()])
    return m.reconstruction()


def lesker(pn: str, decoder) -> trimesh.Trimesh:
    pn, _, opt = pn.partition(":")
    _, parts = decoder.world(str(ARGS.iv3d / f"{pn.lower()}.iv3d"))
    s = SCALE.get(pn.lower(), 1.0)
    ms = [trimesh.Trimesh(v * s, f, process=True) for _, v, f, _ in parts]
    if opt == "metal":                                  # the ring body is the one with the longest short side (lip)
        return max(ms, key=lambda m: float(np.min(m.extents)))
    return trimesh.util.concatenate(ms)


def turns():
    """The 24 proper rotations that map axes onto axes."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (j, s) in enumerate(zip(perm, signs)):
                R[i, j] = s
            if np.linalg.det(R) > 0:
                out.append(R)
    return out


def icp(src, tree, dst_pts, R, t, iters=40, keep=0.9):
    """Trimmed point-to-point ICP of src (ours) onto the tree of dst points; returns R, t, trimmed rms."""
    for _ in range(iters):
        p = src @ R.T + t
        d, i = tree.query(p)
        cut = np.quantile(d, keep)
        sel = d <= cut
        a, b = p[sel], dst_pts[i[sel]]
        ca, cb = a.mean(0), b.mean(0)
        U, _, Vt = np.linalg.svd((a - ca).T @ (b - cb))
        D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
        dR = Vt.T @ D @ U.T
        R, t = dR @ R, dR @ (t - ca) + cb
        if np.linalg.norm(dR - np.eye(3)) < 1e-9:
            break
    d, _ = tree.query(src @ R.T + t)
    return R, t, float(np.sqrt(np.mean(np.sort(d)[: int(keep * len(d))] ** 2)))


def views():
    out = []
    for k, n in ((0, "x"), (1, "y"), (2, "z")):
        for s in (1, -1):
            d = np.zeros(3)
            d[k] = s
            out.append((f"{'+' if s > 0 else '-'}{n}", d))
    for sx, sy, sz in itertools.product((1, -1), repeat=3):
        out.append((f"({sx:+d},{sy:+d},{sz:+d})".replace("1", ""), np.array([sx, sy, sz]) / math.sqrt(3)))
    return out


def basis(d):
    up0 = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([0, 1.0, 0])
    right = np.cross(up0, d)
    right /= np.linalg.norm(right)
    return right, np.cross(d, right)


def surface(a: trimesh.Trimesh, b: trimesh.Trimesh, n=20000, seed=0):
    p, _ = trimesh.sample.sample_surface(a, n, seed=seed)
    _, d, _ = trimesh.proximity.closest_point(b, p)
    return d


def stats(d):
    return dict(median=float(np.median(d)), p95=float(np.percentile(d, 95)), max=float(d.max()),
                within_0p1=float(np.mean(d <= 0.1)), within_0p5=float(np.mean(d <= 0.5)))


def score(pn, decoder):
    t0 = time.time()
    wp = ours(pn)
    v, tr = vf.mesh(wp, tol=0.02, ang=0.1)
    mo = trimesh.Trimesh(v, tr, process=True)
    ml = lesker(pn, decoder)
    dst, _ = trimesh.sample.sample_surface(ml, 300000, seed=1)
    tree = cKDTree(dst)
    src, _ = trimesh.sample.sample_surface(mo, 4000, seed=2)
    cl, co = ml.bounds.mean(0), mo.bounds.mean(0)
    src2, _ = trimesh.sample.sample_surface(mo, 20000, seed=3)
    if pn.partition(":")[0] in KNOWN and not pn.endswith(":metal"):
        R, t = np.eye(3), np.zeros(3)
        for ax, ang in KNOWN[pn.partition(":")[0]]:
            R = trimesh.transformations.rotation_matrix(math.radians(ang), ax)[:3, :3] @ R
        d, _ = tree.query(src2 @ R.T + t)
        rms = float(np.sqrt(np.mean(np.sort(d)[: int(0.9 * len(d))] ** 2)))
    else:
        best = None
        for R0 in turns():
            t0v = cl - R0 @ co
            R, t, rms = icp(src, tree, dst, R0, t0v, iters=12)
            if best is None or rms < best[2]:
                best = (R, t, rms)
        R, t, _ = icp(src, tree, dst, best[0], best[1], iters=60)
        R, t, rms = icp(src2, tree, dst, R, t, iters=30)
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, t
    mo.apply_transform(T)
    state = ("Lesker's 3D-model length and bore (CAD_TRUE)" if pn.endswith(":cad") else "metal only" if pn.endswith(":metal") else f"wing nut turned {pn.split(':nut')[1]} deg" if ":nut" in pn else "free O-ring" if pn in FREE
             else "Lesker's three pieces" if pn == "QF-SSC-ALM" else "as built")
    out = dict(part=pn, state=state, registration="Lesker's frame (known turn)" if pn.partition(":")[0] in KNOWN else "ICP",
               icp_trimmed_rms_mm=rms, turn=[[int(round(x)) for x in row] for row in R],
               shift_mm=[float(x) for x in t], lesker_faces=int(len(ml.faces)), ours_faces=int(len(mo.faces)))
    # watertight volumes where both are closed
    out["volume_ours_mm3"] = float(mo.volume) if mo.is_watertight else None
    out["volume_lesker_mm3"] = float(ml.volume) if ml.is_watertight else None
    # silhouettes
    ext = float(np.max(ml.bounds[1] - ml.bounds[0]))
    px = max(0.05, ext / 1600)
    vo, vl = (mo.vertices, mo.faces), (ml.vertices, ml.faces)
    rows = []
    for name, d in views():
        right, up = basis(d)
        P = np.vstack([ml.vertices, mo.vertices])
        x, y = P @ right, -(P @ up)
        fr = (x.min() - 2, y.min() - 2, x.max() + 2, y.max() + 2)
        a = vf.ortho_mask(None, right, up, fr, px, mesh_vt=vl)
        b = vf.ortho_mask(None, right, up, fr, px, mesh_vt=vo)
        c = vf.compare(a, b, px)
        rows.append(dict(view=name, iou=round(c["iou"], 5), outline_mean_mm=round(c["d_mean"], 4),
                         outline_p95_mm=round(c["d95"], 4)))
    out["px_mm"] = px
    out["views"] = rows
    ious = [r["iou"] for r in rows]
    out["iou_mean"], out["iou_min"] = float(np.mean(ious)), float(np.min(ious))
    out["outline_mean_mm"] = float(np.mean([r["outline_mean_mm"] for r in rows]))
    out["outline_p95_mm"] = float(np.max([r["outline_p95_mm"] for r in rows]))
    out["surface_ours_to_lesker"] = stats(surface(mo, ml, seed=4))
    out["surface_lesker_to_ours"] = stats(surface(ml, mo, seed=5))
    out["seconds"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("parts", nargs="*", default=PARTS)
    ap.add_argument("--iv3d", type=Path, required=True)
    ap.add_argument("--decoder", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ARGS = ap.parse_args()
    spec = importlib.util.spec_from_file_location("iv3d", ARGS.decoder)
    dec = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dec)
    res = json.loads(ARGS.out.read_text()) if ARGS.out.exists() else {}
    for pn in ARGS.parts:
        r = score(pn, dec)
        res[pn] = r
        ARGS.out.write_text(json.dumps(res, indent=1))
        so, sl = r["surface_ours_to_lesker"], r["surface_lesker_to_ours"]
        print(f"{pn:14s} IoU mean {r['iou_mean']:.4f} min {r['iou_min']:.4f}  outline mean {r['outline_mean_mm']:.3f} "
              f"p95max {r['outline_p95_mm']:.3f}  surf ours->L med {so['median']:.3f} p95 {so['p95']:.3f}  "
              f"L->ours med {sl['median']:.3f} p95 {sl['p95']:.3f}  rms {r['icp_trimmed_rms_mm']:.3f}  {r['seconds']}s",
              flush=True)
