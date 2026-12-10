"""FB1W-111Z is the beige FB1W-111Y (same molding, same IDEC drawing "FB1W-111Y/Z"): run Y's video-frame check on
Z's model. The box in the frame is YELLOW (an FB1W-XW1E-BV4, the one-hole FB1W box with an XW E-stop); it is used
here only because the two colors share the molding.

    python recon/photo.py --video vUJhnj1kBBk.mp4 [--out recon/photo.json]
"""
from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Y_PHOTO = HERE.parents[1] / "FB1W-111Y" / "recon" / "photo.py"

if __name__ == "__main__":
    argv = sys.argv[1:]
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE / "photo.json"
    if "--out" not in argv:
        argv += ["--out", str(out)]
    sys.argv = [str(Y_PHOTO)] + argv + ["--model-dir", str(HERE.parent), "--part", "idec/FB1W-111Z"]
    runpy.run_path(str(Y_PHOTO), run_name="__main__")
    d = json.loads(out.read_text())
    d["note"] = ("frame shows the yellow FB1W box (FB1W-XW1E-BV4); FB1W-111Z is the beige version of the same molding, "
                 "and Z's build() returns Y's geometry")
    out.write_text(json.dumps(d, indent=1))
