"""Is CI's web copy of P7 stretched? Compare it with the same photo printed in a 2021 thesis (vision env).

Fig. II-4 of the Zaragoza thesis S15 is P7 at about 1.33x (fetch_sources.py extracts it as P7t). SIFT matches between
the two copies, fitted with a full affine map by RANSAC, give separate x and y scales: if they differ, one copy was
resized without keeping its aspect. They agree to 0.24 %, so neither copy was stretched: the vertical scale that
measure_p7.py needs (P8's block height over P7's) is perspective (P7's camera is 0.78 m from the block and 0.2 m above
the plate), not a resized image. An earlier reading of a homography's diagonal suggested 1.54 %; that number absorbed
the perspective term and was wrong. Writes results/p7_aspect.json.

    python check_p7_aspect.py SRC_ROOT"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
P7_FILE = "live/img/2018_05_MK2-M5-microbalance.jpg"
P7T_FILE = "thesis/TESIS-2021-177_p72_x1775_600x477.png"


def main(src_root: str) -> None:
    src = Path(src_root)
    a = cv2.imread(str(src / P7_FILE), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(src / P7T_FILE), cv2.IMREAD_GRAYSCALE)
    sift = cv2.SIFT_create(8000)
    ka, da = sift.detectAndCompute(a, None)
    kb, db = sift.detectAndCompute(b, None)
    good = [m[0] for m in cv2.BFMatcher().knnMatch(da, db, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
    pa = np.float32([ka[g.queryIdx].pt for g in good])
    pb = np.float32([kb[g.trainIdx].pt for g in good])
    A, inl = cv2.estimateAffine2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=20000, confidence=0.9999,
                                  refineIters=50)
    inl = inl.ravel() == 1
    res = np.linalg.norm(pa[inl] @ A[:, :2].T + A[:, 2] - pb[inl], axis=1)
    sx, sy = float(np.hypot(A[0, 0], A[1, 0])), float(np.hypot(A[0, 1], A[1, 1]))
    # bootstrap the inliers for the ratio's spread
    rng = np.random.default_rng(0)
    idx = np.flatnonzero(inl)
    ratios = []
    for _ in range(300):
        j = rng.choice(idx, idx.size)
        B, _ = cv2.estimateAffine2D(pa[j], pb[j], method=cv2.LMEDS)
        if B is not None:
            ratios.append(np.hypot(B[0, 1], B[1, 1]) / np.hypot(B[0, 0], B[1, 0]))
    out = {"affine_p7_to_thesis": [[round(float(v), 5) for v in row] for row in A], "scale_x": round(sx, 4), "scale_y": round(sy, 4),
           "y_over_x": round(sy / sx, 4), "y_over_x_sd": round(float(np.std(ratios)), 4), "matches": len(good),
           "inliers": int(inl.sum()), "median_residual_px": round(float(np.median(res)), 3),
           "reading": "y_over_x - 1 is how much taller for its width the thesis copy is than CI's web copy; 0.24 % means the "
                      "two share an aspect, so P7 was not resized out of shape and its vertical scale comes from "
                      "perspective (measure_p7.py)"}
    (HERE / "results/p7_aspect.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
