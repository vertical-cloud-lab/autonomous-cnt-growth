"""Independent focal-length estimate for the video frames with VGGT-1B (feed-forward multi-view geometry).

    python recon/vggt_intrinsics.py V2 /tmp/views/V2_6.5.png /tmp/views/V2_9.0.png ...

The frames of one video share a camera (Ocean's bench shots, fixed zoom), so VGGT gets them together
and predicts one camera per frame from the whole scene (bench, holder, SERS card), not just the probe.
Its field of view is converted to f in pixels of the 1920 x 1080 frame and written to
recon/vggt_intrinsics.json, as a cross-check of the silhouette fits (recon/fit_report.json), whose f
is weakly constrained in these near-orthographic views. CPU, about a minute per video. Single product
photos were run the same way (tags P1_single, P3_single, P4_single) for recon/intrinsics_checks.py; with
one cut-out image VGGT has little to go on, and those estimates are a weak check only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent


def main():
    tag, paths = sys.argv[1], sys.argv[2:]
    from vggt.models.vggt import VGGT
    from vggt.utils.load_fn import load_and_preprocess_images
    from vggt.utils.pose_enc import pose_encoding_to_extri_intri
    from PIL import Image

    W0, H0 = Image.open(paths[0]).size
    model = VGGT.from_pretrained("facebook/VGGT-1B", cache_dir="/tmp/hf").eval()
    imgs = load_and_preprocess_images(paths)            # (S, 3, H, 518)
    S, _, H, W = imgs.shape
    with torch.no_grad():
        pred = model(imgs)
    extri, intri = pose_encoding_to_extri_intri(pred["pose_enc"], (H, W))
    intri = intri[0].numpy()
    scale = W0 / W
    fx = intri[:, 0, 0] * scale
    fy = intri[:, 1, 1] * scale
    out = json.load(open(HERE / "vggt_intrinsics.json")) if (HERE / "vggt_intrinsics.json").exists() else {}
    out[tag] = {"frames": [Path(p).stem for p in paths], "processed_size": [W, H], "full_size": [W0, H0],
                "f_px": [round(float(a), 1) for a in (fx + fy) / 2], "f_median_px": round(float(np.median((fx + fy) / 2)), 1),
                "f_spread_px": round(float(np.std((fx + fy) / 2)), 1),
                "hfov_deg": round(float(np.degrees(2 * np.arctan(W0 / 2 / np.median((fx + fy) / 2)))), 2)}
    json.dump(out, open(HERE / "vggt_intrinsics.json", "w"), indent=1)
    print(json.dumps(out[tag]))


if __name__ == "__main__":
    main()
