"""Structure from motion on EPSTEC's E5CC clip, and a multi-view check of the CAD with the recovered camera motion.

    /tmp/cadvenv/bin/python -I recon/sfm_multiview.py --video 4DD5BkDlc2Q.mp4 [--work /tmp/r15/sfm_e5] [--out ...]

Clip: https://www.youtube.com/watch?v=4DD5BkDlc2Q (1920 x 1080, 60 fps). Four handheld shots show the loose unit on a
carpet: an approach from above the front-left corner (5.3 to 8.6 s, the shot of photo_oblique.py's frame 450), a pan
over the front (8.6 to 13.4 s) and two straight-down zooms on its sides (13.4 to 17.6 s, 17.7 to 22.0 s).

1. Each shot: 36 frames, evenly spaced, the watermark in the top-left corner masked; pycolmap (SIFT, exhaustive
   matching, incremental mapping, one SIMPLE_RADIAL camera per shot, self-calibrated). The carpet's texture carries
   the reconstruction. Frames and models stay in --work (a /tmp folder); nothing from the video is committed.
2. The focal length each shot self-calibrates is an estimate independent of the silhouette profile in photo_oblique.py.
3. On the approach shot, photo_oblique.py is re-run at the SfM focal length, which gives the CAD's pose at the
   reference frame (frame 450; the SfM frame nearest it is 449). That pose is carried to six other frames of the shot
   by the SfM camera motion, with one scale (mm per SfM unit) for all of them, and each frame's SAM 2.1 mask (box
   prompt from the projected CAD, grown 40 px) is compared with the projected CAD: the full model, adapter included,
   since the frames have no hand-traced adapter outline (frame 450's IoU with the adapter in is the reference).
   The scale is scanned over +/-15 % of a first value from the depth of the SfM points on the unit and kept where the
   mean IoU over the six other frames peaks; the first value is reported too, as an independent estimate.
pycolmap's RANSAC is randomized, so f and the IoUs can move in the last digit between runs.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import libcad  # noqa: E402
import recon_tools as R  # noqa: E402

SHOTS = {"approach_front_left": (5.35, 8.6), "front_pan": (8.7, 13.3), "side_a_zoom": (13.4, 17.6), "side_b_zoom": (17.8, 22.0)}
N_FRAMES = 36
WATERMARK = (520, 80)          # top-left box masked out of feature extraction (px)
REF, OTHERS = "f023.png", ["f000.png", "f006.png", "f012.png", "f018.png", "f029.png", "f035.png"]


def reconstruct(video, root, t0, t1):
    import pycolmap
    shutil.rmtree(root, ignore_errors=True)
    (root / "images").mkdir(parents=True)
    (root / "masks").mkdir()
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    idx = []
    for k, t in enumerate(np.linspace(t0, t1, N_FRAMES)):
        fi = int(round(t * fps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, im = cap.read()
        if not ok:
            continue
        nm = f"f{k:03d}.png"
        cv2.imwrite(str(root / "images" / nm), im)
        mk = np.full(im.shape[:2], 255, np.uint8)
        mk[:WATERMARK[1], :WATERMARK[0]] = 0
        cv2.imwrite(str(root / "masks" / (nm + ".png")), mk)
        idx.append((nm, fi))
    db = root / "db.db"
    ro = pycolmap.ImageReaderOptions()
    ro.camera_model = "SIMPLE_RADIAL"
    ro.mask_path = str(root / "masks")
    pycolmap.extract_features(db, root / "images", camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro)
    pycolmap.match_exhaustive(db)
    (root / "sparse").mkdir()
    recs = pycolmap.incremental_mapping(db, root / "images", root / "sparse")
    best = max(recs.values(), key=lambda r: r.num_reg_images())
    cam = list(best.cameras.values())[0]
    return best, dict(idx), {"frames": len(idx), "registered": best.num_reg_images(), "points": best.num_points3D(),
                             "mean_reprojection_px": round(best.compute_mean_reprojection_error(), 3),
                             "f_px": round(float(cam.params[0]), 1), "k1": round(float(cam.params[3]), 4),
                             "models": len(recs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--work", default="/tmp/r15/sfm_e5")
    ap.add_argument("--out", default=str(HERE / "sfm_multiview.json"))
    a = ap.parse_args()
    work = Path(a.work)
    out = {"video": "https://www.youtube.com/watch?v=4DD5BkDlc2Q", "method": "pycolmap incremental SfM per shot, then the "
           "CAD carried through the approach shot's camera motion (see the script's docstring)", "shots": {}}
    recs = {}
    for name, (t0, t1) in SHOTS.items():
        rec, idx, st = reconstruct(a.video, work / name, t0, t1)
        st["t_s"] = [t0, t1]
        out["shots"][name] = st
        recs[name] = (rec, idx)
        print(name, st, flush=True)
    rec, idx = recs["approach_front_left"]
    f = out["shots"]["approach_front_left"]["f_px"]
    # the CAD's pose at the reference frame, refitted at the SfM focal length
    pj = work / "pose_at_sfm_f.json"
    subprocess.run([sys.executable, "-I", str(HERE / "photo_oblique.py"), "--video", a.video, "--focals", f"{f}", "--out", str(pj)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    P = json.loads(pj.read_text())
    R0 = cv2.Rodrigues(np.array(P["pose"]["rvec"], float))[0]
    t0 = np.array(P["pose"]["tvec_mm"], float)
    m = libcad.load_module("omron/E5CC-QX2ASM-800")
    V, T = R.tess(m.drawing(panel_t=-1.0, cover=False), tol=0.1, ang=0.3)
    by = {i.name: i for i in rec.images.values()}
    K = R.K_of(f, 1920, 1080)

    def pose(nm):
        T_ = by[nm].cam_from_world()
        return np.array(T_.rotation.matrix()), np.array(T_.translation)

    Rr, tr = pose(REF)

    def cad_mask(nm, s):
        Rk, tk = pose(nm)
        M = Rk @ Rr.T
        return R.persp_mask(V, T, K, cv2.Rodrigues(M @ R0)[0], M @ t0 + s * (tk - M @ tr), 1920, 1080)

    # first scale value: depth of the SfM points that land on the unit in the reference frame vs the CAD's depth there
    img = cv2.imread(str(work / "approach_front_left" / "images" / REF))
    cadm = cad_mask(REF, 1.0)        # the reference frame's CAD mask does not depend on the scale
    ids = list(rec.points3D.keys())
    X = np.array([rec.points3D[i].xyz for i in ids])
    Xc = (Rr @ X.T).T + tr
    uv = (K @ (Xc / Xc[:, 2:3]).T).T[:, :2]
    ui, vi = np.round(uv[:, 0]).astype(int), np.round(uv[:, 1]).astype(int)
    inside = (Xc[:, 2] > 0) & (ui >= 0) & (ui < 1920) & (vi >= 0) & (vi < 1080)
    core = cv2.erode(cadm.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    on = np.zeros(len(X), bool)
    on[inside] = core[vi[inside], ui[inside]]
    zc = np.sort(Xc[on, 2])[: max(5, int(0.6 * on.sum()))]       # nearest 60 %: points on the unit, not the carpet behind it
    zcad = (R0 @ V.T).T[:, 2] + t0[2]
    s0 = float(np.median(zcad) / np.median(zc)) if len(zc) else 1.0
    masks = {}
    for nm in [REF] + OTHERS:
        im = cv2.imread(str(work / "approach_front_left" / "images" / nm))
        mk = cad_mask(nm, s0)
        ys, xs = np.nonzero(mk)
        box = [int(max(0, xs.min() - 40)), int(max(0, ys.min() - 40)), int(min(1919, xs.max() + 40)), int(min(1079, ys.max() + 40))]
        sm, sc = R.sam_mask(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), box=box)
        masks[nm] = (sm, round(float(sc), 3), box)

    def ious(s):
        res = {}
        for nm, (sm, sc, (x0, y0, x1, y1)) in masks.items():
            clip = np.zeros((1080, 1920), bool)
            clip[y0:y1, x0:x1] = True
            res[nm] = round(float(R.iou(sm & clip, cad_mask(nm, s) & clip)), 4)
        return res

    scan = []
    for s in np.linspace(0.85, 1.15, 13) * s0:
        q = ious(s)
        scan.append((round(float(s), 3), round(float(np.mean([q[k] for k in OTHERS])), 4)))
    s_best = max(scan, key=lambda x: x[1])[0]
    best, first = ious(s_best), ious(s0)
    out["multiview_check"] = {
        "shot": "approach_front_left", "reference_frame": f"{REF} (video frame {idx[REF]}; photo_oblique.py uses 450)",
        "f_px": f, "pose_at_reference": P["pose"], "reference_iou_adapter_clipped": P["iou"],
        "frames": {nm: {"video_frame": idx[nm], "sam_score": masks[nm][1], "iou": best[nm], "iou_at_first_scale": first[nm]}
                   for nm in [REF] + OTHERS},
        "scale_mm_per_sfm_unit": {"best_mean_iou": s_best, "first_value_from_depth": round(s0, 3), "scan": scan},
        "note": "IoU with the full model (adapter included); the video's adapter differs (white, T-shaped top bar, screws on "
                "the other diagonal), which costs about 0.01 at the reference frame"}
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["multiview_check"]["frames"]), out["multiview_check"]["scale_mm_per_sfm_unit"]["best_mean_iou"], round(s0, 3))


if __name__ == "__main__":
    main()
