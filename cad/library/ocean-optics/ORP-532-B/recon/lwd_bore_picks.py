"""The ORP-LWD-47's lens recess, tried from P3: why it stays an estimate (lwd_lens_recess, 3.0 +- 2, EST).
    python recon/lwd_bore_picks.py          # writes recon/lwd_bore_picks.json
P3 looks into the barrel's front bore (Ø20.10, drawn) and shows its inner wall as a dark crescent. If the
crescent's lower edge were the lens's rim, each point on it would sit on the far wall at the lens's depth.
Six points were picked by hand along that edge. The ray through each, from P3's stored camera
(recon/fit_report.json), meets the bore cylinder at a near and a far point, and the recess is the barrel's
front face (Z_LWD_FRONT) minus the far point's z. A real rim would give one depth for every pick; these
give 1.25 to 12.27 mm, falling steadily from pick to pick, so the edge is not one circle at one depth
(more likely shading on the wall than the rim) and the recess is not measured.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
from mesh import load_build  # noqa: E402

PICKS_P3 = [[653.75, 333.75], [645.0, 355.0], [640.75, 375.0], [640.0, 395.0], [647.5, 412.5], [662.5, 422.5]]   # px


def main():
    b = load_build()
    r = json.load(open(HERE / "fit_report.json"))["P3"]
    R = C.rodrigues(r["rvec"]); t = np.array(r["t"]); f = r["f"]; cx, cy = r["pp"]
    c = -R.T @ t
    ra = b.v("lwd_aperture_d") / 2
    rows = []
    for u, v in PICKS_P3:
        d = R.T @ np.array([(u - cx) / f, (v - cy) / f, 1.0])
        A = d[0] ** 2 + d[1] ** 2; B = 2 * (c[0] * d[0] + c[1] * d[1]); Cc = c[0] ** 2 + c[1] ** 2 - ra ** 2
        disc = B * B - 4 * A * Cc
        if disc < 0:
            rows.append({"pick_px": [u, v], "hit": False}); continue
        z_near = float((c + (-B - np.sqrt(disc)) / (2 * A) * d)[2]); z_far = float((c + (-B + np.sqrt(disc)) / (2 * A) * d)[2])
        rows.append({"pick_px": [u, v], "hit": True, "z_near": round(z_near, 2), "z_far": round(z_far, 2),
                     "recess_mm": round(float(b.Z_LWD_FRONT - z_far), 2)})
    rec = [x["recess_mm"] for x in rows if x["hit"]]
    out = {"view": "P3", "bore_radius_mm": ra, "front_face_z": round(float(b.Z_LWD_FRONT), 3), "picks": rows,
           "recess_range_mm": [min(rec), max(rec)],
           "model": {"lwd_lens_recess": b.v("lwd_lens_recess"), "provenance": "EST, +-2"},
           "reading": f"the picks give {min(rec):.2f} to {max(rec):.2f} mm, not one depth: the edge is not the lens's rim, so the recess stays an estimate"}
    json.dump(out, open(HERE / "lwd_bore_picks.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
