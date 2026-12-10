"""Which way round is the E5CC's adapter? Omron's drawn adapter against its mirror image, scored on EPSTEC's clip.

    /tmp/cadvenv/bin/python -I recon/adapter_hand.py --video 4DD5BkDlc2Q.mp4 [--work /tmp/r15/sfm_e5] [--out ...]

Omron's drawing (datasheet p. 14) puts the adapter's screws upper left and lower right, facing the front, each at the
end of a bar that runs from that corner to x = 17.1 on the other side. The unit in EPSTEC's clip has them upper right
and lower left: the approach shot sees the upper right one (photo_oblique.py), the front pan the lower left one with
the bottom bar running from the left edge to about 86 % of the width, and each side zoom one screw on the near side.
build.py's ADAPTER_HAND switches the model between the two ("drawing", "mirrored"). This script scores both on the
frames that already have a camera, with nothing refitted:

1. frame 450, with photo_oblique.py's pose at f = 1500 px (fitted with the adapter clipped, so it favors neither);
2. the approach shot's seven SfM frames, with sfm_multiview.py's pose at the reference frame, focal length and scale,
   and the cameras of the SfM model that sfm_multiview.py leaves in --work.

Each frame's SAM 2.1 mask (box prompt around both projections, grown 40 px) is compared with both models: the IoU,
and a vote in the pixels where the two models differ (only the bars and screws differ): the share of those pixels
the mask assigns the way the mirrored adapter does. A vote above 0.5 favors the mirrored adapter. Frames and masks
stay in /tmp; nothing from the video is committed.
"""
from __future__ import annotations

import argparse
import json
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

W, H = 1920, 1080
REF, OTHERS = "f023.png", ["f000.png", "f006.png", "f012.png", "f018.png", "f029.png", "f035.png"]


def score(img_bgr, masks_cad):
    a, b = masks_cad["drawing"], masks_cad["mirrored"]
    u = a | b
    ys, xs = np.nonzero(u)
    box = [int(max(0, xs.min() - 40)), int(max(0, ys.min() - 40)), int(min(W - 1, xs.max() + 40)), int(min(H - 1, ys.max() + 40))]
    sm, sc = R.sam_mask(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), box=box)
    clip = np.zeros((H, W), bool)
    clip[box[1]:box[3], box[0]:box[2]] = True
    sm = sm & clip
    d = (a ^ b) & clip
    agree_mirrored = (b & ~a & sm) | (a & ~b & ~sm)
    return {"sam_score": round(float(sc), 3),
            "iou_drawing": round(float(R.iou(sm, a & clip)), 4), "iou_mirrored": round(float(R.iou(sm, b & clip)), 4),
            "differing_px": int(d.sum()), "vote_mirrored": round(float((agree_mirrored & d).sum() / max(1, d.sum())), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--work", default="/tmp/r15/sfm_e5")
    ap.add_argument("--out", default=str(HERE / "adapter_hand.json"))
    a = ap.parse_args()
    import pycolmap

    m = libcad.load_module("omron/E5CC-QX2ASM-800")
    mesh = {}
    for hand in ("drawing", "mirrored"):
        m.ADAPTER_HAND = hand
        mesh[hand] = R.tess(m.drawing(panel_t=-1.0, cover=False), tol=0.1, ang=0.3)
    m.ADAPTER_HAND = "drawing"
    out = {"part": "omron/E5CC-QX2ASM-800", "check": "adapter handedness on EPSTEC's clip (see the docstring)",
           "video": "https://www.youtube.com/watch?v=4DD5BkDlc2Q", "frames": {}}

    # 1. frame 450 at photo_oblique.py's pose
    po = json.loads((HERE / "photo_oblique.json").read_text())
    f0 = po["intrinsics"]["focal_px"]
    K0 = R.K_of(f0, W, H)
    rv0, tv0 = np.array(po["pose"]["rvec"], float), np.array(po["pose"]["tvec_mm"], float)
    cap = cv2.VideoCapture(a.video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, 450)
    ok, img = cap.read()
    assert ok, "could not read frame 450"
    cm = {h: R.persp_mask(V, T, K0, rv0, tv0, W, H) for h, (V, T) in mesh.items()}
    out["frames"]["450 (photo_oblique pose, f 1500)"] = score(img, cm)
    print("450", out["frames"]["450 (photo_oblique pose, f 1500)"], flush=True)

    # 2. the approach shot's SfM frames, the CAD carried by the SfM camera motion
    sv = json.loads((HERE / "sfm_multiview.json").read_text())["multiview_check"]
    f, s = sv["f_px"], sv["scale_mm_per_sfm_unit"]["best_mean_iou"]
    K = R.K_of(f, W, H)
    R0 = cv2.Rodrigues(np.array(sv["pose_at_reference"]["rvec"], float))[0]
    t0 = np.array(sv["pose_at_reference"]["tvec_mm"], float)
    root = Path(a.work) / "approach_front_left"
    rec = pycolmap.Reconstruction(str(root / "sparse" / "0"))
    by = {i.name: i for i in rec.images.values()}

    def pose(nm):
        T_ = by[nm].cam_from_world()
        return np.array(T_.rotation.matrix()), np.array(T_.translation)

    Rr, tr = pose(REF)
    for nm in [REF] + OTHERS:
        Rk, tk = pose(nm)
        M = Rk @ Rr.T
        rv, tv = cv2.Rodrigues(M @ R0)[0], M @ t0 + s * (tk - M @ tr)
        cm = {h: R.persp_mask(V, T, K, rv, tv, W, H) for h, (V, T) in mesh.items()}
        img = cv2.imread(str(root / "images" / nm))
        key = f"{sv['frames'][nm]['video_frame']} (SfM {nm}, f {f})"
        out["frames"][key] = score(img, cm)
        print(key, out["frames"][key], flush=True)

    fr = list(out["frames"].values())
    out["summary"] = {
        "frames": len(fr),
        "mirrored_better_iou": sum(r["iou_mirrored"] > r["iou_drawing"] for r in fr),
        "mean_iou_drawing": round(float(np.mean([r["iou_drawing"] for r in fr])), 4),
        "mean_iou_mirrored": round(float(np.mean([r["iou_mirrored"] for r in fr])), 4),
        "mean_vote_mirrored": round(float(np.mean([r["vote_mirrored"] for r in fr])), 3),
        "vote_mirrored_pixel_weighted": round(float(sum(r["vote_mirrored"] * r["differing_px"] for r in fr)
                                                    / sum(r["differing_px"] for r in fr)), 3),
        "note": "the SfM scale was picked with the drawn adapter in the model (sfm_multiview.py), which if anything favors it"}
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["summary"]))


if __name__ == "__main__":
    main()
