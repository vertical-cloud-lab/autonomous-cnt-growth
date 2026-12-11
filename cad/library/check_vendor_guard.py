"""Planted-fault check of libcad's vendor write guard.

Loads one cached vendor file (the first registered part whose file is in cad/vendor-cache/), then tries to write
a PNG (PIL and matplotlib), a gzipped STEP, a copied image, an ffmpeg-style subprocess output and a CadQuery STEP
into the repo. Each must be refused; writes outside the repo and text reports must still work. With no vendor
file cached (a fresh public checkout) it reports SKIPPED and exits 0; it exits 1 on any write that got through.

    /tmp/cadvenv/bin/python cad/library/check_vendor_guard.py               # PASS (or SKIPPED without a cache)
    /tmp/cadvenv/bin/python cad/library/check_vendor_guard.py --plant-gap   # guard off: must FAIL, exit 1
"""
from __future__ import annotations

import gzip
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "library"))
import libcad as L  # noqa: E402

OUT = ROOT / "design" / "integrated" / "out"


SMALL_FIRST = ("mcmaster-carr/91292A113", "mcmaster-carr/91828A251", "mcmaster-carr/5537T67")


def first_cached() -> str | None:
    """A registered part whose vendor file is cached, small ones first (loading is then quick)."""
    import yaml
    refs = list(SMALL_FIRST) + sorted(f"{y.parent.parent.name}/{y.parent.name}"
                                      for y in (ROOT / "cad" / "library").glob("*/*/part.yaml"))
    for ref in refs:
        d = ROOT / "cad" / "library" / ref
        if not (d / "part.yaml").exists() or not (d / "build.py").exists():
            continue
        files = ((yaml.safe_load((d / "part.yaml").read_text()) or {}).get("vendor_cad") or {}).get("files") or []
        if any((L.cache_dir(d) / f["file"]).exists() for f in files):
            return ref
    return None


def main() -> int:
    if os.environ.get("CNT_VENDOR_CAD", "on").lower() in ("off", "0", "no", "false"):
        print("SKIPPED: CNT_VENDOR_CAD=off"); return 0
    ref = first_cached()
    if ref is None:
        print("SKIPPED: no vendor file cached"); return 0
    OUT.mkdir(parents=True, exist_ok=True)
    wp, used = L.load_module(ref).build("vendor")
    assert used == "vendor" and L.VENDOR_USED, (ref, used)
    if "--plant-gap" in sys.argv:                # the guard switched off: this check must then fail
        L.VENDOR_USED.clear()
    tmp = Path(tempfile.mkdtemp())
    from PIL import Image
    img = Image.new("RGB", (4, 4))
    img.save(tmp / "a.png")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    shape = wp.val() if hasattr(wp, "val") else wp
    planted = [
        ("PIL PNG", lambda: img.save(OUT / "_guard.png")),
        ("matplotlib PNG", lambda: plt.figure().savefig(OUT / "_guard_plt.png")),
        ("gzipped STEP", lambda: gzip.open(OUT / "_guard.step.gz", "wb")),
        ("copied image", lambda: shutil.copyfile(tmp / "a.png", OUT / "_guard_copy.png")),
        ("subprocess output (ffmpeg)", lambda: subprocess.run(["true", str(OUT / "_guard.mp4")])),
        ("CadQuery STEP", lambda: shape.exportStep(str(OUT / "_guard.step"))),
    ]
    gaps = []
    for label, fn in planted:
        try:
            fn()
            gaps.append(label)
        except (PermissionError, RuntimeError):
            pass
    img.save(tmp / "b.png")                      # outside the repo: allowed
    (OUT / "_guard_note.md").write_text("ok\n")  # text report: allowed
    (OUT / "_guard_note.md").unlink()
    left = sorted(p.name for p in OUT.glob("_guard*"))
    for p in OUT.glob("_guard*"):
        p.unlink()
    print(f"vendor file loaded: {ref}; planted writes into the repo: {len(planted)}; refused: {len(planted) - len(gaps)}")
    if gaps or left:
        print("FAIL: got through:", ", ".join(gaps + left)); return 1
    print("PASS: every planted write was refused; writes outside the repo and text reports still work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
