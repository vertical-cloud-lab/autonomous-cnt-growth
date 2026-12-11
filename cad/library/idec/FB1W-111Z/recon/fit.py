"""FB1W-111Z is the beige FB1W-111Y (same molding, same IDEC drawing): run Y's drawing check on Z's model.

    python recon/fit.py --pdf /tmp/fb.pdf [--out recon/fit.json] [--overlays DIR]
"""
from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Y_FIT = HERE.parents[1] / "FB1W-111Y" / "recon" / "fit.py"

if __name__ == "__main__":
    argv = sys.argv[1:]
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE / "fit.json"
    if "--out" not in argv:
        argv += ["--out", str(out)]
    sys.argv = [str(Y_FIT)] + argv + ["--model-dir", str(HERE.parent)]
    runpy.run_path(str(Y_FIT), run_name="__main__")
    d = json.loads(out.read_text())
    d.update(part="idec/FB1W-111Z", note="same molding and drawing as FB1W-111Y; Z's build() returns Y's geometry")
    out.write_text(json.dumps(d, indent=1))
