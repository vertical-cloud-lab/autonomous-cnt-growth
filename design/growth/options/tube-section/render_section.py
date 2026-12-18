#!/usr/bin/env python3
"""Render of the proposed growth section (issue 84 tube-section study): option C's tube with its two polished window
flats, cut at the coupon, with the sled, coupon and the camera's light path. Uses ../cad/render_opts.py's frame()
(Doumont rules: one-sentence title, direct labels, RENDER tag).

    xvfb-run -a -s "-screen 0 1920x1080x24" python render_section.py     # out/render_window_flats.png
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAD = HERE.parent / "cad"
sys.path.insert(0, str(CAD))
import render_opts as R  # noqa: E402


def main() -> int:
    P, hide, cut = R.c_imaging_parts(0.0)
    hide = tuple(hide) + tuple(k for k in P if k.startswith("furnace_growth") or k in ("platform_growth", "shims_growth",
                                                                                         "camera", "lens", "backlight"))
    cam = [(-235.0, -48.0, 52.0), (0.0, 0.0, -3.0), (0, 0, 1)]
    labels = [
        ("Polished window flat,\n3 mm, inset 2.5 mm", (0, 21.0, 6.0), (90, 300)),
        ("Same flat on the\nbacklight side", (0, -21.0, 6.0), (1330, 300)),
        ("Round floor under\nthe sled's runners", (0, 0.0, -22.0), (1250, 860)),
        ("Coupon on its sled", (0, 0.0, -5.8), (120, 860)),
    ]
    R.frame(P, cam, HERE / "out" / "render_window_flats.png",
            "Proposed: the round tube keeps its shape, with a polished flat window in each side",
            labels, R.tag_text(), hide=hide, clip_box=cut, opacity={"tube": 0.9, "camera_field": 0.18, "backlight_field": 0.18},
            subtitle="Section at the coupon, x = 0; tube 50 mm OD")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
