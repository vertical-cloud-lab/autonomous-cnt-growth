"""Structure from motion on FA Laboratory's HW close-up: an independent focal length for photo.py's frame.

    /tmp/cadvenv/bin/python -I recon/sfm_check.py --video FVfrPDwLAFQ.mp4 [--work /tmp/r15/sfm_hw] [--out ...]

Clip: https://www.youtube.com/watch?v=FVfrPDwLAFQ (1920 x 1080, 29.97 fps). From 3:16.5 to 3:23.4 (cuts at both
ends, found from the frame-to-frame difference) a handheld camera moves around an HW1B-M1P10G lying on a wood
table; photo.py's frame 6005 (3:20.37) is in this shot.

1. 36 frames, evenly spaced over the shot, the letterbox rows masked; pycolmap (SIFT, exhaustive matching,
   incremental mapping, one SIMPLE_RADIAL camera, self-calibrated). The table's grain carries the reconstruction.
   Frames and models stay in --work (a /tmp folder); nothing from the video is committed.
2. The focal length it self-calibrates is independent of photo.py's silhouette profile (best IoU at 1400 px; 1250
   and 1550 give 0.979). It is run twice, with a radial term (SIMPLE_RADIAL) and without (SIMPLE_PINHOLE), since a
   short handheld shot trades focal length against distortion. photo.py's profile is then re-run with its default
   focal list extended out to each SfM focal length (it warm-starts each focal from the previous one, so the
   default part reproduces the committed profile), and the IoU there is reported.
pycolmap's RANSAC is randomized, so f can move in the last digits between runs.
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
SHOT = (196.6, 203.3)          # s; the cuts are at 196.5 and 203.4
N_FRAMES = 36


def reconstruct(video, root, t0, t1, model="SIMPLE_RADIAL"):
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
        rows = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).mean(axis=1)
        mk = np.full(im.shape[:2], 255, np.uint8)
        mk[rows < 12] = 0                                  # letterbox rows
        cv2.imwrite(str(root / "masks" / (nm + ".png")), mk)
        idx.append((nm, fi))
    db = root / "db.db"
    ro = pycolmap.ImageReaderOptions()
    ro.camera_model = model
    ro.mask_path = str(root / "masks")
    pycolmap.extract_features(db, root / "images", camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro)
    pycolmap.match_exhaustive(db)
    (root / "sparse").mkdir()
    recs = pycolmap.incremental_mapping(db, root / "images", root / "sparse")
    if not recs:
        return None, dict(idx), {"frames": len(idx), "registered": 0, "models": 0}
    best = max(recs.values(), key=lambda r: r.num_reg_images())
    cam = list(best.cameras.values())[0]
    return best, dict(idx), {"frames": len(idx), "registered": best.num_reg_images(), "points": best.num_points3D(),
                             "mean_reprojection_px": round(best.compute_mean_reprojection_error(), 3),
                             "f_px": round(float(cam.params[0]), 1),
                             "k1": round(float(cam.params[3]), 4) if model == "SIMPLE_RADIAL" else 0.0,
                             "models": len(recs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--work", default="/tmp/r15/sfm_hw")
    ap.add_argument("--out", default=str(HERE / "sfm_check.json"))
    a = ap.parse_args()
    work = Path(a.work)
    committed = json.loads((HERE / "photo.json").read_text())
    keep = ("iou", "boundary_mean_px", "boundary_p95_px", "reprojection_rms_px", "reprojection_max_px")
    out = {"part": "idec/HW1B-M1F10-S", "video": "https://www.youtube.com/watch?v=FVfrPDwLAFQ",
           "method": "pycolmap incremental SfM on one handheld shot, with and without a radial term (see the docstring)",
           "photo_committed": {"f_px": committed["intrinsics"]["focal_px"], "profile": committed["intrinsics"]["profile"],
                               **{k: committed[k] for k in keep}}, "shots": {}}
    for model in ("SIMPLE_RADIAL", "SIMPLE_PINHOLE"):
        rec, idx, st = reconstruct(a.video, work / model.lower(), *SHOT, model=model)
        st["t_s"] = list(SHOT)
        print(model, st, flush=True)
        if rec is not None and st["registered"] >= 0.8 * st["frames"]:
            f = st["f_px"]
            # photo.py warm-starts each focal from the previous one, so its default list (which reproduces the committed
            # profile) is kept and extended out to the SfM focal; starting the chain elsewhere lands in other local fits
            chain = [1100.0, 1250.0, 1400.0, 1550.0, 1700.0, 1900.0] + ([2200.0] if f > 2200.0 else []) + ([f] if f > 1900.0 else [])
            pj = work / f"photo_{model.lower()}.json"
            subprocess.run([sys.executable, "-I", str(HERE / "photo.py"), "--video", a.video, "--focals",
                            ",".join(f"{x}" for x in chain), "--out", str(pj)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            P = json.loads(pj.read_text())
            prof = dict((round(x, 1), y) for x, y in P["intrinsics"]["profile"])
            st["silhouette_iou_at_sfm_f"] = prof.get(round(f, 1))
            st["silhouette_profile_chain"] = P["intrinsics"]["profile"]
        out["shots"][model] = st
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["shots"]))


if __name__ == "__main__":
    main()
